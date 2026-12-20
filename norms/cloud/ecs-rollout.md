+++
schema_version = 1
id = "cloud.ecs-rollout"
version = 1
title = "Leave headroom for ECS replacements"
summary = "Rounded percentages at a small desired count can leave no legal rollout step."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = []

[scope]
areas = ["ecs-rollout"]

[provenance]
kind = "upstream"
source = "https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-type-ecs.html"
+++

## Rule

For rolling replacement, calculate whether the minimum healthy and maximum running counts permit at least one task to stop or start at the actual desired count. Include placement capacity and readiness time.

## Rationale

Rounded percentages at a small desired count can leave no legal rollout step.

## Failure modes

Exercise replacement at the smallest supported count in staging and confirm a healthy task can serve while the deployment progresses.
