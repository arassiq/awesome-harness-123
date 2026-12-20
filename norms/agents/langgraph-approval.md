+++
schema_version = 1
id = "agents.langgraph-approval"
version = 1
title = "Pause a graph for approval without repeating effects"
summary = "Resuming an interrupt re-executes the node from its start. A write above interrupt could run twice. A resume payload by itself is not an identity or permission check."
status = "draft"
priority = "advisory"
delivery = "on_demand"
relations = [{ type = "example_of", target = "agents.langgraph" }]

[scope]
areas = ["langgraph-approval"]

[provenance]
kind = "upstream"
source = "https://docs.langchain.com/oss/python/langgraph/interrupts"
+++

## Rule

In a graph compiled with a checkpointer, use interrupt before a consequential action. Resume with the same thread ID and a trusted authorization decision. This node records the decision; a separate authorized idempotent operation performs any write.

## Rationale

Resuming an interrupt re-executes the node from its start. A write above interrupt could run twice. A resume payload by itself is not an identity or permission check.

## Examples

```python
from langgraph.types import interrupt

def approval_node(state):
    decision = interrupt({"operation_id": state["operation_id"]})
    return {"approved": decision is True}
```

## Failure modes

Interrupt, deny and resume: verify zero writes. Separately resume an approved attempt after interruption and assert at most one effect.
