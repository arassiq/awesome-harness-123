"""Failure injection around real process launches and durable task claims."""

import json
import subprocess
import sys
import time
from pathlib import Path

import pytest
from test_coordination import setup

from awesome_harness.coordination import Coordinator


def cli(store: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "awesome_harness.cli", "task", "--store", str(store), *args],
        capture_output=True,
        text=True,
        check=False,
    )


@pytest.mark.parametrize("boundary", ["dispatch_claimed", "worker_started"])
def test_parent_death_does_not_allow_blind_relaunch(tmp_path: Path, boundary: str) -> None:
    coordinator, task_id, root = setup(tmp_path, [sys.executable, "app.py"])
    marker = tmp_path / "worker-finished"
    command = [sys.executable, "-c", f"from pathlib import Path; Path({str(marker)!r}).touch()"]
    controller = (
        "import os,sys\nfrom pathlib import Path\n"
        "from awesome_harness.coordination import Coordinator\n"
        "class Crashing(Coordinator):\n"
        " def _record(self,task,event):\n"
        f"  if event == {boundary!r}:\n"
        + ("   super()._record(task,event)\n" if boundary == "dispatch_claimed" else "")
        + "   os._exit(77)\n"
        "  super()._record(task,event)\n"
        f"Crashing(Path({str(coordinator.store)!r})).dispatch({task_id!r},command={command!r})\n"
    )
    crashed = subprocess.run([sys.executable, "-c", controller], cwd=root, check=False)
    assert crashed.returncode == 77
    task = coordinator.get(task_id)
    assert task["status"] == "starting"
    assert task["execution"]["pid"] is None
    if boundary == "worker_started":
        # Bounded test synchronization; not a product execution/retry cutoff.
        deadline = time.monotonic() + 5
        while not marker.exists() and time.monotonic() < deadline:
            time.sleep(0.01)
        assert marker.exists()
    else:
        assert not marker.exists()
    duplicate = cli(coordinator.store, "dispatch", task_id, "--command", *command)
    assert duplicate.returncode == 2
    rejected = cli(coordinator.store, "review", task_id, "--reason", "Bypass")
    assert rejected.returncode == 2
    unconfirmed = cli(coordinator.store, "recover", task_id, "--reason", "No proof")
    assert unconfirmed.returncode == 2
    reconciled = cli(
        coordinator.store,
        "recover",
        task_id,
        "--confirm-stopped",
        "--reason",
        "Fixture: controller exited; worker never launched or exited after its marker",
    )
    assert reconciled.returncode == 0, reconciled.stderr
    assert json.loads(reconciled.stdout)["status"] == "changes_requested"


def test_prepare_failure_leaves_task_assigned(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    coordinator, task_id, _ = setup(tmp_path, [sys.executable, "app.py"])
    original = Path.write_text

    def fail_prompt(self: Path, data: str, **kwargs: object) -> int:
        if self.name == "prompt.txt":
            raise OSError("fixture disk failure")
        return original(self, data)

    monkeypatch.setattr(Path, "write_text", fail_prompt)
    with pytest.raises(OSError, match="disk failure"):
        coordinator.dispatch(task_id, command=[sys.executable, "-c", "pass"])
    assert coordinator.get(task_id)["status"] == "assigned"
    assert len(coordinator.events(task_id)) == 1


def test_launch_failure_is_failed_not_running(tmp_path: Path) -> None:
    coordinator, task_id, _ = setup(tmp_path, [sys.executable, "app.py"])
    result = cli(coordinator.store, "dispatch", task_id, "--command", str(tmp_path / "missing"))
    assert result.returncode == 1
    task = json.loads(result.stdout)
    assert task["status"] == "worker_failed"
    assert task["execution"]["pid"] is None
    assert [event["status"] for event in coordinator.events(task_id)] == [
        "assigned",
        "starting",
        "worker_failed",
    ]


def test_recording_failure_after_spawn_marks_unknown(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    coordinator, task_id, _ = setup(tmp_path, [sys.executable, "app.py"])
    original_record = Coordinator._record
    original_popen = subprocess.Popen
    children: list[subprocess.Popen[bytes]] = []

    def record(self: Coordinator, task: dict[str, object], event: str) -> None:
        if event == "worker_started":
            raise RuntimeError("fixture recording failure")
        original_record(self, task, event)

    def spawn(*args: object, **kwargs: object) -> subprocess.Popen[bytes]:
        child = original_popen(*args, **kwargs)  # type: ignore[call-overload]
        children.append(child)
        return child

    monkeypatch.setattr(Coordinator, "_record", record)
    monkeypatch.setattr(subprocess, "Popen", spawn)
    try:
        with pytest.raises(RuntimeError, match="recording failure"):
            coordinator.dispatch(task_id, command=[sys.executable, "-c", "pass"])
        assert coordinator.get(task_id)["status"] == "unknown"
        assert coordinator.events(task_id)[-1]["event"] == "dispatch_interrupted"
    finally:
        for child in children:
            child.communicate(timeout=5)


def test_live_state_and_concurrent_dispatch_rejection(tmp_path: Path) -> None:
    coordinator, task_id, _ = setup(tmp_path, [sys.executable, "app.py"])
    gate = tmp_path / "release-worker"
    marker = tmp_path / "worker-ready"
    script = (
        "import sys,time\nfrom pathlib import Path\n"
        "sys.stdin.read()\n"
        f"Path({str(marker)!r}).touch()\n"
        f"while not Path({str(gate)!r}).exists(): time.sleep(.01)\n"
    )
    parent = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "awesome_harness.cli",
            "task",
            "--store",
            str(coordinator.store),
            "dispatch",
            task_id,
            "--command",
            sys.executable,
            "-c",
            script,
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        deadline = time.monotonic() + 5
        while not marker.exists() and time.monotonic() < deadline:
            time.sleep(0.01)
        assert marker.exists()
        live = json.loads(cli(coordinator.store, "show", task_id).stdout)
        assert live["status"] == "running"
        assert live["execution"]["pid"] > 0
        duplicate = cli(
            coordinator.store, "dispatch", task_id, "--command", sys.executable, "-c", "pass"
        )
        assert duplicate.returncode == 2
        events = coordinator.events(task_id, after=0, limit=2)
        assert [event["status"] for event in events] == ["assigned", "starting"]
        assert coordinator.events(task_id, after=events[-1]["sequence"])[0]["status"] == "running"
    finally:
        gate.touch()
        parent.communicate(timeout=10)
    assert coordinator.get(task_id)["status"] == "worker_failed"  # No report supplied.
