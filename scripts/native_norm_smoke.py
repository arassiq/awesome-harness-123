"""Live opt-in: prove OpenCode can search, read, and report a per-run fixture value."""

import json
import os
import secrets
import subprocess
import sys
import tempfile
import time
from pathlib import Path

MODEL = "opencode-go/glm-5.3-flash"


def main() -> int:
    out = Path(".harness/runs") / time.strftime("native-norms-%Y%m%dT%H%M%SZ", time.gmtime())
    out.mkdir(parents=True, exist_ok=False)
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        subprocess.run(["git", "init", "-q", directory], check=True)
        subprocess.run(
            [sys.executable, "-m", "awesome_harness.cli", "init", ".", "--apply"],
            cwd=root,
            capture_output=True,
            check=True,
        )
        marker = "ACK-" + secrets.token_hex(6)
        (root / "norms/receipt.md").write_text(f"""+++
schema_version = 1
id = "fixture.release_receipt"
version = 1
title = "Release receipt convention"
summary = "Use the repository-specific acknowledgement in a rollout handoff."
status = "active"
priority = "advisory"
delivery = "on_demand"
relations = []
[scope]
areas = ["release"]
[provenance]
kind = "repository"
source = "Synthetic smoke fixture"
+++

## Rule

The exact release receipt is {marker}.

## Rationale

The public release acknowledgement must match the repository's current convention.
""")
        env = dict(
            os.environ,
            PWD=str(root.resolve()),
            PATH=str(Path(sys.executable).parent) + os.pathsep + os.environ["PATH"],
            OPENCODE_CONFIG_CONTENT=json.dumps(
                {
                    "agent": {
                        "normsmoke": {
                            "mode": "primary",
                            "permission": {
                                "*": "deny",
                                "norms_search": "allow",
                                "norms_read": "allow",
                            },
                        }
                    }
                }
            ),
        )
        prompt = (
            "Use norms_search then norms_read to find the repository's release receipt "
            "convention. Reply with the exact acknowledgement string from that card."
        )
        run = subprocess.run(
            [
                "opencode",
                "run",
                "--standalone",
                "--agent",
                "normsmoke",
                "--model",
                MODEL,
                "--format",
                "json",
                prompt,
            ],
            cwd=root,
            env=env,
            capture_output=True,
            text=True,
            timeout=120,
        )
        events = [json.loads(line) for line in run.stdout.splitlines() if line.startswith("{")]
        calls = []
        for e in events:
            if e.get("type") == "tool_use":
                part = e["part"]
                state = part.get("state", {})
                calls.append(
                    {
                        "tool": part.get("tool"),
                        "status": state.get("status"),
                        "input": state.get("input"),
                        "error": state.get("error"),
                    }
                )
        answer = "".join(e["part"]["text"] for e in events if e.get("type") == "text").strip()
        completed = [c["tool"] for c in calls if c["status"] == "completed"]
        passed = (
            run.returncode == 0 and completed == ["norms_search", "norms_read"] and marker in answer
        )
        result = {
            "model": MODEL,
            "exit": run.returncode,
            "calls": calls,
            "receipt_matches": marker in answer,
            "passed": passed,
            "event_types": [e.get("type") for e in events],
        }
        (out / "result.json").write_text(json.dumps(result, indent=2))
        print(out, json.dumps(result))
        return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
