+++
schema_version = 1
id = "patterns.api-page"
version = 1
title = "Define a bounded API continuation contract"
summary = "A cursor is a navigation aid, not an authorization token. An unbounded page can overwhelm clients even with correct ordering."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = []

[scope]
areas = ["api-page"]

[provenance]
kind = "upstream"
source = "https://www.postgresql.org/docs/current/queries-limit.html"
+++

## Rule

Define the default and maximum page size, stable order and continuation semantics. Bind continuation to the allowed filter and authorization scope; recheck authorization on every request. Document whether changes between pages can affect membership.

## Rationale

A cursor is a navigation aid, not an authorization token. An unbounded page can overwhelm clients even with correct ordering.

## Failure modes

Test the boundary and final page; re-use a cursor with a different tenant/filter and verify it cannot reveal unauthorized records.
