"""Verification must describe and execute in its captured checkout, not the manager's."""

import json
import subprocess
import sys
from pathlib import Path

import pytest
from test_coordination_e2e import call


def test_verification_pwd_matches_snapshot(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "source"
    root.mkdir()
    (root / "verify.py").write_text(
        "import os\nfrom pathlib import Path\n"
        "assert Path(os.environ['PWD']).resolve() == Path.cwd().resolve()\n"
        f"assert Path.cwd().resolve() != Path({str(root)!r}).resolve()\n"
        "assert Path('verify.py').is_file()\n"
        "Path('verification-only.txt').write_text('temporary checkout only')\n"
    )
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    monkeypatch.setenv("PWD", str(root))
    store = tmp_path / "store"
    order = tmp_path / "order.json"
    order.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "objective": "Verify captured source without changing either checkout",
                "scope": ["verify.py"],
                "constraints": ["No source edits needed"],
                "acceptance": ["Verification executes in its own captured checkout"],
                "verify": [sys.executable, "verify.py"],
            }
        )
    )
    worker = tmp_path / "worker.py"
    worker.write_text(
        "import json,sys\nfrom pathlib import Path\n"
        "prompt=sys.stdin.read()\n"
        "report=Path(prompt.split('Write a JSON report to ',1)[1].split('. Report must',1)[0])\n"
        "report.write_text(json.dumps({'action':'Inspected verification fixture',"
        "'state':'No source changes','result':'Ready for verification',"
        "'unresolved':[],'evidence':['verify.py']}))\n"
    )
    task_id = str(call(store, "create", str(order), "--root", str(root))["id"])
    dispatched = call(store, "dispatch", task_id, "--command", sys.executable, str(worker))
    verified = call(store, "verify", task_id)
    assert verified["status"] == "verified"
    workspace = Path(str(dispatched["workspace"]))
    assert not (workspace / "verification-only.txt").exists()
    assert not (root / "verification-only.txt").exists()
