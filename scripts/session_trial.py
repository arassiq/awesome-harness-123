"""Direct live two-turn trial. Does not grant nested models private-directory access."""

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--model", default="opencode-go/deepseek-v4.1-flash")
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    root = output / "source"
    fixture = Path(__file__).resolve().parents[1] / "tests/fixtures/coordination"
    shutil.copytree(
        fixture, root, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", "*.pyc")
    )
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    store = output / "store"

    def cli(*words: str) -> dict[str, object]:
        completed = subprocess.run(
            [sys.executable, "-m", "awesome_harness.cli", "task", "--store", str(store), *words],
            capture_output=True,
            text=True,
            check=False,
        )
        if completed.returncode not in {0, 1}:
            raise RuntimeError(completed.stderr)
        value: dict[str, object] = json.loads(completed.stdout)
        print(
            json.dumps(
                {"operation": words[0], "status": value.get("status"), "task_id": value.get("id")}
            ),
            flush=True,
        )
        return value

    order = output / "order.json"
    order.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "objective": "Implement case-insensitive Markdown note search",
                "scope": ["notes.py"],
                "constraints": [
                    "Modify only notes.py; preserve acceptance files; do not commit or push"
                ],
                "acceptance": [
                    "Recursive Markdown-only search",
                    "Successful empty no-match output",
                    "Case-insensitive matching includes STRASSE matching Straße",
                ],
                "verify": [
                    sys.executable,
                    "-m",
                    "pytest",
                    "acceptance.py",
                    "unicode_acceptance.py",
                    "-q",
                    "--junitxml={junit}",
                ],
            }
        )
    )
    task_id = str(cli("create", str(order), "--root", str(root))["id"])
    first = cli("dispatch", task_id, "--model", args.model)
    if first["status"] != "reported" or not first.get("session_binding"):
        raise RuntimeError(f"Initial turn did not bind: {first}")
    before = cli("verify", task_id)
    second = cli(
        "followup",
        task_id,
        "--message",
        "Review the current implementation against the existing Unicode criterion: "
        "STRASSE must find Straße using Unicode case folding. If it is already correct, "
        "do not make gratuitous edits. Otherwise fix notes.py only. Preserve the original "
        "scope and acceptance files and write a fresh report at the requested new path.",
    )
    if second["status"] != "reported":
        raise RuntimeError(f"Follow-up did not report: {second}")
    assert second["session_binding"] == first["session_binding"]
    assert second["workspace"] == first["workspace"]
    assert second["attempt"] == first["attempt"]
    assert second["turn_id"] != first["turn_id"]
    after = cli("verify", task_id)
    result = {
        "task_id": task_id,
        "model": args.model,
        "binding": second["session_binding"],
        "same_session_workspace_attempt": True,
        "first_verification": before["verification"],
        "second_verification": after["verification"],
        "acceptance": "pending manager diff review",
    }
    (output / "result.json").write_text(json.dumps(result, indent=2))
    return 0 if after["status"] == "verified" else 1


if __name__ == "__main__":
    raise SystemExit(main())
