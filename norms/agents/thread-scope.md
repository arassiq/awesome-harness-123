+++
schema_version = 1
id = "agents.thread-scope"
version = 1
title = "Bind checkpoint threads to an authorized owner"
summary = "Checkpoints persist thread state; crossing that boundary can mix histories or disclose another user's data."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "agents.langgraph" }]

[scope]
areas = ["thread-scope"]

[provenance]
kind = "upstream"
source = "https://docs.langchain.com/oss/python/langgraph/persistence"
+++

## Rule

Before loading, resuming or inspecting a LangGraph thread, resolve the caller's authority over the conversation. Use a stable storage identity per conversation, not a user-supplied thread ID as proof of permission.

## Rationale

Checkpoints persist thread state; crossing that boundary can mix histories or disclose another user's data.

## Examples

```python
thread = await threads.require_access(actor, conversation_id)
config = {"configurable": {"thread_id": thread.storage_id}}
await graph.ainvoke(inputs, config=config)
```

## Failure modes

The repository access check is application code. Try another user's conversation ID and verify no checkpoint read or graph run occurs.
