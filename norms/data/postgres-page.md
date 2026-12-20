+++
schema_version = 1
id = "data.postgres-page"
version = 2
title = "Stable keyset pagination"
summary = "Timestamp alone cannot distinguish two rows at the page boundary. A unique order does not give a cross-request snapshot."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "patterns.api-page" }]

[scope]
areas = ["postgres-page"]

[provenance]
kind = "upstream"
source = "https://www.postgresql.org/docs/current/queries-limit.html"
+++

## Rule

For a stable forward page over a fixed dataset, order by a sortable field plus a unique tie-breaker. Encode both in the continuation and use a matching comparison, order and filter for the next page. Define null ordering and mutation semantics where applicable.

## Rationale

Timestamp alone cannot distinguish two rows at the page boundary. A unique order does not give a cross-request snapshot.

## Examples

For non-null keys in descending order, continue with `WHERE (created_at, id) < ($1, $2) ORDER BY created_at DESC, id DESC LIMIT $3` **in addition to** the original scope filters. Encode both last-row values in the cursor.

## Failure modes

Place equal timestamps across the boundary and traverse all pages in both tenant fixtures; verify exact membership and no repeats.
