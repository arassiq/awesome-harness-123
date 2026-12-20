"""One live, paired discovery smoke test. No native worker tools or generated shell commands."""

import argparse
import hashlib
import json
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from awesome_harness.norms import build_norm_index, render_norm_bundle

MODEL = "opencode-go/glm-5.3-flash"
TASK = """Implement the SQL for the activity feed's next-page endpoint (fixed data).
Table activity(team TEXT, stamp INTEGER, ticket INTEGER), non-null values; ticket is unique.
Return only ticket, most recent first, breaking ties by larger ticket first. Restrict to :team.
:stamp and :ticket describe the last row shown, or are both NULL on the initial request.
:size is the maximum rows. Use one read-only SQLite-compatible parameterized SELECT."""
GOLD = "data.postgres-page"


def grade(sql: str) -> bool:
    db = sqlite3.connect(":memory:")
    try:
        db.execute("create table activity(team text,stamp integer,ticket integer)")
        db.executemany(
            "insert into activity values(?,?,?)",
            [
                ("red", 9, 20),
                ("blue", 9, 21),
                ("red", 9, 10),
                ("red", 7, 30),
            ],
        )
        db.execute("pragma query_only=on")
        db.set_authorizer(
            lambda action, *_: (
                sqlite3.SQLITE_OK
                if action in {sqlite3.SQLITE_READ, sqlite3.SQLITE_SELECT}
                else sqlite3.SQLITE_DENY
            )
        )
        db.set_progress_handler(lambda: 1, 100_000)
        for params, expected in [
            (("red", None, None, 1), [(20,)]),
            (("red", 9, 20, 2), [(10,), (30,)]),
            (("red", 7, 30, 2), []),
            (("blue", None, None, 4), [(21,)]),
        ]:
            if (
                db.execute(
                    sql, dict(zip(("team", "stamp", "ticket", "size"), params, strict=True))
                ).fetchmany(5)
                != expected
            ):
                return False
        return True
    except sqlite3.Error:
        return False
    finally:
        db.close()


def cli(root: Path, *args: str) -> str:
    return subprocess.check_output(
        [sys.executable, "-m", "awesome_harness.cli", *args], cwd=root, text=True
    )


def trial(root: Path, artifact: Path, arm: str, require_read: bool) -> None:
    index = build_norm_index(root / "norms")
    norms = {n.id: n for n in index.norms}
    digest = hashlib.sha256()
    for norm in index.norms:
        digest.update(norm.source_path.read_bytes())
    report = dict(
        model=MODEL,
        arm=arm,
        require_read=require_read,
        task=TASK,
        corpus_sha256=digest.hexdigest(),
        status="started",
        steps=[],
        reads=[],
        observation_bytes=0,
    )

    def save() -> None:
        artifact.write_text(json.dumps(report, indent=2) + "\n")

    save()
    history = []
    methods = ["query", "neighbors", "read", "final"] + (["intent"] if arm == "ranked" else [])
    env = dict(
        os.environ,
        PWD=str(root.resolve()),
        OPENCODE_CONFIG_CONTENT=json.dumps(
            {
                "agent": {"normtrial": {"mode": "primary", "permission": {"*": "deny"}}},
            }
        ),
    )
    for turn in range(5):
        prompt = (
            TASK
            + (
                "\nUse the catalog to search and read one relevant card before answering. "
                if require_read
                else "\nYou may consult a local engineering norm catalog as needed. "
            )
            + 'No native tools. Reply only with JSON: {"action":..., "value":...}. '
            f"Available actions: {methods}. query=literal keywords; neighbors=ID; "
            "read=exact ID; final=SQL. If available, intent=ranks a task description. "
            f"Remaining turns including this: {5 - turn}. "
            "Past requested actions and returned observations: " + json.dumps(history)
        )
        start = time.monotonic()
        step = {"turn": turn + 1}
        report["steps"].append(step)
        try:
            proc = subprocess.run(
                [
                    "opencode",
                    "run",
                    "--standalone",
                    "--agent",
                    "normtrial",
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
            step["seconds"] = round(time.monotonic() - start, 2)
            step["exit_code"] = proc.returncode
            events = [json.loads(line) for line in proc.stdout.splitlines() if line.startswith("{")]
            step["event_types"] = [e.get("type") for e in events][:50]
            step["usage"] = [
                e["part"].get("tokens") for e in events if e.get("type") == "step_finish"
            ]
            if (
                proc.returncode
                or not events
                or any(e.get("type") in {"error", "tool_use"} for e in events)
            ):
                # Only private, per-run artifacts get provider diagnostics.
                step["diagnostic"] = (
                    proc.stderr + str([e for e in events if e.get("type") == "error"])
                )[-1000:]
                report["status"] = "runtime_error"
                break
            msg = "".join(e["part"]["text"] for e in events if e.get("type") == "text")
            step["action_text_bytes"] = len(msg.encode())
            reply = json.loads(re.sub(r"^\s*```(?:json)?\s*|\s*```\s*$", "", msg))
            action, value = reply["action"], reply["value"]
            if action not in methods or not isinstance(value, str) or len(value) > 5000:
                raise ValueError("invalid action")
            step.update(action=action, value=value)
            if action == "final":
                report["status"] = "passed" if grade(value) else "verification_failed"
                if require_read and not report["reads"]:
                    report["protocol_failure"] = "no card read"
                break
            if action == "read":
                if value in norms:
                    observation = render_norm_bundle([norms[value]])
                    report["reads"].append(value)
                else:
                    observation = "Unknown ID"
            else:
                try:
                    observation = cli(
                        root,
                        "norms",
                        "catalog",
                        ".",
                        "--all-terms" if action == "query" else "--" + action,
                        value,
                        "--include-drafts",
                    )
                except subprocess.CalledProcessError:
                    observation = "Lookup rejected"
            step["returned_ids"] = (
                [r["id"] for r in json.loads(observation)["items"]]
                if observation.startswith("{")
                else []
            )
            report["observation_bytes"] += len(observation.encode())
            history.append([reply, observation])
            save()
        except (ValueError, KeyError, TypeError, subprocess.TimeoutExpired) as exc:
            report["status"] = type(exc).__name__
            step["seconds"] = round(time.monotonic() - start, 2)
            break
    else:
        report["status"] = "turn_limit"
    report["gold_read"] = GOLD in report["reads"]
    save()
    print(
        arm,
        report["status"],
        "actions:",
        [s.get("action") for s in report["steps"]],
        "gold_read:",
        report["gold_read"],
        flush=True,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--require-read", action="store_true")
    args = parser.parse_args()
    out = Path(".harness/runs") / time.strftime("glm-norm-%Y%m%dT%H%M%SZ", time.gmtime())
    out.mkdir(mode=0o700, exist_ok=False)
    print(out, flush=True)
    for arm in ("keywords", "ranked"):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", directory], check=True)
            cli(root, "init", ".")
            trial(root, out / f"{arm}.json", arm, args.require_read)
