+++
schema_version = 1
id = "data.db-pool"
version = 2
title = "Budget database connections across workers"
summary = "An apparently small per-process pool multiplied across ECS tasks can exhaust PostgreSQL connections."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = []

[scope]
areas = ["db-pool"]

[provenance]
kind = "upstream"
source = "https://docs.sqlalchemy.org/en/20/core/pooling.html"
+++

## Rule

For a bounded QueuePool-style configuration, account for pool size plus allowed overflow per engine, across processes, replicas and overlapping deployments. Reserve capacity for other clients. Check actual database limits before increasing concurrency.

## Rationale

An apparently small per-process pool multiplied across ECS tasks can exhaust PostgreSQL connections.

## Examples

Four replicas × two processes × (pool size 5 + overflow 2) = **56 possible client connections**, before rollout overlap, migrations, and other clients. These are example inputs, not recommended limits.

## Failure modes

Measure checked-out connections, acquisition waits and database saturation under representative concurrency; reject a larger pool if only waits move downstream.
