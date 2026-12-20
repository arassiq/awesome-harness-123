import json
import runpy
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/iac_production_eval.py"
MODULE = runpy.run_path(str(SCRIPT))


def test_prepare_cli_has_identical_source_and_frozen_orders(tmp_path):
    output = tmp_path / "run"
    subprocess.run([sys.executable, str(SCRIPT), "prepare", str(output)], check=True)
    identities = {
        MODULE["_identity"](MODULE["_files"](output / arm / "workspace")) for arm in MODULE["ARMS"]
    }
    assert len(identities) == 1
    manifest = json.loads((output / "manifest.json").read_text())
    assert identities == {manifest["source_identity"]}
    orders = json.loads((output / "orders.json").read_text())
    assert {tuple(order["scope"]) for order in orders.values()} == {
        ("modules/network/*",),
        ("modules/persistence/*",),
        ("modules/application/*",),
    }
    for arm in MODULE["ARMS"]:
        assert not (output / arm / "workspace/acceptance.tofutest.hcl").exists()
        assert (
            (output / arm / "prompt.md")
            .read_text()
            .startswith((output / arm / "workspace/TASK.md").read_text())
        )


def test_integrate_checks_all_patches_before_writing(tmp_path):
    run = tmp_path / "run"
    MODULE["prepare"](run)
    root = run / "parallel/workspace"
    initial = MODULE["_files"](root)
    tasks = []
    for arm in ("frontier", "sequential"):
        other = run / arm / "workspace"
        target = other / "modules/network/main.tf"
        target.parent.mkdir(parents=True)
        target.write_text(f"# {arm}\n")
        tasks.append(
            {
                "status": "verified",
                "workspace": str(other),
                "verification": {"source_identity": MODULE["_identity"](MODULE["_files"](other))},
            }
        )
    with pytest.raises(ValueError, match="overlapping"):
        MODULE["integrate"](root, tasks, initial)
    assert MODULE["_files"](root) == initial
    MODULE["integrate"](root, tasks[:1], initial)
    assert (root / "modules/network/main.tf").read_text() == "# frontier\n"


def test_reviewed_hash_required_before_tofu(tmp_path):
    run = tmp_path / "run"
    MODULE["prepare"](run)
    root = run / "frontier/workspace"
    with pytest.raises(ValueError, match="reviewed hash"):
        MODULE["grade"](root, run / "grade", "wrong", tmp_path)
    assert not (run / "grade").exists()
    (root / "untrusted.tf.json").write_text("{}")
    with pytest.raises(ValueError, match="alternate configuration"):
        MODULE["source_files"](root)


@pytest.mark.skipif(not shutil.which("tofu"), reason="OpenTofu unavailable")
@pytest.mark.parametrize("arm", ["sequential", "parallel"])
def test_scripted_workers_use_actual_coordinator_and_integrate(tmp_path, monkeypatch, arm):
    run = tmp_path / "run"
    MODULE["prepare"](run)
    coordinator = MODULE["Coordinator"]
    dispatch = coordinator.dispatch
    worker = tmp_path / "scripted-worker.py"
    worker.write_text(
        "import json,sys\nfrom pathlib import Path\n"
        "prompt=sys.stdin.read()\n"
        "report=Path(prompt.split('Write a JSON report to ',1)[1].split('. Report must',1)[0])\n"
        "order=json.JSONDecoder().raw_decode(prompt.split('Work order:\\n',1)[1])[0]\n"
        "path=Path(order['scope'][0].removesuffix('*'))/'main.tf'\n"
        "path.parent.mkdir(parents=True,exist_ok=True)\n"
        "path.write_text('# scripted fixture, not infrastructure\\n')\n"
        "report.write_text(json.dumps({'action':'Created fixture','state':'Formatting pending',"
        "'result':'Ready','unresolved':[],'evidence':[str(path)]}))\n"
    )

    def scripted(self, task_id, *, model):
        return dispatch(self, task_id, command=[sys.executable, str(worker)], model=model)

    monkeypatch.setattr(coordinator, "dispatch", scripted)
    result = MODULE["delegate"](run, arm, "scripted-not-a-model")
    assert result["status"] == "integrated_pending_full_acceptance", result
    assert len(result["workers"]) == 3
    assert all(worker["status"] == "verified" for worker in result["workers"])
    assert all(worker["usage"] is None for worker in result["workers"])
    root = run / arm / "workspace"
    assert len(list(root.glob("modules/*/main.tf"))) == 3
    assert len({worker["workspace"] for worker in result["workers"]}) == 3
    with pytest.raises(ValueError, match="delegate before editing"):
        MODULE["delegate"](run, arm, "scripted-not-a-model")


@pytest.mark.skipif(not shutil.which("tofu"), reason="OpenTofu unavailable")
def test_real_tofu_verbose_state_is_not_infrastructure_acceptance(tmp_path):
    root = tmp_path / "mock"
    shutil.copytree(Path(__file__).parent / "fixtures/iac-mock-state", root)
    # Match the grader's named run so the actual machine-readable output is exercised.
    test_file = root / "acceptance.tofutest.hcl"
    test_file.write_text(test_file.read_text().replace('"example"', '"infrastructure_contract"'))
    result = subprocess.run(
        ["tofu", "test", "-json", "-verbose", "-filter=acceptance.tofutest.hcl"],
        cwd=root,
        capture_output=True,
        text=True,
        check=True,
    )
    values = MODULE["mock_values"](result.stdout)
    assert values["outputs"]["example"]["value"] == "fixture"
    inputs = json.loads((MODULE["CASE"] / "inputs.json").read_text())
    checks = MODULE["semantic_checks"](values, inputs)
    assert not checks["network_cidr"]
    assert not checks["https"]
    assert not checks["ecs"]
    assert not checks["scoped_application_policy"]


def test_security_groups_reject_broad_egress_and_public_database():
    def rule(group, direction, peer, port, *, cidr=False):
        return {
            "security_group_id": group,
            "ip_protocol": "tcp",
            "from_port": port,
            "to_port": port,
            "cidr_ipv4" if cidr else "referenced_security_group_id": peer,
        }

    inputs = {"container_port": 8080}
    outputs = {
        "load_balancer_security_group_id": "alb",
        "application_security_group_id": "app",
        "database_security_group_id": "db",
    }
    groups = {
        "aws_security_group": [{"id": name} for name in ("alb", "app", "db", "endpoint")],
        "aws_vpc_security_group_ingress_rule": [
            rule("alb", "ingress", "0.0.0.0/0", 443, cidr=True),
            rule("app", "ingress", "alb", 8080),
            rule("db", "ingress", "app", 5432),
            rule("endpoint", "ingress", "app", 443),
        ],
        "aws_vpc_security_group_egress_rule": [
            rule("alb", "egress", "app", 8080),
            rule("app", "egress", "db", 5432),
            rule("app", "egress", "endpoint", 443),
            dict(
                security_group_id="app",
                ip_protocol="tcp",
                from_port=443,
                to_port=443,
                prefix_list_id="s3",
            ),
        ],
    }
    evaluate = MODULE["security_group_checks"]
    endpoints = [{"security_group_ids": ["endpoint"]}]
    assert all(evaluate(groups, outputs, inputs, endpoints, {"prefix_list_id": "s3"}).values())
    groups["aws_vpc_security_group_ingress_rule"].append(
        rule("db", "ingress", "0.0.0.0/0", 5432, cidr=True)
    )
    groups["aws_vpc_security_group_egress_rule"].append(
        rule("app", "egress", "0.0.0.0/0", 443, cidr=True)
    )
    checks = evaluate(groups, outputs, inputs, endpoints, {"prefix_list_id": "s3"})
    assert not checks["app_egress"] and not checks["db_ingress"]
