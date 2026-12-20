+++
schema_version = 1
id = "python.http-client"
version = 1
title = "Reuse an outbound HTTP client"
summary = "Requests using the same client can reuse connections. Keep user credentials request-scoped, not in mutable global client headers."
status = "draft"
priority = "advisory"
delivery = "on_demand"
relations = [{ type = "example_of", target = "python.async-io" }]

[scope]
areas = ["http-client"]

[provenance]
kind = "upstream"
source = "https://www.python-httpx.org/advanced/clients/"
+++

## Rule

Create an AsyncClient per service lifecycle, not per outbound request. This FastAPI example gives the app ownership and clean teardown. Configure timeouts and pool limits for the upstream contract.

## Rationale

Requests using the same client can reuse connections. Keep user credentials request-scoped, not in mutable global client headers.

## Examples

```python
from contextlib import asynccontextmanager
import httpx
from fastapi import FastAPI

@asynccontextmanager
async def lifespan(app):
    async with httpx.AsyncClient() as client:
        app.state.http = client
        yield

app = FastAPI(lifespan=lifespan)
```

## Failure modes

Start two requests with distinct identities and assert headers are isolated; drive lifespan in the test and check client closure.
