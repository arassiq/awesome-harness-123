import subprocess
import sys
from pathlib import Path


def _run_harness(*args: str, cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "awesome_harness.cli", *args],
        cwd=cwd,
        capture_output=True,
        check=False,
        text=True,
    )


def test_init_apply_installs_portable_verification_policy_end_to_end(
    tmp_path: Path,
) -> None:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)

    initialized = _run_harness("init", ".", "--apply", cwd=tmp_path)

    assert initialized.returncode == 0, initialized.stderr
    instructions = (tmp_path / "AGENTS.md").read_text(encoding="utf-8")
    normalized_instructions = " ".join(instructions.split())
    assert "Verify new behavior through the user-facing end-to-end path" in normalized_instructions
    assert (
        "do not treat unit tests alone as sufficient product evidence"
        in normalized_instructions
    )
    assert (tmp_path / ".opencode/plugins/awesome-harness/index.ts").is_file()
    inspected = _run_harness("status", ".", cwd=tmp_path)
    assert inspected.returncode == 0, inspected.stdout + inspected.stderr
    assert "NOOP" in inspected.stdout

    status = subprocess.run(
        ["git", "status", "--short"],
        cwd=tmp_path,
        capture_output=True,
        check=True,
        text=True,
    )
    assert status.stdout == ""
