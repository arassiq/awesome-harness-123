+++
schema_version = 1
id = "agents.mcp-tool"
version = 1
title = "Define a bounded MCP tool result"
summary = "Discovery pagination on tools/list does not automatically paginate results of tools/call."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "agents.mcp-pagination" }, { type = "related_to", target = "patterns.api-page" }]

[scope]
areas = ["mcp-tool"]

[provenance]
kind = "upstream"
source = "https://modelcontextprotocol.io/specification/2025-11-25/server/tools"
+++

## Rule

Describe the purpose and input schema; validate calls and authorize effects server-side. Return a bounded result and actionable errors. For a search tool expose continuation explicitly in its own result contract.

## Rationale

Discovery pagination on tools/list does not automatically paginate results of tools/call.

## Failure modes

Discover and invoke through a client; test malformed input and a multi-page search without inserting all pages into model context.
