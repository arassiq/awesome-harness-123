import json
import subprocess
import sys
from pathlib import Path


def test_second_worktree_bootstraps_locally_without_replacing_team_instructions(tmp_path: Path):
    primary = tmp_path / "primary"
    second = tmp_path / "second"
    subprocess.run(["git", "init", "-q", str(primary)], check=True)
    instructions = "# Team instructions\nKeep our public API stable.\n"
    (primary / "AGENTS.md").write_text(instructions)
    subprocess.run(["git", "-C", str(primary), "add", "AGENTS.md"], check=True)
    subprocess.run(
        [
            "git",
            "-C",
            str(primary),
            "-c",
            "user.name=Fixture",
            "-c",
            "user.email=fixture@example.invalid",
            "commit",
            "-qm",
            "fixture",
        ],
        check=True,
    )
    assert _run_harness("init", ".", "--apply", cwd=primary).returncode == 0
    subprocess.run(
        ["git", "-C", str(primary), "worktree", "add", "--detach", "-q", str(second)], check=True
    )
    assert not (second / "harness.toml").exists()
    assert _run_harness("status", ".", cwd=second).returncode != 0
    initialized = _run_harness("init", ".", "--apply", cwd=second)
    assert initialized.returncode == 0, initialized.stderr
    assert (second / "AGENTS.md").read_text() == instructions
    read = _run_harness("norms", "read", ".", "--id", "architecture.project_structure", cwd=second)
    assert read.returncode == 0 and "architecture.project_structure" in read.stdout
    assert "norms_search" in (second / ".opencode/plugins/awesome-harness/index.ts").read_text()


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
    assert "norms/INDEX.md" in instructions
    assert "harness norms resolve" in instructions
    assert "Do not load the whole norm library by default." in normalized_instructions
    assert "Verify new behavior through the user-facing end-to-end path" in normalized_instructions
    assert "do not treat unit tests alone as sufficient product evidence" in normalized_instructions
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


def test_project_structure_norm_vendors_and_resolves_only_for_relevant_tasks(
    tmp_path: Path,
) -> None:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    initialized = _run_harness("init", ".", cwd=tmp_path)
    assert initialized.returncode == 0, initialized.stderr
    norm = tmp_path / "norms/architecture/project-structure.md"
    assert norm.is_file()
    original = norm.read_bytes()
    checked = _run_harness("norms", "validate", ".", "--json", cwd=tmp_path)
    assert checked.returncode == 0, checked.stderr
    for task in ("design", "scaffolding", "refactoring"):
        resolved = _run_harness("norms", "resolve", ".", "--task", task, "--json", cwd=tmp_path)
        assert resolved.returncode == 0, resolved.stderr
        selected = json.loads(resolved.stdout)
        assert [norm["id"] for norm in selected] == ["architecture.project_structure"]
        assert selected[0]["priority"] == "advisory"
        assert selected[0]["delivery"] == "scoped"
    unrelated = _run_harness(
        "norms", "resolve", ".", "--task", "implementation", "--json", cwd=tmp_path
    )
    assert unrelated.returncode == 0, unrelated.stderr
    assert json.loads(unrelated.stdout) == []
    # Vendored norms belong to the target; initialization must not overwrite user edits.
    norm.write_bytes(original + b"\nPersonal review note.\n")
    repeated = _run_harness("init", ".", cwd=tmp_path)
    assert repeated.returncode == 0, repeated.stderr
    assert norm.read_bytes() == original + b"\nPersonal review note.\n"
