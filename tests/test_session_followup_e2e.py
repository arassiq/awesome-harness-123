"""A controlled OpenCode executable verifies CLI session routing without model calls."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
from test_coordination_e2e import call

from awesome_harness.coordination import Coordinator


@pytest.mark.parametrize(
    ("wrong_session", "drift"),
    [(True, "none"), (False, "source"), (False, "missing"), (False, "order")],
)
def test_bound_followup_reuses_exact_workspace_and_session(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, wrong_session: bool, drift: str
) -> None:
    root = tmp_path / "source"
    root.mkdir()
    (root / "app.py").write_text("print('before')\n")
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    binaries = tmp_path / "bin"
    binaries.mkdir()
    fake = binaries / "opencode"
    fake.write_text(
        f"#!{sys.executable}\n"
        "import sys,json,os\nfrom pathlib import Path\n"
        "assert Path(os.environ['PWD']).resolve() == Path.cwd().resolve()\n"
        "prompt=sys.argv[-1]\n"
        "report=Path(prompt.split('Write a JSON report to ',1)[1].split('. Report must',1)[0])\n"
        "session='ses_fixture_specific'\n"
        "assert sys.argv[sys.argv.index('--model')+1] == 'fixture/model'\n"
        "if '--session' in sys.argv:\n"
        " assert sys.argv[sys.argv.index('--session')+1] == session\n"
        " assert Path('app.py').read_text() == \"print('first')\\n\"\n"
        " Path('app.py').write_text(\"print('second')\\n\")\n"
        "else: Path('app.py').write_text(\"print('first')\\n\")\n"
        "if os.environ.get('FIXTURE_WRONG_SESSION'): session='ses_wrong'\n"
        "report.write_text(json.dumps({'action':'Updated app.py','state':'Observed file',"
        "'result':'Verify separately','evidence':['app.py'],'unresolved':[]}))\n"
        "print(json.dumps({'type':'step_finish','sessionID':session,"
        "'part':{'tokens':{'input':10,'output':5,'cache':{'read':0,'write':0}},'cost':0}}))\n"
    )
    fake.chmod(0o755)
    monkeypatch.setenv("PATH", str(binaries) + os.pathsep + os.environ["PATH"])
    store = tmp_path / "store"
    order = tmp_path / "order.json"
    order.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "objective": "Two-step scoped fixture change",
                "scope": ["app.py"],
                "constraints": ["Keep the assignment fixed"],
                "acceptance": ["The program executes"],
                "verify": [sys.executable, "app.py"],
            }
        )
    )
    task_id = str(call(store, "create", str(order), "--root", str(root))["id"])
    first = call(store, "dispatch", task_id, "--model", "fixture/model")
    verified = call(store, "verify", task_id)
    if wrong_session:
        monkeypatch.setenv("FIXTURE_WRONG_SESSION", "1")
    second = call(
        store,
        "followup",
        task_id,
        "--message",
        "Apply the second in-scope change",
        code=1 if wrong_session else 0,
    )
    if wrong_session:
        assert second["session_binding"] is None
        assert second["status"] == "worker_failed"
        refused = call(store, "followup", task_id, "--message", "Continue", code=2)
        assert "completed unaccepted" in str(refused["error"])
        return
    assert first["session_binding"] == second["session_binding"]
    assert first["workspace"] == second["workspace"]
    assert first["attempt"] == second["attempt"]
    assert first["turn_id"] != second["turn_id"]
    assert second["verification"] is None
    assert second["review"] is None
    checked = call(store, "verify", task_id)
    manifest_ref = checked["verification"]["artifact_ref"]
    manifest = json.loads((store / manifest_ref).read_text())
    assert manifest["turn_id"] == second["turn_id"]
    assert checked["verification"]["run_id"] != verified["verification"]["run_id"]
    assert (root / "app.py").read_text() == "print('before')\n"
    workspace = Path(str(second["workspace"]))
    assert (workspace / "app.py").read_text() == "print('second')\n"
    sessions = subprocess.run(
        [sys.executable, "-m", "awesome_harness.cli", "task", "--store", str(store), "sessions"],
        capture_output=True,
        text=True,
        check=True,
    )
    history = json.loads(sessions.stdout)[0]["turns"]
    assert len(history) == 2
    assert all(turn["usage"]["steps"] == 1 for turn in history)
    assert history[0]["artifact_ref"] != history[1]["artifact_ref"]
    for turn in history:
        assert (store / turn["artifact_ref"] / "worker-report.json").is_file()
    # Inject drift only after a successful two-turn public workflow.
    if drift == "source":
        (workspace / "app.py").write_text("print('external edit')\n")
        expected = "changed since"
    elif drift == "missing":
        workspace.rename(workspace.with_name(workspace.name + "-moved"))
        expected = "bound workspace is missing"
    else:
        coordinator = Coordinator(store)
        task = coordinator.get(task_id)
        task["order"]["objective"] = "Different assignment after binding"
        task["version"] += 1
        coordinator._record(task, "test_assignment_drift")
        expected = "work order changed"
    refused = call(store, "followup", task_id, "--message", "Continue", code=2)
    assert expected in str(refused["error"])
    assert len(Coordinator(store).get(task_id)["turns"]) == 2
