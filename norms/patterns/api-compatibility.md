+++
schema_version = 1
id = "patterns.api-compatibility"
version = 1
title = "Preserve deployed client contracts"
summary = "Backend and frontend releases can overlap, and external clients cannot be redeployed in lockstep."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "python.response-shape" }]

[scope]
areas = ["api-compatibility"]

[provenance]
kind = "upstream"
source = "https://google.aip.dev/180"
+++

## Rule

Evaluate changes from an existing client's perspective. A new required request field breaks old callers; adding an optional field may still change behavior if omission no longer means the old thing.

## Rationale

Backend and frontend releases can overlap, and external clients cannot be redeployed in lockstep.

## Examples

```json
{"title": "existing client sends only this field"}
```

## Failure modes

Send the old payload to the new service. If priority is newly optional, assert the original behavior when omitted and verify that a prior client can still consume the response.
