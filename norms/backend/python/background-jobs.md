+++
schema_version = 1
id = "backend.python.background_jobs"
version = 2
title = "Own async task lifetimes"
summary = "A request can finish while orphan work continues; suppressing cancellation can prevent coordinated cleanup."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = []

[scope]
areas = ["async-tasks"]

[provenance]
kind = "upstream"
source = "https://docs.python.org/3/library/asyncio-task.html"
+++

## Rule

Keep concurrent work tied to an owner that awaits completion and handles failure. Use structured concurrency when the target version and sibling-failure semantics fit. Release resources in finally; normally propagate cancellation.

## Rationale

A request can finish while orphan work continues; suppressing cancellation can prevent coordinated cleanup.

## Failure modes

Cancel a parent mid-operation and verify children terminate and the resource is released.
