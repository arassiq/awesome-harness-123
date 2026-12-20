import json
import runpy
from pathlib import Path

import pytest

parse = runpy.run_path(str(Path(__file__).resolve().parents[1] / "scripts/stale_note_eval.py"))[
    "submission"
]
ANSWER = {"sql": "SELECT 1", "conflict_status": 409, "conflict_body": {}}
RAW = json.dumps(ANSWER)
FENCE = "```json\n" + RAW + "\n```"


@pytest.mark.parametrize(
    "text", [RAW, FENCE, FENCE + "\n\nHow this satisfies the requirements:\n- Explain."]
)
def test_single_unambiguous_payload(text):
    assert parse(text) == ANSWER


@pytest.mark.parametrize(
    "text",
    [
        "",
        FENCE + "\n" + FENCE,
        "not an answer",
        "null",
        '{"sql": "select 1"}',
        RAW + "\n" + RAW,
        "```json\n{}",
    ],
)
def test_no_guessing_or_repair(text):
    with pytest.raises(ValueError):
        parse(text)
