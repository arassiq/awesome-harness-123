"""Actual Git checkouts: retries cannot share their writable working tree."""

import subprocess
import sys
from pathlib import Path

from test_coordination import setup, worker


def test_retries_get_distinct_worktrees_and_preserve_origin(tmp_path: Path) -> None:
    coordinator, task_id, root = setup(tmp_path, [sys.executable, "app.py"])
    before = subprocess.check_output(["git", "-C", str(root), "status", "--porcelain"])
    first = coordinator.dispatch(
        task_id, command=worker("Path('app.py').write_text(\"print('first')\\n\")\n")
    )
    first_workspace = Path(first["workspace"])
    assert (first_workspace / ".git").is_file()
    assert (root / "app.py").read_text() == "print('original')\n"
    coordinator.review(task_id, accept=False, reason="Refine implementation")
    second = coordinator.dispatch(task_id, command=worker())
    second_workspace = Path(second["workspace"])
    assert second_workspace != first_workspace
    assert (second_workspace / "app.py").read_text() == "print('first')\n"
    (first_workspace / "app.py").write_text("print('old worker resumed')\n")
    assert (second_workspace / "app.py").read_text() == "print('first')\n"
    assert subprocess.check_output(["git", "-C", str(root), "status", "--porcelain"]) == before
    assert coordinator.verify(task_id)["verification"]["outcome"] == "passed"
