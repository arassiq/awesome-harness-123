+++
schema_version = 1
id = "agents.langchain.message-history"
version = 1
title = "Preserve tool-call pairs when trimming history"
summary = "Trimming by message count can orphan a tool response or retain a call without its required result."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "agents.langgraph" }]

[scope]
areas = ["langchain-message-history"]

[provenance]
kind = "upstream"
source = "https://docs.langchain.com/oss/python/langchain/short-term-memory"
+++

## Rule

If reducing an agent's short-term message history, keep retained tool calls and their corresponding results as protocol-valid groups. Preserve standing instructions separately and validate the next request against the actual provider.

## Rationale

Trimming by message count can orphan a tool response or retain a call without its required result.

## Examples

```text
Keep:   user → assistant(tool_call id=7) → tool(result for 7)
Avoid:  user → tool(result for 7)
```

## Failure modes

Use a fixture with two tool calls in one assistant message. Inspect the projected provider request and verify all required results are present or the entire completed group is omitted.
