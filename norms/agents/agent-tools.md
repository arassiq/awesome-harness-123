+++
schema_version = 1
id = "agents.agent-tools"
version = 1
title = "Design tools around worker decisions"
summary = "Overlapping tools and full backend dumps spend context without helping the worker choose."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = []

[scope]
areas = ["agent-tools"]

[provenance]
kind = "external"
source = "https://www.anthropic.com/engineering/writing-tools-for-agents"
+++

## Rule

Give each tool a distinct task, clear inputs and actionable errors. Return the small result needed for the next decision, with stable handles for detail. Separate read and effectful capabilities when their permissions differ.

## Rationale

Overlapping tools and full backend dumps spend context without helping the worker choose.

## Failure modes

Use a real task phrased without tool names; inspect selection, result bytes and whether the worker completed the intended operation.
