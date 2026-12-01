import json
import subprocess
import sys
from pathlib import Path

import pytest

from awesome_harness.coordination import CoordinationError, Coordinator, validate_report


def setup(tmp_path: Path, command: list[str]) -> tuple[Coordinator, str, Path]:
    root = tmp_path / "project"
    root.mkdir()
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    (root / "app.py").write_text("print('original')\n")
    coordinator = Coordinator(tmp_path / "store")
    task = coordinator.create(
        root,
        {
            "schema_version": 1,
            "objective": "Exercise verification boundaries",
            "scope": ["app.py"],
            "constraints": ["Preserve other files"],
            "acceptance": ["Public command succeeds"],
            "verify": command,
        },
    )
    return coordinator, task["id"], root


def worker(extra: str = "") -> list[str]:
    script = (
        "import json,sys\nfrom pathlib import Path\n"
        "prompt=sys.stdin.read()\n"
        "p=Path(prompt.split('Write a JSON report to ',1)[1].split('. Report must',1)[0])\n"
        + extra
        + "p.write_text(json.dumps({'action':'Inspected app.py','state':'Verification pending',"
        "'result':'Request review','evidence':['app.py'],'unresolved':[]}))\n"
    )
    return [sys.executable, "-c", script]


def test_stale_source_cannot_verify_or_be_accepted(tmp_path: Path) -> None:
    coordinator, task_id, root = setup(tmp_path, [sys.executable, "app.py"])
    coordinator.dispatch(task_id, command=worker())
    coordinator.verify(task_id)
    workspace = Path(coordinator.get(task_id)["workspace"])
    (workspace / "app.py").write_text("print('changed')\n")
    with pytest.raises(CoordinationError, match="stale"):
        coordinator.review(task_id, accept=True, reason="Review")
    with pytest.raises(CoordinationError, match="source changed"):
        coordinator.verify(task_id)


def test_missing_junit_is_incomplete_not_passed(tmp_path: Path) -> None:
    coordinator, task_id, _ = setup(tmp_path, [sys.executable, "-c", "pass", "{junit}"])
    coordinator.dispatch(task_id, command=worker())
    task = coordinator.verify(task_id)
    assert task["verification"]["exit_code"] == 0
    assert task["verification"]["outcome"] == "incomplete"
    with pytest.raises(CoordinationError, match="passed verification"):
        coordinator.review(task_id, accept=True, reason="Review")


def test_scope_violation_and_duplicate_dispatch(tmp_path: Path) -> None:
    coordinator, task_id, _ = setup(tmp_path, [sys.executable, "app.py"])
    task = coordinator.dispatch(task_id, command=worker("Path('other.py').write_text('pass')\n"))
    assert task["status"] == "worker_failed"
    assert task["worker_observation"]["outside_scope"] == ["other.py"]
    with pytest.raises(CoordinationError, match="dispatch requires"):
        coordinator.dispatch(task_id, command=worker())


def test_missing_worker_report_and_oversized_report(tmp_path: Path) -> None:
    coordinator, task_id, _ = setup(tmp_path, [sys.executable, "app.py"])
    task = coordinator.dispatch(task_id, command=[sys.executable, "-c", "pass"])
    assert task["status"] == "worker_failed"
    assert task["worker_observation"]["exit_code"] == 0
    with pytest.raises(CoordinationError, match="4096"):
        validate_report(
            {
                "action": "a" * 4096,
                "state": "s",
                "result": "r",
                "unresolved": [],
                "evidence": [],
            }
        )
    events = coordinator.events(task_id)
    assert [event["event"] for event in events] == [
        "created",
        "dispatch_claimed",
        "worker_started",
        "dispatch_finished",
    ]
    assert json.loads(
        (coordinator.store / "artifacts" / task["attempt"] / "work-order.json").read_text()
    )
