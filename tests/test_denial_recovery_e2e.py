"""Coordinator captures tool denials without promoting claims or retrying workers."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
from test_coordination_e2e import call


@pytest.mark.parametrize("outcome", ["recovered", "missing_report", "exit", "prose_only"])
def test_denial_recovery(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, outcome: str) -> None:
    root = tmp_path / "source"
    root.mkdir()
    (root / "app.py").write_text("print('unchanged')\n")
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    binaries = tmp_path / "bin"
    binaries.mkdir()
    marker = tmp_path / "starts.txt"
    fake = binaries / "opencode"
    fake.write_text(
        f"#!{sys.executable}\n"
        "import json,sys\nfrom pathlib import Path\n"
        f"outcome={outcome!r}\nmarker=Path({str(marker)!r})\n"
        "marker.write_text(marker.read_text()+'start\\n' if marker.exists() else 'start\\n')\n"
        "assert sys.argv[1:3] == ['run','--auto']\n"
        "assert '--standalone' in sys.argv\n"
        "prompt=sys.argv[-1]\n"
        "report=Path(prompt.split('Write a JSON report to ',1)[1].split('. Report must',1)[0])\n"
        "event={'type':'tool_use','sessionID':'ses_denial_fixture','part':{"
        "'id':'call-denied','messageID':'msg-denied','tool':'read',"
        "'state':{'status':'error','input':{'path':'.env'},'error':'Permission denied: read'}}}\n"
        "if outcome=='prose_only':\n"
        " event={'type':'text','part':{'text':'Permission denied: read'}}\n"
        "print(json.dumps(event))\n"
        "print(json.dumps({'type':'step_finish','sessionID':'ses_denial_fixture',"
        "'part':{'tokens':{'input':10,'output':5}}}))\n"
        "if outcome in ('recovered','prose_only'):\n"
        " report.write_text(json.dumps({'action':'Finished allowed work','state':'Ready',"
        "'result':'Verify independently','evidence':['app.py'],'unresolved':[]}))\n"
        "raise SystemExit(3 if outcome=='exit' else 0)\n"
    )
    fake.chmod(0o755)
    monkeypatch.setenv("PATH", str(binaries) + os.pathsep + os.environ["PATH"])
    order = tmp_path / "order.json"
    order.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "objective": "Finish allowed work without bypassing a denial",
                "scope": ["app.py"],
                "constraints": ["Do not change permissions"],
                "acceptance": ["Program executes"],
                "verify": [sys.executable, "app.py"],
            }
        )
    )
    store = tmp_path / "store"
    task_id = str(call(store, "create", str(order), "--root", str(root))["id"])
    failed = outcome in {"missing_report", "exit"}
    result = call(store, "dispatch", task_id, "--model", "fixture/model", code=1 if failed else 0)
    observation = result["worker_observation"]
    permissions = observation["permissions"]
    assert permissions["available"]
    assert permissions["denied_record_count"] == (0 if outcome == "prose_only" else 1)
    if outcome != "prose_only":
        denial = permissions["denials"][0]
        assert denial["tool"] == "read"
        assert denial["call_id"] == "call-denied"
        assert denial["session_id"] == "ses_denial_fixture"
        raw = (store / denial["artifact_ref"]).read_text().splitlines()[denial["line"] - 1]
        assert json.loads(raw)["part"]["state"]["error"] == "Permission denied: read"
        assert "input" not in denial  # Raw arguments stay out of the bounded default view.
    if failed:
        assert result["status"] == "worker_failed"
        assert observation["recovery"]["reason"] == "worker_failed_with_observed_denials"
        assert Path(result["workspace"]).is_dir()
        assert result["report"] is None
        assert "passed verification" in str(
            call(store, "review", task_id, "--accept", "--reason", "Trust", code=2)["error"]
        )
        call(store, "followup", task_id, "--message", "Retry", code=2)
    else:
        assert result["status"] == "reported"
        assert "recovery" not in observation
        assert call(store, "verify", task_id)["status"] == "verified"
        assert (
            call(store, "review", task_id, "--accept", "--reason", "Reviewed")["status"]
            == "accepted"
        )
    assert marker.read_text() == "start\n"
    assert (root / "app.py").read_text() == "print('unchanged')\n"
    history = json.loads(
        subprocess.run(
            [
                sys.executable,
                "-m",
                "awesome_harness.cli",
                "task",
                "--store",
                str(store),
                "sessions",
            ],
            capture_output=True,
            text=True,
            check=True,
        ).stdout
    )
    assert history[0]["turns"][0]["permissions"] == permissions
