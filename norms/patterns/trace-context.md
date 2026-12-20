+++
schema_version = 1
id = "patterns.trace-context"
version = 1
title = "Propagate trace context across asynchronous boundaries"
summary = "Without propagation, a failed job and the request that scheduled it look unrelated."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "agents.harness" }]

[scope]
areas = ["trace-context"]

[provenance]
kind = "upstream"
source = "https://opentelemetry.io/docs/concepts/context-propagation/"
+++

## Rule

Use the telemetry propagator when publishing or consuming work outside automatically instrumented HTTP. Propagate only allowed metadata at trust boundaries; trace identifiers are not identity or authorization.

## Rationale

Without propagation, a failed job and the request that scheduled it look unrelated.

## Examples

```python
from opentelemetry import propagate
headers = {}
propagate.inject(headers)  # publisher: attach headers to the message
# consumer: pass propagate.extract(message.headers) as the new span's context
```

## Failure modes

Inspect an exported request and worker trace from a fixture. Confirm causality (parent or link as designed) and absence of secrets in baggage.
