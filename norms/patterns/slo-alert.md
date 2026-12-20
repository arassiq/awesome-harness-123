+++
schema_version = 1
id = "patterns.slo-alert"
version = 1
title = "Page for sustained user-visible error-budget burn"
summary = "A busy but healthy service can trigger noise; a low-CPU broken endpoint can go unnoticed."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "cloud.ecs-scaling" }]

[scope]
areas = ["slo-alert"]

[provenance]
kind = "external"
source = "https://sre.google/workbook/alerting-on-slos/"
+++

## Rule

Define a good event and eligible events at the service boundary. Alert on error-budget burn over suitable short and long windows; use raw CPU and queue metrics to diagnose, not automatically to page.

## Rationale

A busy but healthy service can trigger noise; a low-CPU broken endpoint can go unnoticed.

## Examples

```text
99.9% success objective → allowed bad fraction 0.001
Observed bad fraction 0.005 → burn rate 5×
```

## Failure modes

Illustrative objective, not a default. Replay a sustained outage and an isolated blip; handle zero or very low traffic explicitly.
