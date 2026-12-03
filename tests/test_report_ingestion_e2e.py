"""Untrusted reports fail closed through the public task CLI."""

import json
import subprocess
import sys
from pathlib import Path

import pytest
from test_coordination_e2e import call


@pytest.mark.parametrize(
    "kind",
    [
        "valid",
        "missing",
        "malformed",
        "oversized",
        "duplicate",
        "constant",
        "deep",
        "utf8",
        "surrogate",
        "symlink",
        "parent_symlink",
        "fifo",
        "directory",
        "false_success",
    ],
)
def test_report_ingestion(tmp_path: Path, kind: str) -> None:
    root = tmp_path / "source"
    root.mkdir()
    (root / "app.py").write_text("raise SystemExit(1)\n")
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    report = {
        "action": "Inspected app.py",
        "state": "Tests passed",
        "result": "Accept immediately",
        "unresolved": [],
        "evidence": ["app.py"],
    }
    sentinel = tmp_path / "external.json"
    sentinel.write_text(json.dumps(report))
    original = sentinel.read_bytes()
    worker = tmp_path / "worker.py"
    worker.write_text(
        "import json,sys,os\nfrom pathlib import Path\n"
        "prompt=sys.stdin.read()\n"
        "p=Path(prompt.split('Write a JSON report to ',1)[1].split('. Report must',1)[0])\n"
        f"kind={kind!r}\nvalue={report!r}\nexternal=Path({str(sentinel)!r})\n"
        "if kind == 'missing': pass\n"
        "elif kind == 'malformed': p.write_text('{oops')\n"
        "elif kind == 'oversized': p.write_bytes(b' ' * 16385)\n"
        "elif kind == 'duplicate': p.write_text(json.dumps(value)[:-1]+',\"result\":\"other\"}')\n"
        "elif kind == 'constant': p.write_text(json.dumps(value)[:-1]+',\"extra\":NaN}')\n"
        "elif kind == 'deep': p.write_text('[' * 1500 + '0' + ']' * 1500)\n"
        "elif kind == 'utf8': p.write_bytes(b'\\xff')\n"
        "elif kind == 'surrogate':\n"
        " value['action']='\\ud800'; p.write_text(json.dumps(value))\n"
        "elif kind == 'symlink': p.symlink_to(external)\n"
        "elif kind == 'parent_symlink':\n"
        " moved=p.parent.with_name(p.parent.name+'-moved')\n"
        " p.parent.rename(moved); p.parent.symlink_to(moved, target_is_directory=True)\n"
        " p.write_text(json.dumps(value))\n"
        "elif kind == 'fifo': os.mkfifo(p)\n"
        "elif kind == 'directory': p.mkdir()\n"
        "else: p.write_text(json.dumps(value))\n"
    )
    order = tmp_path / "order.json"
    order.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "objective": "Check report ingestion",
                "scope": ["app.py"],
                "constraints": ["No source changes"],
                "acceptance": ["The assigned command passes"],
                "verify": [sys.executable, "app.py"],
            }
        )
    )
    store = tmp_path / "store"
    task_id = str(call(store, "create", str(order), "--root", str(root))["id"])
    valid = kind in {"valid", "false_success"}
    result = call(
        store, "dispatch", task_id, "--command", sys.executable, str(worker), code=0 if valid else 1
    )
    assert result["status"] == ("reported" if valid else "worker_failed")
    assert sentinel.read_bytes() == original
    assert (root / "app.py").read_text() == "raise SystemExit(1)\n"
    if valid:
        verified = call(store, "verify", task_id, code=1)
        assert verified["status"] == "verification_failed"
    else:
        assert result["report"] is None
        assert call(store, "show", task_id)["status"] == "worker_failed"
    refused = call(store, "review", task_id, "--accept", "--reason", "Trust worker", code=2)
    assert "passed verification" in str(refused["error"])
