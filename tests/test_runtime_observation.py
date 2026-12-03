import json
from pathlib import Path

from awesome_harness.runtime_observation import MAX_RECORD_BYTES, permission_observation
from awesome_harness.usage import opencode_usage


def test_bounded_observation_and_malformed_stream(tmp_path: Path) -> None:
    path = tmp_path / "stdout.log"
    denial = {
        "type": "tool_use",
        "sessionID": "ses_fixture",
        "part": {
            "tool": "read",
            "id": "call",
            "state": {"status": "error", "error": "Permission denied: read"},
        },
    }
    path.write_bytes(
        b"[]\nnot-json\n"
        + b" " * (MAX_RECORD_BYTES + 1)
        + b"\n"
        + b"[" * 1500
        + b"0"
        + b"]" * 1500
        + b"\n"
        + b"\xff\n"
        + b"\n".join(json.dumps(denial).encode() for _ in range(12))
        + b"\n"
    )
    observation = permission_observation(path, "artifacts/attempt/stdout.log")
    assert observation["denied_record_count"] == 12
    assert len(observation["denials"]) == 10
    assert observation["truncated"]
    assert observation["denials"][0]["line"] == 6
    assert observation["stream_issues"] == {"invalid_records": 4, "oversized_records": 1}
    usage = opencode_usage(path)
    assert usage["session_ids"] == ["ses_fixture"]
    assert usage["stream_issues"] == observation["stream_issues"]


def test_generic_tool_failure_is_not_a_permission_decision(tmp_path: Path) -> None:
    path = tmp_path / "stdout.log"
    records = [
        {
            "type": "tool_use",
            "part": {"tool": "read", "state": {"status": "error", "error": "Connection failed"}},
        },
        {
            "type": "tool_use",
            "part": {
                "tool": "read",
                "state": {"status": "completed", "output": "Permission denied: read"},
            },
        },
        {"type": "tool_use", "part": None},
        {"type": "step_finish", "part": None},
        {"type": "step_finish", "part": {"tokens": {"input": "invalid", "cache": None}}},
    ]
    path.write_text("\n".join(json.dumps(record) for record in records))
    assert permission_observation(path, "log")["denied_record_count"] == 0
    assert opencode_usage(path)["reported_tokens"]["input"] == 0


def test_missing_log_is_unavailable_not_confirmed_no_denials(tmp_path: Path) -> None:
    assert permission_observation(tmp_path / "missing", "log")["available"] is False
