+++
schema_version = 1
id = "agents.mcp-pagination"
version = 1
title = "Traverse MCP discovery cursors"
summary = "A server chooses page size. Guessing page numbers or parsing a cursor ties discovery to one implementation."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = []

[scope]
areas = ["mcp-pagination"]

[provenance]
kind = "upstream"
source = "https://modelcontextprotocol.io/specification/2025-11-25/server/utilities/pagination"
+++

## Rule

For an exhaustive tools/list or resources/list client, feed each server-supplied nextCursor back unchanged. Stop when absent; do not infer exhaustion from a short page. A model seeking one tool may stop once found.

## Rationale

A server chooses page size. Guessing page numbers or parsing a cursor ties discovery to one implementation.

## Failure modes

Stub uneven pages with opaque cursors and put the desired tool only on the last page; verify no calls after exhaustion.
