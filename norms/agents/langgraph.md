+++
schema_version = 1
id = "agents.langgraph"
version = 1
title = "Make resumed graph effects replay-safe"
summary = "After a crash the effect may already have happened even if its result was not checkpointed."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "patterns.retry" }]

[scope]
areas = ["langgraph"]

[provenance]
kind = "upstream"
source = "https://docs.langchain.com/oss/python/langgraph/durable-execution"
+++

## Rule

Use a stable thread identity and the intended checkpointer for resumable work. Isolate side effects at replay boundaries and make writes idempotent against a durable operation identity.

## Rationale

After a crash the effect may already have happened even if its result was not checkpointed.

## Failure modes

Interrupt after a fake sink accepts a write and before the next checkpoint. Resume the same thread and verify a single externally visible effect.
