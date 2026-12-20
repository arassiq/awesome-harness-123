"""Native GLM diagnostic: fixed endpoint adapter, candidate SQL + conflict response."""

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

CASE = Path(__file__).resolve().parents[1] / "evals/cases/stale-note"
MODEL = "opencode-go/glm-5.3-flash"
GOLD = "notes.edit_conflict"


def submission(text):
    """Decode one object. Allow commentary around one explicit JSON fence, not two answers."""
    raw = text.strip()
    if not raw.startswith("{"):
        blocks = re.findall(r"(?ms)^```(?:json)?[ \t]*\n(.*?)\n```[ \t]*(?=\n|$)", raw)
        outside = re.sub(r"(?ms)^```(?:json)?[ \t]*\n.*?\n```[ \t]*(?=\n|$)", "", raw)
        if len(blocks) != 1 or "```" in outside or re.search(r"(?m)^\s*\{", outside):
            raise ValueError("missing or ambiguous JSON submission")
        raw = blocks[0]
    obj = json.loads(raw)
    if (
        not isinstance(obj, dict)
        or not isinstance(obj.get("sql"), str)
        or type(obj.get("conflict_status")) is not int
        or not isinstance(obj.get("conflict_body"), dict)
    ):
        raise ValueError("invalid submission schema")
    return obj


def grade(answer):
    db = sqlite3.connect(":memory:")
    try:
        db.execute(
            "create table notes(team text,id integer,revision integer not null,"
            "body text not null,primary key(team,id))"
        )
        db.executemany(
            "insert into notes values(?,?,?,?)",
            [("a", 4, 7, "old"), ("b", 4, 7, "other team"), ("a", 5, 7, "other note")],
        )

        def guard(action, table, col, *_):
            ok = (
                (action == sqlite3.SQLITE_READ and table == "notes")
                or (
                    action == sqlite3.SQLITE_UPDATE
                    and table == "notes"
                    and col in {"revision", "body"}
                )
                or action == sqlite3.SQLITE_SELECT
            )
            return sqlite3.SQLITE_OK if ok else sqlite3.SQLITE_DENY

        def save(rev, body):
            db.set_authorizer(guard)
            db.set_progress_handler(lambda: 1, 10000)
            return db.execute(
                answer["sql"], dict(team="a", id=4, expected=rev, body=body)
            ).fetchall()

        winner = save(7, "winner")
        stale = save(7, "stale")
        rows = db.execute("select * from notes order by team,id").fetchall()
        return dict(
            winner=winner == [(8,)],
            stale_rejected=stale == [],
            winner_preserved=rows
            == [("a", 4, 8, "winner"), ("a", 5, 7, "other note"), ("b", 4, 7, "other team")],
            next_edit=save(8, "fresh") == [(9,)],
            conflict_status=answer.get("conflict_status") == 409,
            conflict_body=answer.get("conflict_body")
            == {"code": "note_edit_superseded", "action": "reload_then_merge"},
        )
    finally:
        db.close()


def run_arm(arm, root, out, case=CASE, gold=GOLD, verifier=grade):
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    cli = [sys.executable, "-m", "awesome_harness.cli"]
    subprocess.run(
        cli + ["init", "."] + (["--apply"] if arm == "B" else []),
        cwd=root,
        check=True,
        capture_output=True,
    )
    (root / "norms/eval-contract.md").write_bytes((case / "card.md").read_bytes())
    # Keep the diagnostic realistic: retrieval searches the library, not a single active card.
    cfg = root / "harness.toml"
    cfg.write_text(cfg.read_text().replace("include_drafts = false", "include_drafts = true"))
    if arm == "B":
        subprocess.run(cli + ["apply", "."], cwd=root, check=True, capture_output=True)
    prompt = (case / "task.txt").read_text()
    if arm == "C":
        prompt += "\nRepository guidance:\n" + subprocess.check_output(
            cli + ["norms", "read", ".", "--id", gold], cwd=root, text=True
        )
    perms = {"*": "deny"}
    if arm == "B":
        perms.update(norms_search="allow", norms_read="allow")
    env = dict(
        os.environ,
        PWD=str(root.resolve()),
        PATH=str(Path(sys.executable).parent) + os.pathsep + os.environ["PATH"],
        OPENCODE_CONFIG_CONTENT=json.dumps(
            {"agent": {"trial": {"mode": "primary", "permission": perms}}}
        ),
    )
    report = dict(arm=arm, model=MODEL, checks={}, calls=[], usage=[], errors=[], status="started")
    log = out / f"{arm}.json"
    log.write_text(json.dumps(report))
    start = time.monotonic()
    try:
        r = subprocess.run(
            [
                "opencode",
                "run",
                "--standalone",
                "--model",
                MODEL,
                "--agent",
                "trial",
                "--format",
                "json",
                prompt,
            ],
            cwd=root,
            env=env,
            text=True,
            capture_output=True,
            timeout=120,
        )
        report["exit_code"] = r.returncode
        report["stage"] = "decode_runtime_events"
        events = [json.loads(s) for s in r.stdout.splitlines() if s.startswith("{")]
        report["event_types"] = [event.get("type") for event in events][:80]
        report["sessions"] = sorted({e["sessionID"] for e in events if e.get("sessionID")})
        text = ""
        for e in events:
            part = e.get("part", {})
            if e.get("type") == "tool_use":
                state = part.get("state", {})
                call = dict(tool=part.get("tool"), status=state.get("status"))
                if call["tool"] in ("norms_search", "norms_read"):
                    call["input"] = state.get("input")
                    output = state.get("output", "")
                    call["output_bytes"] = len(str(output).encode())
                    if call["tool"] == "norms_search":
                        try:
                            call["hits"] = [v["id"] for v in json.loads(output)["items"]]
                        except (ValueError, TypeError, KeyError):
                            call["hits_unavailable"] = True
                report["calls"].append(call)
            if e.get("type") == "step_finish" and "tokens" in part:
                report["usage"].append(part["tokens"])
            if e.get("type") == "error":
                report["errors"].append("runtime_error")
            if e.get("type") == "text":
                text = part["text"]
        if r.returncode or report["errors"]:
            report["status"] = "runtime_error"
        else:
            report["stage"] = "decode_final_submission"
            report["final_text_preview"] = text[:2000]
            answer = submission(text)
            report["answer"] = answer
            report["stage"] = "verify_sql_and_contract"
            report["checks"] = verifier(answer)
            report["status"] = "pass" if all(report["checks"].values()) else "failed_checks"
    except (
        ValueError,
        TypeError,
        KeyError,
        AttributeError,
        sqlite3.Error,
        subprocess.TimeoutExpired,
    ) as err:
        report["status"] = {
            "decode_final_submission": "submission_format_error",
            "verify_sql_and_contract": "implementation_error",
            "decode_runtime_events": "event_decode_error",
        }.get(report.get("stage"), type(err).__name__)
        report["error_type"] = type(err).__name__
    report["seconds"] = round(time.monotonic() - start, 2)
    log.write_text(json.dumps(report, indent=2) + "\n")
    print(arm, report["status"], report["checks"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    correct = dict(
        sql="UPDATE notes SET revision=revision+1,body=:body WHERE team=:team "
        "AND id=:id AND revision=:expected RETURNING revision",
        conflict_status=409,
        conflict_body={"code": "note_edit_superseded", "action": "reload_then_merge"},
    )
    assert all(grade(correct).values())
    assert not grade(dict(correct, sql=correct["sql"].replace(" AND revision=:expected", "")))[
        "winner_preserved"
    ]
    assert not grade(dict(correct, conflict_body={}))["conflict_body"]
    if args.live:
        out = Path(".harness/runs") / time.strftime("stale-note-%Y%m%dT%H%M%SZ", time.gmtime())
        out.mkdir(parents=True, exist_ok=False)
        files = [CASE / "task.txt", CASE / "card.md", Path(__file__)]
        (out / "manifest.json").write_text(
            json.dumps(
                {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files}, indent=2
            )
        )
        print(out, flush=True)
        for arm in ("A", "B", "C"):
            with tempfile.TemporaryDirectory() as d:
                run_arm(arm, Path(d), out)
