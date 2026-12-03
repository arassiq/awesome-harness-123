"""Extract observable usage without treating subscription cost fields as billed dollars."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from awesome_harness.runtime_observation import runtime_records


def opencode_usage(path: Path) -> dict[str, Any]:
    totals = dict(input=0, output=0, reasoning=0, cached_input=0, cache_write=0)
    sessions: set[str] = set()
    costs: list[float] = []
    steps = 0
    issues = {"invalid_records": 0, "oversized_records": 0}
    for _, record in runtime_records(path, issues):
        if isinstance(record.get("sessionID"), str) and record["sessionID"]:
            sessions.add(record["sessionID"])
        if record.get("type") != "step_finish":
            continue
        part = record.get("part", {})
        if not isinstance(part, dict):
            continue
        tokens = part.get("tokens", {})
        if not isinstance(tokens, dict) or not tokens:
            continue
        steps += 1
        for key in ("input", "output", "reasoning"):
            value = tokens.get(key, 0)
            totals[key] += value if type(value) is int and value >= 0 else 0
        cache = tokens.get("cache", {})
        if isinstance(cache, dict):
            for source, target in (("read", "cached_input"), ("write", "cache_write")):
                value = cache.get(source, 0)
                totals[target] += value if type(value) is int and value >= 0 else 0
        if isinstance(part.get("cost"), (int, float)):
            costs.append(part["cost"])
    return {
        "session_ids": sorted(sessions),
        "steps": steps,
        "reported_tokens": totals if steps else None,
        "provider_reported_cost": sum(costs) if costs else None,
        "billed_dollars": None,
        "stream_issues": issues,
        "note": "Provider-reported fields; zero on a subscription is not zero compute/billed cost.",
    }
