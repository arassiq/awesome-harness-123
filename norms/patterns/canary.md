+++
schema_version = 1
id = "patterns.canary"
version = 1
title = "Compare a release cohort with a representative control"
summary = "A release serving a small fraction of traffic can fail badly while fleet metrics look healthy."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "patterns.slo-alert" }]

[scope]
areas = ["canary"]

[provenance]
kind = "external"
source = "https://sre.google/workbook/canarying-releases/"
+++

## Rule

Before rollout, choose user-visible success and stop conditions. Compare canary and control over comparable traffic; segment by version rather than reading fleet-wide averages. Insufficient sample volume is inconclusive, not a pass.

## Rationale

A release serving a small fraction of traffic can fail badly while fleet metrics look healthy.

## Examples

```text
control: 20 failures / 20,000 requests = 0.1%
canary:  10 failures /    200 requests = 5%
fleet:   30 failures / 20,200 requests ≈ 0.15%
```

## Failure modes

Replay a regression affecting only the new version; ensure the gate surfaces it. These example rates are not a rollout threshold.
