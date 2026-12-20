+++
schema_version = 1
id = "python.api-fanout"
version = 1
title = "Overlap two independent API reads"
summary = "Independent waits may overlap. This does not parallelize CPU work or make a shared SQLAlchemy session safe."
status = "draft"
priority = "advisory"
delivery = "on_demand"
relations = [{ type = "related_to", target = "backend.python.api_design" }, { type = "related_to", target = "python.orm-session" }, { type = "related_to", target = "backend.python.background_jobs" }]

[scope]
areas = ["api-fanout"]

[provenance]
kind = "upstream"
source = "https://docs.python.org/3.13/library/asyncio-task.html"
+++

## Rule

For two independent async reads needed in one response, give them a shared lifetime. This Python 3.11+ example assumes both methods are awaitable and sibling cancellation on failure is desired.

## Rationale

Independent waits may overlap. This does not parallelize CPU work or make a shared SQLAlchemy session safe.

## Examples

```python
import asyncio

async def dashboard(client, user_id):
    async with asyncio.TaskGroup() as group:
        profile = group.create_task(client.profile(user_id))
        alerts = group.create_task(client.alerts(user_id))
    return {"profile": profile.result(), "alerts": alerts.result()}
```

## Failure modes

Use a barrier in two fake reads to prove both started; make one raise and assert the other releases its resources.
