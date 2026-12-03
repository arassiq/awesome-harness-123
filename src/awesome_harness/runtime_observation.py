"""Conservative observations of runtime JSONL, never inference from worker prose."""

from __future__ import annotations

import json
from collections.abc import Iterator
from pathlib import Path
from typing import Any

# Provisional parser input bound, not a worker execution/retry budget.
MAX_RECORD_BYTES = 1024 * 1024


def runtime_records(path: Path, issues: dict[str, int]) -> Iterator[tuple[int, dict[str, Any]]]:
    """Read bounded JSON records; skip malformed/oversized records with visible counts."""
    with path.open("rb") as stream:
        line_number = 0
        while chunk := stream.readline(MAX_RECORD_BYTES + 1):
            line_number += 1
            if len(chunk) > MAX_RECORD_BYTES:
                while not chunk.endswith(b"\n"):
                    chunk = stream.readline(MAX_RECORD_BYTES + 1)
                    if not chunk:
                        break
                issues["oversized_records"] += 1
                continue
            try:
                record = json.loads(chunk.decode("utf-8"))
            except (ValueError, RecursionError):
                issues["invalid_records"] += 1
                continue
            if not isinstance(record, dict):
                issues["invalid_records"] += 1
                continue
            yield line_number, record


def permission_observation(path: Path, artifact_ref: str) -> dict[str, Any]:
    """Recognize the exact OpenCode v2.2.1 tool-error shape observed in the live probe.

    This is captured runtime output, not an authenticated policy-decision stream.
    It neither identifies the matching rule nor proves a denial was task-critical.
    """
    issues = {"invalid_records": 0, "oversized_records": 0}
    entries: list[dict[str, Any]] = []
    count = 0
    available = True
    try:
        for line, record in runtime_records(path, issues):
            if record.get("type") != "tool_use":
                continue
            part = record.get("part")
            if not isinstance(part, dict):
                continue
            state = part.get("state")
            tool = part.get("tool")
            if not isinstance(state, dict) or not isinstance(tool, str) or not tool:
                continue
            if state.get("status") != "error" or state.get("error") != f"Permission denied: {tool}":
                continue
            count += 1
            if len(entries) < 10:
                entries.append(
                    {
                        "tool": tool[:240],
                        "session_id": _identifier(record.get("sessionID")),
                        "message_id": _identifier(part.get("messageID")),
                        "call_id": _identifier(part.get("id")),
                        "artifact_ref": artifact_ref,
                        "line": line,
                        "source": "opencode_tool_error",
                    }
                )
    except OSError:
        available = False
    return {
        "available": available,
        "denied_record_count": count,
        "denials": entries,
        "truncated": count > len(entries),
        "stream_issues": issues,
        "coverage": "Exact supported runtime tool errors only; absence is not proof of no denial.",
    }


def _identifier(value: object) -> str | None:
    return value[:240] if isinstance(value, str) else None
