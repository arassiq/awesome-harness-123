+++
schema_version = 1
id = "cloud.ecs-scaling"
version = 2
title = "Choose an ECS load signal"
summary = "Adding consumers to a database-bound service can grow connection pressure without increasing completions."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "data.db-pool" }]

[scope]
areas = ["ecs-scaling"]

[provenance]
kind = "upstream"
source = "https://docs.aws.amazon.com/AmazonECS/latest/developerguide/capacity-autoscaling-best-practice.html"
+++

## Rule

For a scaling change, identify the service objective and bottleneck. Pick a signal that rises with demand and falls when useful capacity is added. Compare per-task throughput, latency or queue age against downstream saturation before choosing a target.

## Rationale

Adding consumers to a database-bound service can grow connection pressure without increasing completions.

## Examples

If doubling consumers leaves completions per minute unchanged while database waits rise, investigate the database before adding more ECS tasks. If throughput rises and backlog age falls, the same experiment supports consumer scaling.

## Failure modes

At fixed offered load vary task count in authorized staging. Compare completed work and latency; a valid IaC plan alone proves neither.
