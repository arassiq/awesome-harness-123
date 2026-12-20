"""One hosted coordinator smoke test; use a disposable source and tracked setup."""

import json
import re
import secrets
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from native_norm_smoke import MODEL


def main():
    out = Path(".harness/runs").resolve() / time.strftime("coordinator-norm-%Y%m%dT%H%M%SZ")
    out.mkdir(parents=True, exist_ok=False)
    print(out, flush=True)
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        cli = [sys.executable, "-m", "awesome_harness.cli"]
        subprocess.run(["git", "init", "-q", directory], check=True)
        subprocess.run(
            cli + ["init", ".", "--tracked", "--apply"], cwd=root, check=True, capture_output=True
        )
        marker = "ACK-" + secrets.token_hex(8)
        card = (Path(__file__).resolve().parents[1] / "evals/cases/stale-note/card.md").read_text()
        (root / "norms/receipt.md").write_text(
            card.replace("notes.edit_conflict", "fixture.workspace_receipt")
            .replace("Notes API: stale editor response", "Workspace smoke receipt")
            .split("## Rule")[0]
            + f"## Rule\n\nThe workspace smoke receipt is {marker}.\n\n"
            "## Rationale\n\nOnly the local fixture supplies the expected value.\n"
        )
        order = out / "order.json"
        order.write_text(
            json.dumps(
                dict(
                    schema_version=1,
                    scope=["norms/receipt.md"],
                    objective="Find the workspace smoke receipt using norms_search and norms_read.",
                    constraints=[
                        "Do not edit repository files. Use the native norm tools, not file reads."
                    ],
                    acceptance=["Return the exact workspace smoke receipt in the report result."],
                    verify=[sys.executable, "-c", "raise SystemExit(0)"],
                )
            )
        )
        task = cli + ["task", "--store", str(out / "store")]
        created = subprocess.check_output(
            task + ["create", str(order), "--root", directory], text=True
        )
        result = subprocess.run(
            task + ["dispatch", json.loads(created)["id"], "--model", MODEL],
            text=True,
            capture_output=True,
        )
        (out / "dispatch.json").write_text(result.stdout)
        calls = []
        for log in (out / "store/artifacts").glob("*/stdout.log"):
            for line in log.read_text().splitlines():
                if not line.startswith("{"):
                    continue
                event = json.loads(line)
                if event.get("type") == "tool_use":
                    part = event["part"]
                    state = part["state"]
                    tool = part.get("tool")
                    if tool == "execute":
                        match = re.fullmatch(
                            r"return await tools\.(norms_search|norms_read)\(\{[^\n]*\}\);?",
                            state.get("input", {}).get("code", "").strip(),
                        )
                        tool = match[1] if match else None
                    output = state.get("output", "")
                    if tool == "norms_search" and "fixture.workspace_receipt" in output:
                        calls.append((tool, state["status"]))
                    if tool == "norms_read" and marker in output:
                        calls.append((tool, state["status"]))
        task_view = json.loads(result.stdout) if result.stdout else {}
        evidence = dict(
            status=task_view.get("status"),
            calls=calls,
            receipt_matches=marker in json.dumps(task_view.get("report")),
            exit_code=result.returncode,
        )
        (out / "result.json").write_text(json.dumps(evidence, indent=2))
        print(json.dumps(evidence), flush=True)
        return (
            0
            if evidence["receipt_matches"]
            and all((name, "completed") in calls for name in ("norms_search", "norms_read"))
            else 1
        )


if __name__ == "__main__":
    raise SystemExit(main())
