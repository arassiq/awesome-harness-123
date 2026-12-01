"""Extract observable usage without treating subscription cost fields as billed dollars."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def opencode_usage(path: Path) -> dict[str, Any]:
    totals = dict(input=0, output=0, reasoning=0, cached_input=0, cache_write=0)
    sessions: set[str] = set()
    costs: list[float] = []
    steps = 0
    for line in path.open(encoding="utf-8", errors="replace"):
        try:
            record = json.loads(line)
        except ValueError:
            continue
        if record.get("sessionID"):
            sessions.add(record["sessionID"])
        if record.get("type") != "step_finish":
            continue
        part = record.get("part", {})
        tokens = part.get("tokens", {})
        if not tokens:
            continue
        steps += 1
        for key in ("input", "output", "reasoning"):
            totals[key] += tokens.get(key, 0)
        totals["cached_input"] += tokens.get("cache", {}).get("read", 0)
        totals["cache_write"] += tokens.get("cache", {}).get("write", 0)
        if isinstance(part.get("cost"), (int, float)):
            costs.append(part["cost"])
    return {
        "session_ids": sorted(sessions),
        "steps": steps,
        "reported_tokens": totals if steps else None,
        "provider_reported_cost": sum(costs) if costs else None,
        "billed_dollars": None,
        "note": "Provider-reported fields; zero on a subscription is not zero compute/billed cost.",
    }
