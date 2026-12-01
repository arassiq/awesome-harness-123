"""Git-backed attempt isolation without changing the source index or branch."""

from __future__ import annotations

import os
import subprocess
import tempfile
from pathlib import Path


def git(
    root: Path, *args: str, data: bytes | None = None, environment: dict[str, str] | None = None
) -> str:
    result = subprocess.run(
        ["git", "-C", str(root), *args],
        input=data,
        capture_output=True,
        check=False,
        env=environment,
    )
    if result.returncode:
        raise ValueError(result.stderr.decode(errors="replace")[:1000])
    return result.stdout.decode().strip()


def snapshot(root: Path, files: dict[str, bytes]) -> str:
    """Create an unreachable snapshot commit; never stage or commit on the user's branch."""
    with tempfile.TemporaryDirectory(prefix="harness-index-") as temporary:
        environment = dict(os.environ, GIT_INDEX_FILE=str(Path(temporary) / "index"))
        environment.update(
            GIT_AUTHOR_NAME="Harness Snapshot",
            GIT_AUTHOR_EMAIL="snapshot@harness.invalid",
            GIT_COMMITTER_NAME="Harness Snapshot",
            GIT_COMMITTER_EMAIL="snapshot@harness.invalid",
        )
        git(root, "read-tree", "--empty", environment=environment)
        for name, content in files.items():
            blob = git(root, "hash-object", "-w", "--stdin", data=content)
            mode = "100755" if (root / name).stat().st_mode & 0o111 else "100644"
            git(
                root,
                "update-index",
                "--add",
                "--cacheinfo",
                mode,
                blob,
                name,
                environment=environment,
            )
        tree = git(root, "write-tree", environment=environment)
        return git(
            root,
            "commit-tree",
            tree,
            data=b"Harness isolated source snapshot\n",
            environment=environment,
        )


def provision(root: Path, destination: Path, commit: str) -> None:
    """Only create fresh, detached, per-attempt worktrees. Never reuse an old checkout."""
    git(root, "worktree", "add", "--detach", str(destination), commit)
