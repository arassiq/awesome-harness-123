+++
schema_version = 1
id = "data.postgres-txn"
version = 1
title = "Retry a serialization failure at transaction scope"
summary = "Repeating only the final statement reuses decisions from an invalidated transaction."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = []

[scope]
areas = ["postgres-txn"]

[provenance]
kind = "upstream"
source = "https://www.postgresql.org/docs/current/transaction-iso.html"
+++

## Rule

If PostgreSQL aborts a serializable transaction due to a serialization failure, roll it back. When retry is appropriate, rerun the whole transaction, including decisions based on prior reads. Keep irreversible effects outside the replay path.

## Rationale

Repeating only the final statement reuses decisions from an invalidated transaction.

## Failure modes

Use two connections contending on a business invariant; verify the invariant after retry and that external effects were not duplicated.
