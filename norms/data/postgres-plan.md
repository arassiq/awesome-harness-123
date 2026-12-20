+++
schema_version = 1
id = "data.postgres-plan"
version = 1
title = "Diagnose a slow PostgreSQL query"
summary = "A tiny fixture or one selective parameter can make an index look useful while hiding the common slow path."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = []

[scope]
areas = ["postgres-plan"]

[provenance]
kind = "upstream"
source = "https://www.postgresql.org/docs/current/using-explain.html"
+++

## Rule

Start with the query shape, representative parameter values and data distribution. Inspect the plan and compare estimated with observed rows on a safe fixture. EXPLAIN ANALYZE executes the statement; do not treat it as a read-only preview.

## Rationale

A tiny fixture or one selective parameter can make an index look useful while hiding the common slow path.

## Failure modes

Compare work and latency on representative distributions before and after the change; do not require a particular plan node regardless of data.
