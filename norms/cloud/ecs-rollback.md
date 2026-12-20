+++
schema_version = 1
id = "cloud.ecs-rollback"
version = 1
title = "Distinguish deployment rollback from application recovery"
summary = "A steady-state health check can pass while the new application returns incorrect results. A task rollback cannot undo an incompatible database migration."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "cloud.ecs-rollout" }]

[scope]
areas = ["ecs-rollback"]

[provenance]
kind = "upstream"
source = "https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-circuit-breaker.html"
+++

## Rule

For supported ECS rolling deployments, configure the deployment circuit breaker and decide whether to enable rollback. Confirm a previously completed deployment exists and monitor deployment state-change events. Keep behavior and data checks separate.

## Rationale

A steady-state health check can pass while the new application returns incorrect results. A task rollback cannot undo an incompatible database migration.

## Examples

```json
{"deploymentCircuitBreaker":{"enable":true,"rollback":true}}
```

## Failure modes

In authorized staging, deploy a task that cannot become healthy and observe rollback. Separately test a healthy-but-wrong release and verify application-level detection.
