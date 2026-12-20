+++
schema_version = 1
id = "python.async-io"
version = 1
title = "Keep blocking I/O off the event loop"
summary = "Under concurrency one blocking call can stall unrelated requests while CPU appears idle."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = []

[scope]
areas = ["async-io"]

[provenance]
kind = "upstream"
source = "https://fastapi.tiangolo.com/async/"
+++

## Rule

Use an awaitable client in async request code or deliberately isolate blocking calls in a suitable worker. A synchronous helper called directly from async code is not automatically moved to a thread. Preserve cancellation and close client resources.

## Rationale

Under concurrency one blocking call can stall unrelated requests while CPU appears idle.

## Failure modes

Overlap a slow I/O fixture and a cheap request; verify the latter can finish while the former is pending.
