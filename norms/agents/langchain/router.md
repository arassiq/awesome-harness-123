+++
schema_version = 1
id = "agents.langchain.router"
version = 1
title = "Route independent specialist work without broadcasting history"
summary = "A multi-agent architecture can multiply context and cost even when the user needs a single specialist."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "agents.agent-tools" }]

[scope]
areas = ["langchain-router"]

[provenance]
kind = "upstream"
source = "https://docs.langchain.com/oss/python/langchain/multi-agent/router"
+++

## Rule

Use a router only if the request can be classified into distinct specialist tasks. Pass the selected specialist a scoped request and necessary facts; route ambiguous requests deliberately rather than invoking all specialists.

## Rationale

A multi-agent architecture can multiply context and cost even when the user needs a single specialist.

## Examples

```text
Question: “why is this migration dropping my column?”
Route: migration review → give dialect, revision diff and preservation requirement
Omit: unrelated frontend transcript and other specialists
```

## Failure modes

Compare against a single-agent baseline on ambiguous and cross-domain cases. Count missed specialties and total cost including synthesis; don't infer savings from fewer manager tokens.
