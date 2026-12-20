+++
schema_version = 1
id = "agents.mcp-fixture"
version = 2
title = "Probe a new MCP tool through a client"
summary = "A direct unit call can bypass registration, protocol serialization and error mapping."
status = "draft"
priority = "advisory"
delivery = "on_demand"

[scope]
areas = ["mcp-tool"]

[[relations]]
type = "example_of"
target = "agents.mcp-tool"

[provenance]
kind = "upstream"
source = "https://modelcontextprotocol.io/specification/2025-11-25/server/tools"
+++

## Rule

Start the fixture server with a disposable backend, initialize a compatible client, then use tools/list to discover the tool and tools/call to invoke it. Assert the advertised input shape and public result, not the handler's internal function signature.

## Rationale

A direct unit call can bypass registration, protocol serialization and error mapping.

## Examples

Minimal fixture for the [Python MCP SDK v1.x](https://github.com/modelcontextprotocol/python-sdk/blob/v1.x/README.md):

```python
from mcp.server.fastmcp import FastMCP

server = FastMCP("fixture")

@server.tool()
def count_notes(folder: str) -> int:
    """Count notes in a known fixture folder without returning their contents."""
    return {"inbox": 3, "archive": 7}[folder]

if __name__ == "__main__":
    server.run(transport="stdio")
```

Use the client's initialized session: discover `count_notes`, call it with
`{"folder": "inbox"}`, then with an unknown folder. Assert a count of three vs a tool
error. This local fixture does not implement production folder access control.

## Failure modes

Check one valid call and one denied operation; the denial must not mutate the backend or look like a successful empty result.
