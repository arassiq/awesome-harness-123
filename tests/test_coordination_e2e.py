"""Exercise coordination through the same process CLI used by a manager."""

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

FIXTURE = Path(__file__).parent / "fixtures" / "coordination"


def call(store: Path, *args: str, code: int = 0) -> dict[str, object]:
    completed = subprocess.run(
        [sys.executable, "-m", "awesome_harness.cli", "task", "--store", str(store), *args],
        capture_output=True,
        text=True,
        check=False,
    )
    assert completed.returncode == code, completed.stdout + completed.stderr
    if code == 2:
        return {"error": completed.stderr}
    result: dict[str, object] = json.loads(completed.stdout)
    return result


@pytest.mark.parametrize("fix", [True, False])
def test_public_cli_worker_verification_review(tmp_path: Path, fix: bool) -> None:
    root = tmp_path / "project"
    shutil.copytree(FIXTURE, root)
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    store = tmp_path / "store"
    order = tmp_path / "order.json"
    order.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "objective": (
                    "Make note search case insensitive while preserving recursive Markdown search"
                ),
                "scope": ["notes.py"],
                "constraints": ["Do not change acceptance.py"],
                "acceptance": [
                    "The public CLI finds mixed-case content and excludes non-Markdown files"
                ],
                "verify": [
                    sys.executable,
                    "-m",
                    "pytest",
                    "acceptance.py",
                    "-q",
                    "--junitxml={junit}",
                ],
            }
        )
    )
    created = call(store, "create", str(order), "--root", str(root))
    task_id = str(created["id"])
    worker = tmp_path / "worker.py"
    worker.write_text(
        "import json,sys\nfrom pathlib import Path\n"
        "prompt=sys.stdin.read()\n"
        "report=Path(prompt.split('Write a JSON report to ',1)[1].split('. Report must',1)[0])\n"
        + (
            "p=Path('notes.py'); p.write_text(p.read_text().replace("
            "'args.query in path.read_text()', "
            "'args.query.casefold() in path.read_text().casefold()'))\n"
            if fix
            else ""
        )
        + "print('verbose worker output ' * 10000)\n"
        "report.write_text(json.dumps({'action':'Inspected note search',"
        "'state':'See notes.py; verification pending','result':'Ready for independent checks',"
        "'unresolved':[],'evidence':['notes.py']}))\n"
    )
    dispatched = call(store, "dispatch", task_id, "--command", sys.executable, str(worker))
    assert dispatched["status"] == "reported"
    workspace = Path(str(dispatched["workspace"]))
    assert workspace != root
    assert (root / "notes.py").read_bytes() == (FIXTURE / "notes.py").read_bytes()
    if fix:
        assert (workspace / "notes.py").read_bytes() != (root / "notes.py").read_bytes()
    assert "verbose worker output" not in json.dumps(dispatched)
    verified = call(store, "verify", task_id, code=0 if fix else 1)
    check = verified["verification"]
    assert isinstance(check, dict)
    assert check["cases"] == 2
    assert check["failed_count"] == (0 if fix else 1)
    manifest = json.loads((store / str(check["artifact_ref"])).read_text())
    assert manifest["task_id"] == task_id
    assert manifest["attempt_id"] == dispatched["attempt"]
    assert "junit.xml" in manifest["artifacts"]
    assert (root / "acceptance.py").read_bytes() == (FIXTURE / "acceptance.py").read_bytes()
    if fix:
        reviewed = call(store, "review", task_id, "--accept", "--reason", "Reviewed CLI evidence")
        assert reviewed["status"] == "accepted"
    else:
        rejected = call(store, "review", task_id, "--accept", "--reason", "Try acceptance", code=2)
        assert "passed verification" in str(rejected["error"])
    assert call(store, "show", task_id)["status"] == ("accepted" if fix else "verification_failed")
