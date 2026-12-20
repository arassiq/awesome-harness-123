"""Run the catalog discovery pilot through the shipped CLI; no provider calls."""

import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

CASES = Path(__file__).resolve().parents[1] / "evals/cases/norm-discovery-pilot.json"


def main() -> None:
    cases = json.loads(CASES.read_text())
    with TemporaryDirectory() as temp:

        def run(*args: str) -> str:
            return subprocess.run(
                [sys.executable, "-m", "awesome_harness.cli", *args],
                cwd=temp,
                capture_output=True,
                text=True,
                check=True,
            ).stdout

        subprocess.run(["git", "init", "-q", temp], check=True)
        run("init", ".", "--apply")
        for mode, flag in (
            ("literal sentence", "--all-terms"),
            ("manual keywords", "--all-terms"),
            ("ranked sentence", "--query"),
        ):
            first = found = rejected = cost = positives = negatives = 0
            misses = []
            for sentence, keywords, gold in cases:
                query = keywords if mode == "manual keywords" else sentence
                raw = run("norms", "catalog", ".", flag, query, "--include-drafts")
                ids = [item["id"] for item in json.loads(raw)["items"]]
                cost += len(raw.encode())
                if gold is None:
                    negatives += 1
                    rejected += not ids
                else:
                    positives += 1
                    first += ids[:1] == [gold]
                    found += gold in ids
                    if gold not in ids:
                        misses.append(gold)
            print(
                json.dumps(
                    dict(
                        mode=mode,
                        positives=positives,
                        top1=first,
                        top5=found,
                        negatives=negatives,
                        empty_on_negative=rejected,
                        mean_response_bytes=round(cost / len(cases)),
                        misses=misses,
                    )
                )
            )


if __name__ == "__main__":
    main()
