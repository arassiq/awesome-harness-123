+++
schema_version = 1
id = "python.cpu-parallelism"
version = 1
title = "Move CPU-bound Python work out of the request loop"
summary = "An async wrapper doesn't make computation parallel. Process pools require picklable inputs and module-level callables; small tasks can cost more to serialize than to compute."
status = "draft"
priority = "advisory"
delivery = "on_demand"
relations = [{ type = "related_to", target = "backend.python.api_design" }]

[scope]
areas = ["cpu-parallelism"]

[provenance]
kind = "upstream"
source = "https://docs.python.org/3.13/library/concurrent.futures.html"
+++

## Rule

For measured CPU-bound pure Python on conventional CPython, consider a process pool or a separate job. Use an application-owned pool; cap submissions, define overload behavior and shut it down at application teardown.

## Rationale

An async wrapper doesn't make computation parallel. Process pools require picklable inputs and module-level callables; small tasks can cost more to serialize than to compute.

## Examples

```python
import asyncio

def score(values):
    return sum(x * x for x in values)

async def score_request(pool, values):
    return await asyncio.get_running_loop().run_in_executor(pool, score, values)
```

## Failure modes

Benchmark representative payloads and loop responsiveness. Cancelling the await does not guarantee an already-running process job stops.
