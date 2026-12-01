"""Acceptance fixed by the manager before dispatch: test the public CLI."""

import subprocess
import sys
from pathlib import Path


def test_recursive_case_insensitive_search(tmp_path: Path) -> None:
    (tmp_path / "course").mkdir()
    (tmp_path / "course" / "queues.md").write_text("Studying SQS retries\n")
    (tmp_path / "unrelated.md").write_text("Linear algebra\n")
    (tmp_path / "private.txt").write_text("SQS\n")
    result = subprocess.run(
        [sys.executable, "notes.py", str(tmp_path), "sqs"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == ["course/queues.md"]


def test_no_matches(tmp_path: Path) -> None:
    result = subprocess.run(
        [sys.executable, "notes.py", str(tmp_path), "missing"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0
    assert result.stdout == ""
