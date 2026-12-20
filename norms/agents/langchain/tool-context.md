+++
schema_version = 1
id = "agents.langchain.tool-context"
version = 1
title = "Inject trusted per-run context into LangChain tools"
summary = "The model can choose tool arguments. Runtime-injected identity and user-supplied resource IDs have different trust levels."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "agents.langchain" }]

[scope]
areas = ["langchain-tool-context"]

[provenance]
kind = "upstream"
source = "https://docs.langchain.com/oss/python/langchain/tools"
+++

## Rule

Pass the authenticated identity as runtime context; do not ask the model to supply the identity used for authorization. Enforce resource permissions in the underlying operation.

## Rationale

The model can choose tool arguments. Runtime-injected identity and user-supplied resource IDs have different trust levels.

## Examples

```python
@tool
def read_note(note_id: str, runtime: ToolRuntime[RequestContext]) -> str:
    """Read a note accessible to the current actor."""
    return notes.read_authorized(runtime.context.actor_id, note_id)
```

## Failure modes

RequestContext, notes and its authorization check are application-owned. Verify the model-visible schema omits runtime and that an unauthorized note ID is rejected.
