+++
schema_version = 1
id = "patterns.cache"
version = 2
title = "Keep cached reads scoped and coherent"
summary = "A fast cache hit may still disclose another tenant's value or serve obsolete state."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = []

[scope]
areas = ["cache"]

[provenance]
kind = "upstream"
source = "https://redis.io/docs/latest/develop/reference/client-side-caching/"
+++

## Rule

Define key identity from the inputs and authorization scope affecting the returned value. Define when writes invalidate cached data and what stale reads the contract permits. Pick a TTL from that contract, not from an example.

## Rationale

A fast cache hit may still disclose another tenant's value or serve obsolete state.

## Examples

For a tenant-local catalog, `catalog:{tenant}:{locale}:{product_id}` distinguishes variants. If two users in one tenant may see different fields, this key alone is insufficient: cache only a shared representation or include the authorized view.

## Failure modes

Test identical record IDs under two tenants, then update one record and verify observable freshness for both.
