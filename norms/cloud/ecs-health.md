+++
schema_version = 1
id = "cloud.ecs-health"
version = 1
title = "Probe container health from the deployed image"
summary = "A shell command that works on a laptop can mark healthy tasks unhealthy if the image lacks curl or the endpoint binds elsewhere."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "cloud.ecs-rollout" }]

[scope]
areas = ["ecs-health"]

[provenance]
kind = "upstream"
source = "https://docs.aws.amazon.com/AmazonECS/latest/developerguide/healthcheck.html"
+++

## Rule

Use a health command present in the runtime image. Test its exit status from inside the container against the local service; choose startup tolerance based on measured initialization.

## Rationale

A shell command that works on a laptop can mark healthy tasks unhealthy if the image lacks curl or the endpoint binds elsewhere.

## Examples

```json
["CMD-SHELL", "curl -fsS http://localhost:8080/health || exit 1"]
```

## Failure modes

Only use this example if the image contains curl and a shell. Test success and failure in the final image; container health is not the same as load balancer readiness.
