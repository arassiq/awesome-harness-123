+++
schema_version = 1
id = "agents.langchain.call-limit"
version = 1
title = "Bound model calls without treating exhaustion as success"
summary = "Capping one invocation bounds a retry loop; it does not bound every tool's cost, or establish that the work finished."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "agents.harness" }]

[scope]
areas = ["langchain-call-limit"]

[provenance]
kind = "upstream"
source = "https://docs.langchain.com/oss/python/langchain/middleware/built-in"
+++

## Rule

Use an explicit run-level model-call limit when the task contract requires one. Choose the limit from measured tasks and distinguish exhaustion from an accepted result.

## Rationale

Capping one invocation bounds a retry loop; it does not bound every tool's cost, or establish that the work finished.

## Examples

```python
from langchain.agents.middleware import ModelCallLimitMiddleware
guard = ModelCallLimitMiddleware(run_limit=approved_limit, exit_behavior="error")
agent = create_agent(model=model, tools=tools, middleware=[guard])
```

## Failure modes

Use a looping fixture and verify exhaustion is observable, no extra model call is made, and a known-good short task still completes.
