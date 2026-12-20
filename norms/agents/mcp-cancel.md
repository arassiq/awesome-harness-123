+++
schema_version = 1
id = "agents.mcp-cancel"
version = 1
title = "Distinguish cancellation from rollback in MCP"
summary = "Cancellation can race completion. A disconnected client does not establish what happened to the operation."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "agents.mcp-tool" }]

[scope]
areas = ["mcp-cancel"]

[provenance]
kind = "upstream"
source = "https://modelcontextprotocol.io/specification/2025-11-25/basic/utilities/cancellation"
+++

## Rule

Tie a cancellation notification to the original in-flight request. Stop cancellable work when possible and never represent a previously committed side effect as undone.

## Rationale

Cancellation can race completion. A disconnected client does not establish what happened to the operation.

## Examples

```text
request 17 starts → cancel 17 → release pending read resources
write already committed → retain durable receipt; reconcile by operation ID
```

## Failure modes

Cancel one of two concurrent calls and verify only the targeted operation is interrupted. Test cancellation after commit independently.
