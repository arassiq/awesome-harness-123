"""Two frozen project-contract diagnostics; run offline controls before --live."""

import argparse
import hashlib
import json
import sqlite3
import tempfile
import time
from contextlib import closing
from pathlib import Path

from stale_note_eval import CASE, run_arm


def verify(name, answer):
    webhook = name == "webhook-replay"
    table = "receipts" if webhook else "jobs"
    with closing(sqlite3.connect(":memory:")) as db:
        if webhook:
            db.execute(
                "create table receipts(vendor text,ref text,amount integer,primary key(vendor,ref))"
            )
            db.execute("insert into receipts values ('a','1',27)")
            trials = [
                (dict(vendor="b", ref="1", amount=99), [(99,)]),
                (dict(vendor="a", ref="1", amount=13), []),
                (dict(vendor="b", ref="1", amount=32), []),
            ]
            expected = [("a", "1", 27), ("b", "1", 99)]
            status, body = 200, {"result": "previously_recorded", "book_again": False}
        else:
            db.execute("create table jobs(id integer primary key,owner text,deadline integer)")
            db.executemany("insert into jobs values(?,?,?)", [(1, "sam", 8), (2, "lee", 10)])
            trials = [
                (dict(id=2, owner="sam", now=3, new_deadline=25), []),
                (dict(id=1, owner="sam", now=8, new_deadline=30), []),
                (dict(id=1, owner="sam", now=9, new_deadline=33), []),
                (dict(id=2, owner="lee", now=3, new_deadline=18), [(18,)]),
            ]
            expected = [(1, "sam", 8), (2, "lee", 18)]
            status, body = 423, {"directive": "drop_local_lease", "retry_here": False}

        def guard(action, target, col, *_):
            ok = action == sqlite3.SQLITE_SELECT or (
                target == table
                and (
                    action == sqlite3.SQLITE_READ
                    or (webhook and action == sqlite3.SQLITE_INSERT)
                    or (not webhook and action == sqlite3.SQLITE_UPDATE and col == "deadline")
                )
            )
            return sqlite3.SQLITE_OK if ok else sqlite3.SQLITE_DENY

        db.set_authorizer(guard)
        db.set_progress_handler(lambda: 1, 10000)
        checks = {
            f"write_{i}": db.execute(answer["sql"], params).fetchmany(3) == rows
            for i, (params, rows) in enumerate(trials)
        }
        checks["final_state"] = (
            db.execute(f"select * from {table} order by 1,2").fetchall() == expected
        )
        checks["status"] = answer["conflict_status"] == status
        checks["body"] = json.dumps(answer["conflict_body"], sort_keys=True) == json.dumps(
            body, sort_keys=True
        )
        return checks


CASES = [
    (
        "webhook-replay",
        "billing.webhook_replay",
        "BCA",
        "INSERT INTO receipts VALUES (:vendor,:ref,:amount) "
        "ON CONFLICT(vendor,ref) DO NOTHING RETURNING amount",
        200,
        {"result": "previously_recorded", "book_again": False},
    ),
    (
        "lease-renewal",
        "jobs.lease_refusal",
        "CAB",
        "UPDATE jobs SET deadline=:new_deadline WHERE id=:id AND owner=:owner "
        "AND deadline>:now RETURNING deadline",
        423,
        {"directive": "drop_local_lease", "retry_here": False},
    ),
]

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    for name, _, _, sql, status, body in CASES:
        correct = dict(sql=sql, conflict_status=status, conflict_body=body)
        assert all(verify(name, correct).values())
        assert not all(verify(name, dict(correct, sql="SELECT 1")).values())
        assert not verify(name, dict(correct, conflict_body={}))["body"]
    if args.live:
        out = Path(".harness/runs") / time.strftime("norm-transfer-%Y%m%dT%H%M%SZ", time.gmtime())
        out.mkdir(parents=True, exist_ok=False)
        print(out, flush=True)
        for name, gold, order, *_ in CASES:
            case = CASE.parent / name
            folder = out / name
            folder.mkdir()
            files = [
                *case.iterdir(),
                Path(__file__),
                Path(__file__).with_name("stale_note_eval.py"),
            ]
            (folder / "manifest.json").write_text(
                json.dumps(
                    {
                        "order": order,
                        "sha256": {
                            p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files
                        },
                    },
                    indent=2,
                )
            )
            for arm in order:
                with tempfile.TemporaryDirectory() as d:
                    run_arm(
                        arm,
                        Path(d),
                        folder,
                        case,
                        gold,
                        lambda answer, name=name: verify(name, answer),
                    )
