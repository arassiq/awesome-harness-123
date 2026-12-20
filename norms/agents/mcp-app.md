+++
schema_version = 1
id = "agents.mcp-app"
version = 1
title = "Separate MCP App UI from model-facing data"
summary = "A rendered button is not permission; sending the entire display dataset as tool text wastes context."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = []

[scope]
areas = ["mcp-app"]

[provenance]
kind = "upstream"
source = "https://modelcontextprotocol.io/extensions/apps/overview"
+++

## Rule

Link the app's tool and UI resource according to the target host and SDK. Keep the model-facing result concise, put display-only detail on the UI path, and retain server-side authorization for actions originating in the view.

## Rationale

A rendered button is not permission; sending the entire display dataset as tool text wastes context.

## Failure modes

Verify useful output without the UI, then exercise a supported host and a denied UI action. Do not place secrets in client-visible data.
