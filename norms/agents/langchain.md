+++
schema_version = 1
id = "agents.langchain"
version = 2
title = "Restrict LangChain tools at the call boundary"
summary = "Prompt instructions or a hidden tool name are not an access boundary."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = []

[scope]
areas = ["langchain"]

[provenance]
kind = "upstream"
source = "https://docs.langchain.com/oss/python/langchain/agents"
+++

## Rule

Build the agent with tools appropriate to the current user and task. Filtering visible tools can improve selection; independently enforce authorization in the operation itself. Derive identity from trusted runtime context, not model-supplied arguments.

## Rationale

Prompt instructions or a hidden tool name are not an access boundary.

## Examples

Expose `list_notes` to a reader and `archive_note` only to an authorized editor. Have `archive_note` recheck trusted runtime identity: tool visibility alone must not authorize an archive.

## Failure modes

Use a low-privilege fixture; assert both that the model isn't offered a privileged action and that a direct unauthorized operation is rejected.
