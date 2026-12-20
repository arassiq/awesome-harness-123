+++
schema_version = 1
id = "backend.python.testing"
version = 2
title = "Exercise FastAPI lifespan in async tests"
summary = "In-process requests alone do not start application lifespan or verify deployed network behavior."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = []

[scope]
areas = ["api-test"]

[provenance]
kind = "upstream"
source = "https://fastapi.tiangolo.com/advanced/async-tests/"
+++

## Rule

When startup provisions dependencies, arrange lifespan explicitly in an async HTTPX ASGI test. Keep test resources scoped to the fixture and close them at teardown.

## Rationale

In-process requests alone do not start application lifespan or verify deployed network behavior.

## Failure modes

Use a route dependent on startup state and verify teardown; label this an application integration test, not a deployed E2E test.
