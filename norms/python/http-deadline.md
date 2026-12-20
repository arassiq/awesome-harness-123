+++
schema_version = 1
id = "python.http-deadline"
version = 1
title = "Distinguish HTTP phase timeouts from a request deadline"
summary = "A read timeout measures inactivity between chunks. A server sending slow regular chunks can exceed the total request budget."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "python.http-client" }]

[scope]
areas = ["http-deadline"]

[provenance]
kind = "upstream"
source = "https://www.python-httpx.org/advanced/timeouts/"
+++

## Rule

Configure connect, pool, read and write timeouts from the upstream contract. If the whole operation has a deadline, enforce it around the complete request including retries and body consumption.

## Rationale

A read timeout measures inactivity between chunks. A server sending slow regular chunks can exceed the total request budget.

## Examples

```python
# Python 3.11+, client is an AsyncClient. Budgets come from the caller.
async with asyncio.timeout(total_budget):
    response = await client.get(url, timeout=phase_timeouts)
    response.raise_for_status()
```

## Failure modes

Use a mock stream that continually produces small chunks; verify the overall deadline still fires and the client is reusable afterward.
