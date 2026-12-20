"""Prepare and exercise the production IaC pilot without deploying cloud resources."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from awesome_harness.coordination import Coordinator, _files, _identity, validate_order

BASE = Path(__file__).resolve().parents[1]
CASE = BASE / "evals/cases/iac-production"
DESIGN = BASE / "docs/design/iac-production-eval-prompt.md"
ARMS = ("frontier", "sequential", "parallel")


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def prepare(output: Path) -> None:
    output.mkdir(parents=True, exist_ok=False)
    design = DESIGN.read_text()
    common = design.split("## Shared prompt (identical A/B/C)\n", 1)[1].split("## Arm suffix A", 1)[
        0
    ]
    common += (
        "\nUse the exact values in inputs.json (fixture inputs, not production sizing). "
        "Declare root variables for these keys; follow interfaces.md for module connections. "
        "Use modules/network, modules/persistence and modules/application as ownership "
        "boundaries, with environment composition in the root. Expose the documented "
        "output names in snake_case at the root. HTTPS terminates at the ALB, with HTTP "
        "to private targets; no public HTTP listener. For independent grading the manager "
        "will run trusted mock tests after source review. Do not apply real infrastructure.\n"
    )
    ownership = json.loads((CASE / "ownership.json").read_text())
    orders = {}
    for component, spec in ownership.items():
        orders[component] = validate_order(
            {
                "schema_version": 1,
                "objective": spec["objective"],
                "scope": spec["scope"],
                "constraints": [
                    "Read TASK.md, inputs.json and interfaces.md. Use local norms on demand.",
                    "Only own your module; follow the frozen input/output contract. "
                    "Do not depend on another module's implementation.",
                    "No AWS calls, credentials, remote modules, deployment, commit or push.",
                ],
                "acceptance": [
                    "Implement applicable shared requirements and expose documented interfaces.",
                    "Formatting passes; report actual limitations. Full independent acceptance "
                    "runs on the integrated result, not on this module alone.",
                ],
                "verify": ["tofu", "fmt", "-check", "-recursive", f"modules/{component}"],
            }
        )
    write_json(output / "orders.json", orders)
    write_json(output / "ownership.json", ownership)
    for arm, letter in zip(ARMS, "ABC", strict=True):
        arm_dir = output / arm
        arm_dir.mkdir()
        workspace = arm_dir / "workspace"
        shutil.copytree(CASE / "starter", workspace)
        shutil.copyfile(CASE / "inputs.json", workspace / "inputs.json")
        shutil.copyfile(CASE / "interfaces.md", workspace / "interfaces.md")
        (workspace / "TASK.md").write_text(common)
        subprocess.run(["git", "init", "-q", str(workspace)], check=True)
        subprocess.run(
            [sys.executable, "-m", "awesome_harness.cli", "init", ".", "--tracked", "--apply"],
            cwd=workspace,
            check=True,
            capture_output=True,
        )
        suffix = design.split(f"## Arm suffix {letter} — ", 1)[1].split("\n## ", 1)[0]
        (arm_dir / "prompt.md").write_text(common + "\n" + suffix)
    manifest = {
        "schema_version": 1,
        "case": "iac-production-v1-draft",
        "source_identity": _identity(_files(output / "frontier/workspace")),
        "prompt_sha256": {
            arm: hashlib.sha256((output / arm / "prompt.md").read_bytes()).hexdigest()
            for arm in ARMS
        },
        "sha256": {
            name: hashlib.sha256(path.read_bytes()).hexdigest()
            for name, path in {
                "design": DESIGN,
                "inputs": CASE / "inputs.json",
                "input_variant": CASE / "input-variant.json",
                "interfaces": CASE / "interfaces.md",
                "orders": output / "orders.json",
                "ownership": output / "ownership.json",
                "acceptance": CASE / "acceptance.tofutest.hcl",
                "runner": Path(__file__),
            }.items()
        },
        "frontier_target": {
            "family": "GPT-6.2 Sol",
            "effort": "medium",
            "catalog_id": "gpt-6.2-sol",
        },
        "worker_target": {
            "family": "DeepSeek 4.1",
            "catalog_id": "opencode-go/deepseek-v4.1-flash",
        },
        "status": "prepared_not_scored",
    }
    if any(
        _identity(_files(output / arm / "workspace")) != manifest["source_identity"] for arm in ARMS
    ):
        raise ValueError("prepared workspace identities differ")
    write_json(output / "manifest.json", manifest)


def integrate(root: Path, tasks: list[dict], initial: dict[str, bytes]) -> None:
    """Preflight the entire patch set before writing any integration changes."""
    if _files(root) != initial:
        raise ValueError("manager workspace changed during delegation")
    changes = {}
    for task in tasks:
        if task["status"] != "verified":
            raise ValueError("worker requires passed component check before integration")
        source = _files(Path(task["workspace"]))
        if _identity(source) != task["verification"]["source_identity"]:
            raise ValueError("worker source changed after verification")
        for name in set(initial) | set(source):
            if initial.get(name) == source.get(name):
                continue
            if name in changes:
                raise ValueError(f"overlapping worker patch: {name}")
            if name not in source:
                raise ValueError(f"unexpected deletion: {name}")
            target = root / name
            if not target.resolve().is_relative_to(root.resolve()):
                raise ValueError("integration path escapes workspace")
            changes[name] = source[name]
    for name, data in sorted(changes.items()):
        target = root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)


def delegate(run: Path, arm: str, model: str) -> dict:
    """Explicit live worker operation; no retries or implicit fallback."""
    if arm not in ("sequential", "parallel"):
        raise ValueError("direct arm cannot delegate")
    arm_dir = run / arm
    root = arm_dir / "workspace"
    initial = _files(root)
    orders = json.loads((run / "orders.json").read_text())
    manifest = json.loads((run / "manifest.json").read_text())
    if _identity(initial) != manifest["source_identity"]:
        raise ValueError("delegate before editing the frozen manager workspace")
    if (
        hashlib.sha256((run / "orders.json").read_bytes()).hexdigest()
        != manifest["sha256"]["orders"]
    ):
        raise ValueError("frozen orders changed")
    store = arm_dir / "coordination"
    store.mkdir(exist_ok=False)
    coordinator = Coordinator(store)
    started = time.monotonic()
    tasks = [coordinator.create(root, order) for order in orders.values()]
    write_json(arm_dir / "task-ids.json", [task["id"] for task in tasks])

    def execute(task):
        result = coordinator.dispatch(task["id"], model=model)
        if result["status"] == "reported":
            result = coordinator.verify(task["id"])
        return result

    try:
        if arm == "parallel":
            with ThreadPoolExecutor(max_workers=len(tasks)) as pool:
                results = list(pool.map(execute, tasks))
        else:
            results = [execute(task) for task in tasks]
        integrate(root, results, initial)
        status = "integrated_pending_full_acceptance"
    except (OSError, ValueError) as exc:
        status = "blocked"
        error = str(exc)[:500]
    else:
        error = None
    result = {
        "status": status,
        "error": error,
        "model": model,
        "seconds": time.monotonic() - started,
        "workers": [
            {**coordinator.view(row), "usage": row.get("runtime_usage")}
            for task in tasks
            for row in [coordinator.get(task["id"])]
        ],
        "billed_dollars": None,
    }
    write_json(arm_dir / "delegation-result.json", result)
    return result


def run_manager(run: Path, arm: str, model: str, worker_model: str | None) -> dict:
    """One unscored fresh manager session; no automatic retries or model substitution."""
    arm_dir = run / arm
    root = arm_dir / "workspace"
    manifest = json.loads((run / "manifest.json").read_text())
    if _identity(_files(root)) != manifest["source_identity"]:
        raise ValueError("manager must start from the frozen source identity")
    prompt = (arm_dir / "prompt.md").read_text()
    if hashlib.sha256(prompt.encode()).hexdigest() != manifest["prompt_sha256"][arm]:
        raise ValueError("frozen prompt changed")
    if hashlib.sha256(Path(__file__).read_bytes()).hexdigest() != manifest["sha256"]["runner"]:
        raise ValueError("runner changed after preparation; prepare a new run")
    if arm != "frontier":
        if not worker_model:
            raise ValueError("explicit worker model required for delegated arms")
        dispatch = shlex.join(
            [
                sys.executable,
                str(Path(__file__).resolve()),
                "delegate",
                str(run),
                arm,
                "--model",
                worker_model,
                "--isolation-confirmed",
            ]
        )
        prompt += (
            "\nBefore editing the root, dispatch the frozen component work orders once:\n"
            + dispatch
            + "\nThe command integrates only nonoverlapping verified component patches; "
            "inspect bounded results, then own root composition and review. Stop on blockers; "
            "do not substitute another model, retry a failed worker, or implement worker-owned "
            "modules yourself. Independent mocked grading runs after this session.\n"
        )
    else:
        prompt += "\nIndependent mocked grading runs after this session.\n"
    artifacts = arm_dir / "manager"
    artifacts.mkdir(exist_ok=False)
    (artifacts / "prompt.md").write_text(prompt)
    command = [
        "codex",
        "exec",
        "--json",
        "--ignore-user-config",
        "--sandbox",
        "workspace-write",
        "--model",
        model,
        "-c",
        'model_reasoning_effort="medium"',
        "--cd",
        str(root),
    ]
    if arm != "frontier":
        command += ["--add-dir", str(arm_dir)]
    command.append(prompt)
    # No provider fallback, and no cloud credentials inherited via environment variables.
    # This is not sufficient isolation by itself: shared credential files may still exist.
    env = {
        key: value
        for key, value in os.environ.items()
        if not key.startswith(("AWS_", "TF_", "TOFU_"))
    }
    started = time.monotonic()
    result = {
        "arm": arm,
        "model_requested": model,
        "model_verified": None,
        "effort_requested": "medium",
        "worker_model_requested": worker_model,
        "billed_dollars": None,
        "status": "runtime_failed",
        "started_at_unix": time.time(),
    }
    try:
        with (
            (artifacts / "stdout.jsonl").open("wb") as out,
            (artifacts / "stderr.log").open("wb") as err,
        ):
            process = subprocess.run(
                command, cwd=root, env=env, stdout=out, stderr=err, check=False
            )
        result["exit_code"] = process.returncode
        usage = []
        invalid = 0
        for line in (artifacts / "stdout.jsonl").read_text().splitlines():
            try:
                event = json.loads(line)
            except ValueError:
                invalid += 1
                continue
            if event.get("type") == "turn.completed" and isinstance(event.get("usage"), dict):
                usage.append(event["usage"])
        result.update(usage_events=usage or None, invalid_records=invalid)
        delegation = arm_dir / "delegation-result.json"
        if delegation.is_file():
            result["delegation"] = json.loads(delegation.read_text())
        if process.returncode == 0:
            result["status"] = "manager_finished_pending_independent_grade"
    except OSError as exc:
        result["error"] = str(exc)[:500]
    finally:
        result["manager_seconds"] = round(time.monotonic() - started, 3)
        result["finished_at_unix"] = time.time()
        write_json(artifacts / "result.json", result)
    return result


def source_files(root: Path) -> dict[str, bytes]:
    """Only reviewed native configuration enters the independent verifier."""
    result = {}
    for name, data in _files(root.resolve()).items():
        path = Path(name)
        if path.suffix == ".tf":
            result[name] = data
        elif path.name.endswith((".tf.json", ".tfvars", ".tfvars.json", ".tofutest.hcl")):
            raise ValueError(f"unexpected alternate configuration: {name}")
    if not result or result.get("versions.tf") != (CASE / "starter/versions.tf").read_bytes():
        raise ValueError("missing or changed provider pin")
    return result


def mock_values(stream: str) -> dict:
    records = [json.loads(line) for line in stream.splitlines() if line.strip()]
    states = [
        record["test_state"]["values"]
        for record in records
        if record.get("type") == "test_state"
        and record.get("@testrun") == "infrastructure_contract"
    ]
    if len(states) != 1:
        raise ValueError("expected exactly one trusted mocked state")
    return states[0]


def mock_identity_overrides(stream: str) -> str:
    """Give graph nodes distinct mock identities, independent of resource names."""
    records = [json.loads(line) for line in stream.splitlines() if line.strip()]
    plans = [record["test_plan"] for record in records if record.get("type") == "test_plan"]
    if len(plans) != 1:
        raise ValueError("expected one mock plan")
    overrides = []
    identities = {"aws_subnet": "subnet", "aws_route_table": "rtb", "aws_security_group": "sg"}
    for resource in plans[0].get("resource_changes", []):
        kind = resource.get("type")
        if kind not in identities and kind not in {"aws_iam_role", "aws_iam_policy"}:
            continue
        address = resource["address"]
        if not re.fullmatch(
            r'[a-zA-Z0-9_.-]+(?:\[(?:[0-9]+|"[a-zA-Z0-9_.-]+")\][a-zA-Z0-9_.-]*)*', address
        ):
            raise ValueError("unsupported mock address")
        name = hashlib.sha256(address.encode()).hexdigest()[:17]
        if kind in identities:
            value = f'id = "{identities[kind]}-{name}"'
        else:
            category = "role" if kind == "aws_iam_role" else "policy"
            value = f'arn = "arn:aws:iam::123456789012:{category}/{name}"'
        overrides.append(
            f"override_resource {{\n  target = {address}\n  values = {{ {value} }}\n}}\n"
        )
    return "\n".join(overrides)


def security_group_checks(groups, outputs, inputs, interface_endpoints, s3_endpoint):
    """Normalize inline and standalone rules into source/destination tuples."""
    rules = {}

    def add(group, direction, rule, peers):
        protocol = rule.get("ip_protocol", rule.get("protocol"))
        for peer in peers:
            rules.setdefault((group, direction), set()).add(
                (protocol, rule.get("from_port"), rule.get("to_port"), peer)
            )

    for group in groups.get("aws_security_group", []):
        for direction in ("ingress", "egress"):
            for rule in group.get(direction) or []:
                peers = []
                for field in (
                    "cidr_blocks",
                    "ipv6_cidr_blocks",
                    "security_groups",
                    "prefix_list_ids",
                ):
                    peers.extend(rule.get(field) or [])
                if rule.get("self"):
                    peers.append(group.get("id"))
                add(group.get("id"), direction, rule, peers)
    for direction in ("ingress", "egress"):
        for rule in groups.get(f"aws_vpc_security_group_{direction}_rule", []):
            peers = [
                rule.get(field)
                for field in (
                    "cidr_ipv4",
                    "cidr_ipv6",
                    "referenced_security_group_id",
                    "prefix_list_id",
                )
                if rule.get(field)
            ]
            add(rule.get("security_group_id"), direction, rule, peers)
    for rule in groups.get("aws_security_group_rule", []):
        peers = [
            peer
            for field in ("cidr_blocks", "ipv6_cidr_blocks", "prefix_list_ids")
            for peer in rule.get(field) or []
        ]
        if rule.get("source_security_group_id"):
            peers.append(rule["source_security_group_id"])
        if rule.get("self"):
            peers.append(rule.get("security_group_id"))
        add(rule.get("security_group_id"), rule.get("type"), rule, peers)
    alb = outputs.get("load_balancer_security_group_id")
    app = outputs.get("application_security_group_id")
    db = outputs.get("database_security_group_id")
    endpoint_groups = {
        id_ for e in interface_endpoints for id_ in e.get("security_group_ids") or []
    }
    port = inputs["container_port"]
    prefix = s3_endpoint.get("prefix_list_id")
    existing = {g.get("id") for g in groups.get("aws_security_group", [])}

    def tcp(port, peer):
        return ("tcp", port, port, peer)

    def actual(group, direction):
        return rules.get((group, direction), set())

    return {
        "security_group_outputs": None not in {alb, app, db}
        and len({alb, app, db}) == 3
        and {alb, app, db} <= existing,
        "alb_ingress": actual(alb, "ingress") == {tcp(443, "0.0.0.0/0")},
        "alb_egress": actual(alb, "egress") == {tcp(port, app)},
        "app_ingress": actual(app, "ingress") == {tcp(port, alb)},
        "db_ingress": actual(db, "ingress") == {tcp(5432, app)},
        "endpoint_ingress": bool(endpoint_groups)
        and endpoint_groups <= existing
        and all(actual(group, "ingress") == {tcp(443, app)} for group in endpoint_groups),
        "app_egress": bool(prefix)
        and actual(app, "egress")
        == ({tcp(5432, db), tcp(443, prefix)} | {tcp(443, group) for group in endpoint_groups}),
    }


def semantic_checks(state: dict, inputs: dict) -> dict[str, bool]:
    """Inspect resource relationships without requiring internal HCL resource names."""
    groups: dict[str, list[dict]] = {}

    def visit(module):
        for resource in module.get("resources", []):
            if resource.get("mode") == "managed":
                groups.setdefault(resource["type"], []).append(resource["values"])
        for child in module.get("child_modules", []):
            visit(child)

    visit(state["root_module"])

    def get(kind):
        return groups.get("aws_" + kind, [])

    def single(kind):
        rows = get(kind)
        return rows[0] if len(rows) == 1 else {}

    outputs = {name: item.get("value") for name, item in state.get("outputs", {}).items()}
    vpc = single("vpc")
    subnets = get("subnet")
    tiers = {
        name: [s for s in subnets if s.get("cidr_block") in inputs[f"{name}_subnet_cidrs"]]
        for name in ("public", "application", "database")
    }
    ids = {name: {s.get("id") for s in rows} for name, rows in tiers.items()}
    alb = single("lb")
    listener = single("lb_listener")
    target = single("lb_target_group")
    service = single("ecs_service")
    task = single("ecs_task_definition")
    db = single("db_instance")
    db_group = single("db_subnet_group")
    bucket = single("s3_bucket")
    block = single("s3_bucket_public_access_block")
    versioning = single("s3_bucket_versioning")
    encryption = single("s3_bucket_server_side_encryption_configuration")
    ownership = single("s3_bucket_ownership_controls")
    scaling = single("appautoscaling_target")
    policy = single("appautoscaling_policy")
    logs = single("cloudwatch_log_group")

    def first(row, key):
        return next(iter(row.get(key) or []), {})

    network = first(service, "network_configuration")
    containers = json.loads(task.get("container_definitions") or "[]")
    endpoints = {e.get("service_name", "").split(".")[-1]: e for e in get("vpc_endpoint")}
    ecr_endpoints = {e.get("service_name", ""): e for e in get("vpc_endpoint")}
    region = inputs["region"]
    interface_endpoints = [
        ecr_endpoints.get(f"com.amazonaws.{region}.{name}", {})
        for name in ("ecr.api", "ecr.dkr", "logs", "secretsmanager")
    ]
    associations = {
        r.get("subnet_id"): r.get("route_table_id") for r in get("route_table_association")
    }
    private_routes = {associations.get(i) for i in ids["application"] | ids["database"]}
    public_routes = {associations.get(i) for i in ids["public"]}
    routes = [(r.get("route_table_id"), r) for r in get("route")]
    routes += [
        (table.get("id"), route) for table in get("route_table") for route in table.get("route", [])
    ]
    default_routes = [
        (table, route)
        for table, route in routes
        if route.get("destination_cidr_block", route.get("cidr_block")) == "0.0.0.0/0"
        or route.get("destination_ipv6_cidr_block", route.get("ipv6_cidr_block")) == "::/0"
    ]
    igw = single("internet_gateway")
    role_arns = {r.get("arn") for r in get("iam_role")}
    app_role = next((r for r in get("iam_role") if r.get("arn") == task.get("task_role_arn")), {})
    # Policies must be available as actual JSON rather than mock data-source output.
    app_documents = [
        p.get("policy") for p in get("iam_role_policy") if p.get("role") == app_role.get("name")
    ]
    app_documents += [p.get("policy") for p in app_role.get("inline_policy") or []]
    attached = [
        a for a in get("iam_role_policy_attachment") if a.get("role") == app_role.get("name")
    ]
    for attachment in attached:
        app_documents.extend(
            p.get("policy")
            for p in get("iam_policy")
            if p.get("arn") == attachment.get("policy_arn")
        )
    statements = []
    for document in app_documents:
        parsed = json.loads(document or "{}")
        rows = parsed.get("Statement", [])
        statements.extend(rows if isinstance(rows, list) else [rows])

    def as_list(value):
        return value if isinstance(value, list) else [value]

    s3_prefix = str(bucket.get("arn")) + "/" + inputs["object_prefix"] + "*"
    s3_actions = set()
    valid_policy = bool(statements) and all(
        any(p.get("arn") == a.get("policy_arn") for p in get("iam_policy")) for a in attached
    )
    secret_arn = first(db, "master_user_secret").get("secret_arn")
    for statement in statements:
        actions = set(as_list(statement.get("Action")))
        resources = as_list(statement.get("Resource"))
        if (
            statement.get("Effect") != "Allow"
            or "NotAction" in statement
            or "NotResource" in statement
        ):
            valid_policy = False
        elif actions <= {"s3:GetObject", "s3:PutObject"} and resources == [s3_prefix]:
            s3_actions.update(actions)
        elif actions == {"secretsmanager:GetSecretValue"} and resources == [secret_arn]:
            pass
        else:
            valid_policy = False

    checks = {
        "network_cidr": vpc.get("cidr_block") == inputs["vpc_cidr"],
        "subnet_tiers": len(subnets) == 6
        and all(
            len(rows) == 2
            and {s.get("availability_zone") for s in rows} == set(inputs["availability_zones"])
            and all(s.get("vpc_id") == vpc.get("id") for s in rows)
            for rows in tiers.values()
        ),
        "private_routes": bool(private_routes)
        and None not in private_routes
        and not get("nat_gateway")
        and not any(table in private_routes for table, _ in default_routes),
        "public_ingress_routes": bool(public_routes)
        and None not in public_routes
        and all(
            any(table == p and r.get("gateway_id") == igw.get("id") for table, r in default_routes)
            for p in public_routes
        ),
        "interface_endpoints": all(
            e.get("vpc_endpoint_type") == "Interface"
            and e.get("private_dns_enabled") is True
            and e.get("vpc_id") == vpc.get("id")
            and set(e.get("subnet_ids") or []) == ids["application"]
            for e in interface_endpoints
        ),
        "s3_endpoint": endpoints.get("s3", {}).get("vpc_endpoint_type") == "Gateway"
        and {associations.get(i) for i in ids["application"]}
        <= set(endpoints.get("s3", {}).get("route_table_ids") or []),
        "https": alb.get("internal") is False
        and set(alb.get("subnets") or []) == ids["public"]
        and listener.get("protocol") == "HTTPS"
        and listener.get("port") == 443
        and listener.get("certificate_arn") == inputs["certificate_arn"]
        and bool(listener.get("ssl_policy"))
        and listener.get("load_balancer_arn") == alb.get("arn")
        and first(listener, "default_action").get("target_group_arn") == target.get("arn"),
        "target_health": target.get("target_type") == "ip"
        and target.get("protocol") == "HTTP"
        and target.get("port") == inputs["container_port"]
        and first(target, "health_check").get("path") == inputs["health_check_path"],
        "ecs": service.get("launch_type") == "FARGATE"
        and network.get("assign_public_ip") is False
        and set(network.get("subnets") or []) == ids["application"]
        and service.get("task_definition") == task.get("arn")
        and first(service, "load_balancer").get("target_group_arn") == target.get("arn")
        and service.get("desired_count") == inputs["desired_count"]
        and str(task.get("cpu")) == str(inputs["cpu"])
        and str(task.get("memory")) == str(inputs["memory"])
        and task.get("network_mode") == "awsvpc"
        and "FARGATE" in (task.get("requires_compatibilities") or [])
        and any(
            c.get("image") == inputs["image"]
            and any(
                p.get("containerPort") == inputs["container_port"]
                for p in c.get("portMappings", [])
            )
            and c.get("logConfiguration", {}).get("logDriver") == "awslogs"
            and c.get("logConfiguration", {}).get("options", {}).get("awslogs-group")
            == logs.get("name")
            for c in containers
        ),
        "database": db.get("engine") == "postgres"
        and db.get("publicly_accessible") is False
        and db.get("storage_encrypted") is True
        and db.get("manage_master_user_password") is True
        and db.get("db_name") == inputs["database_name"]
        and db.get("instance_class") == inputs["database_class"]
        and db.get("allocated_storage") == inputs["database_storage_gib"]
        and db.get("backup_retention_period") == inputs["database_backup_days"]
        and db.get("db_subnet_group_name") == db_group.get("name")
        and set(db_group.get("subnet_ids") or []) == ids["database"],
        "s3": bucket.get("bucket") == inputs["bucket_name"]
        and bucket.get("force_destroy") is False
        and all(
            r.get("bucket") == bucket.get("id") for r in (block, encryption, versioning, ownership)
        )
        and all(
            block.get(key) is True
            for key in (
                "block_public_acls",
                "block_public_policy",
                "ignore_public_acls",
                "restrict_public_buckets",
            )
        )
        and first(versioning, "versioning_configuration").get("status") == "Enabled"
        and first(ownership, "rule").get("object_ownership") == "BucketOwnerEnforced"
        and first(first(encryption, "rule"), "apply_server_side_encryption_by_default").get(
            "sse_algorithm"
        )
        in {"AES256", "aws:kms"},
        "roles": task.get("task_role_arn") in role_arns
        and task.get("execution_role_arn") in role_arns
        and task.get("task_role_arn") != task.get("execution_role_arn"),
        "scoped_application_policy": valid_policy
        and s3_actions == {"s3:GetObject", "s3:PutObject"},
        "scaling": scaling.get("min_capacity") == inputs["min_capacity"]
        and scaling.get("max_capacity") == inputs["max_capacity"]
        and policy.get("resource_id") == scaling.get("resource_id")
        and first(policy, "target_tracking_scaling_policy_configuration").get("target_value")
        == inputs["cpu_target_percent"]
        and first(
            first(policy, "target_tracking_scaling_policy_configuration"),
            "predefined_metric_specification",
        ).get("predefined_metric_type")
        == "ECSServiceAverageCPUUtilization",
        "logging": logs.get("retention_in_days") == inputs["log_retention_days"],
        "outputs": all(
            outputs.get(name) is not None and outputs.get(name) == value
            for name, value in {
                "vpc_id": vpc.get("id"),
                "database_name": db.get("db_name"),
                "database_port": db.get("port"),
                "database_endpoint": db.get("address"),
                "credential_secret_arn": secret_arn,
                "document_bucket_name": bucket.get("bucket"),
                "document_bucket_arn": bucket.get("arn"),
                "application_role_arn": task.get("task_role_arn"),
                "log_group_name": logs.get("name"),
                "application_endpoint": "https://" + str(alb.get("dns_name")),
                "service_id": service.get("id"),
                "cluster_id": single("ecs_cluster").get("id"),
            }.items()
        )
        and all(
            set(outputs.get(f"{tier}_subnet_ids") or []) == subnet_ids
            for tier, subnet_ids in ids.items()
        ),
    }
    checks.update(
        security_group_checks(groups, outputs, inputs, interface_endpoints, endpoints.get("s3", {}))
    )
    checks["security_group_attachment"] = (
        set(alb.get("security_groups") or []) == {outputs.get("load_balancer_security_group_id")}
        and set(network.get("security_groups") or [])
        == {outputs.get("application_security_group_id")}
        and set(db.get("vpc_security_group_ids") or [])
        == {outputs.get("database_security_group_id")}
    )
    return checks


def grade(
    root: Path, output: Path, reviewed_sha: str, mirror: Path, *, variant: bool = False
) -> dict:
    """Run only an explicitly reviewed source snapshot with a trusted local provider mirror.

    HCL is executable configuration. Hash approval is a manual review gate, not a sandbox.
    The caller must independently isolate network/filesystem access before scoring agents.
    """
    files = source_files(root)
    if _identity(files) != reviewed_sha:
        raise ValueError("candidate source does not match reviewed hash")
    output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    result = {"status": "setup_failed", "commands": [], "source_identity": reviewed_sha}
    inputs = json.loads((CASE / "inputs.json").read_text())
    if variant:
        inputs.update(json.loads((CASE / "input-variant.json").read_text()))
    result["input_set"] = "variant" if variant else "primary"
    result["input_identity"] = hashlib.sha256(
        json.dumps(inputs, sort_keys=True).encode()
    ).hexdigest()
    result["started_at_unix"] = time.time()
    try:
        with tempfile.TemporaryDirectory(prefix="iac-production-") as directory:
            scratch = Path(directory)
            for name, data in files.items():
                target = scratch / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
            write_json(scratch / "fixture.auto.tfvars.json", inputs)
            test_path = scratch / "acceptance.tofutest.hcl"
            test_template = (CASE / "acceptance.tofutest.hcl").read_text()
            test_path.write_text(test_template.replace("command = apply", "command = plan"))
            home = scratch / "home"
            home.mkdir()
            config = scratch / "tofu.rc"
            config.write_text("disable_checkpoint = true\n")
            env = {
                "PATH": os.environ["PATH"],
                "HOME": str(home),
                "TF_CLI_CONFIG_FILE": str(config),
                "TF_IN_AUTOMATION": "1",
                "AWS_EC2_METADATA_DISABLED": "true",
            }
            commands = [
                ("fmt", ["tofu", "fmt", "-check", "-recursive"]),
                (
                    "init",
                    [
                        "tofu",
                        "init",
                        "-backend=false",
                        "-input=false",
                        "-plugin-dir=" + str(mirror.resolve()),
                    ],
                ),
                ("validate", ["tofu", "validate", "-no-color"]),
                (
                    "mock-plan",
                    ["tofu", "test", "-json", "-verbose", "-filter=acceptance.tofutest.hcl"],
                ),
                ("mock", ["tofu", "test", "-json", "-verbose", "-filter=acceptance.tofutest.hcl"]),
            ]
            for phase, argv in commands:
                if phase == "mock":
                    test_path.write_text(
                        test_template
                        + "\n"
                        + mock_identity_overrides((output / "mock-plan.stdout").read_text())
                    )
                proc = subprocess.run(argv, cwd=scratch, env=env, capture_output=True, timeout=180)
                (output / f"{phase}.stdout").write_bytes(proc.stdout)
                (output / f"{phase}.stderr").write_bytes(proc.stderr)
                result["commands"].append({"phase": phase, "exit": proc.returncode})
                if proc.returncode:
                    result["status"] = "setup_failed" if phase == "init" else "failed_checks"
                    return result
            result["checks"] = semantic_checks(
                mock_values((output / "mock.stdout").read_text()),
                inputs,
            )
            # Still requires separate security-group and execution-policy calibration.
            result["status"] = (
                "mock_pass_pending_security_review"
                if all(result["checks"].values())
                else "failed_checks"
            )
    except (OSError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired) as exc:
        result["error"] = str(exc)[:500]
    finally:
        result["seconds"] = round(time.monotonic() - started, 3)
        result["finished_at_unix"] = time.time()
        write_json(output / "result.json", result)
    return result


def summarize(run: Path) -> dict:
    """Compact comparison; never substitute missing usage or billed cost with zero."""
    rows = []
    for arm in ARMS:
        directory = run / arm
        manager_path = directory / "manager/result.json"
        grade_path = directory / "grade/result.json"
        variant_path = directory / "grade-variant/result.json"
        manager = json.loads(manager_path.read_text()) if manager_path.exists() else {}
        grade_result = json.loads(grade_path.read_text()) if grade_path.exists() else {}
        variant_result = json.loads(variant_path.read_text()) if variant_path.exists() else {}
        usage = manager.get("usage_events") or []
        workers = (manager.get("delegation") or {}).get("workers") or []
        worker_usage = [(worker.get("usage") or {}).get("reported_tokens") for worker in workers]

        def totals(records, keys):
            return {
                key: sum(row[key] for row in records)
                if records and all(type(row.get(key)) is int for row in records)
                else None
                for key in keys
            }

        start, end = manager.get("started_at_unix"), grade_result.get("finished_at_unix")
        rows.append(
            {
                "arm": arm,
                "manager_status": manager.get("status", "not_run"),
                "grade_status": grade_result.get("status", "not_run"),
                "variant_status": variant_result.get("status", "not_run"),
                "manager_seconds": manager.get("manager_seconds"),
                "delegation_seconds": (manager.get("delegation") or {}).get("seconds"),
                "grade_seconds": grade_result.get("seconds"),
                "elapsed_through_grade_seconds": round(end - start, 3)
                if start and end and end >= start
                else None,
                "frontier_tokens": totals(
                    usage, ("input_tokens", "cached_input_tokens", "output_tokens")
                ),
                "worker_tokens": totals(
                    worker_usage, ("input", "output", "reasoning", "cached_input", "cache_write")
                )
                if worker_usage and all(worker_usage)
                else None,
                "failed_checks": [
                    key for key, passed in grade_result.get("checks", {}).items() if not passed
                ],
                "billed_dollars": None,
                "accepted": None,
            }
        )
    return {"case_status": "unscored_pilot", "arms": rows}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    setup = sub.add_parser("prepare")
    setup.add_argument("output", type=Path)
    worker = sub.add_parser("delegate")
    worker.add_argument("run", type=Path)
    worker.add_argument("arm", choices=ARMS[1:])
    worker.add_argument("--model", required=True)
    worker.add_argument("--isolation-confirmed", action="store_true", required=True)
    manager = sub.add_parser("run-manager", help="unscored execution in an isolated environment")
    manager.add_argument("run", type=Path)
    manager.add_argument("arm", choices=ARMS)
    manager.add_argument("--model", required=True)
    manager.add_argument("--worker-model")
    manager.add_argument(
        "--isolation-confirmed",
        action="store_true",
        required=True,
        help="operator confirmed external isolation and runtime preflight",
    )
    identity = sub.add_parser("identity")
    identity.add_argument("workspace", type=Path)
    verify = sub.add_parser("grade")
    verify.add_argument("workspace", type=Path)
    verify.add_argument("output", type=Path)
    verify.add_argument("--reviewed-sha", required=True)
    verify.add_argument("--mirror", type=Path, required=True)
    verify.add_argument(
        "--variant", action="store_true", help="grade the same source with alternate inputs"
    )
    verify.add_argument("--isolation-confirmed", action="store_true", required=True)
    report = sub.add_parser("report")
    report.add_argument("run", type=Path)
    args = parser.parse_args()
    if args.command == "prepare":
        prepare(args.output.resolve())
    elif args.command == "delegate":
        result = delegate(args.run.resolve(), args.arm, args.model)
        print(json.dumps(result))
        raise SystemExit(result["status"] != "integrated_pending_full_acceptance")
    elif args.command == "run-manager":
        result = run_manager(args.run.resolve(), args.arm, args.model, args.worker_model)
        print(json.dumps(result))
        raise SystemExit(result["status"] != "manager_finished_pending_independent_grade")
    elif args.command == "identity":
        print(_identity(source_files(args.workspace)))
    elif args.command == "report":
        print(json.dumps(summarize(args.run.resolve()), indent=2))
    else:
        result = grade(
            args.workspace, args.output, args.reviewed_sha, args.mirror, variant=args.variant
        )
        print(json.dumps(result))
        raise SystemExit(result["status"] != "mock_pass_pending_security_review")


if __name__ == "__main__":
    main()
