"""Opt-in real Docker integration exercised through the public manager CLI."""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from test_coordination import worker
from test_coordination_e2e import call

FIXTURE = Path(__file__).parent / "fixtures" / "services"


@pytest.mark.skipif(os.environ.get("HARNESS_DOCKER_E2E") != "1", reason="opt-in real Docker test")
@pytest.mark.parametrize("bad_readiness", [False, True])
def test_isolated_services_lifecycle(tmp_path: Path, bad_readiness: bool) -> None:
    root = tmp_path / "services"
    shutil.copytree(FIXTURE, root)
    if bad_readiness:
        compose = root / "compose.yaml"
        compose.write_text(
            compose.read_text().replace("pg_isready -U harness -d harness", '"false"')
        )
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    store = tmp_path / "store"
    order = tmp_path / "order.json"
    order.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "objective": "Verify isolated services",
                "scope": ["app.py"],
                "constraints": ["Preserve fixtures"],
                "acceptance": ["PostgreSQL and SQS round trips succeed with independent cleanup"],
                "verify": [
                    sys.executable,
                    "-m",
                    "pytest",
                    "acceptance.py",
                    "-q",
                    "--junitxml={junit}",
                ],
                "environment": {
                    "compose_file": "compose.yaml",
                    "wait_seconds": 3 if bad_readiness else 90,
                },
            }
        )
    )
    task = call(store, "create", str(order), "--root", str(root))
    task_id = str(task["id"])
    call(store, "dispatch", task_id, "--command", *worker())
    verified = call(store, "verify", task_id, code=1 if bad_readiness else 0)
    check = verified["verification"]
    assert isinstance(check, dict)
    manifest = json.loads((store / str(check["artifact_ref"])).read_text())
    assert manifest["outcome"] == ("infrastructure_failed" if bad_readiness else "passed")
    assert manifest["exit_code"] is None if bad_readiness else manifest["exit_code"] == 0
    assert manifest["environment"]["cleanup"]["exit_code"] == 0
    if not bad_readiness:
        assert check["cases"] == 2
    project = manifest["environment"]["project"]
    remaining = subprocess.run(
        ["docker", "ps", "-aq", "--filter", f"label=com.docker.compose.project={project}"],
        capture_output=True,
        text=True,
        check=True,
    )
    assert remaining.stdout.strip() == ""
