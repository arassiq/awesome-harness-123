+++
schema_version = 1
id = "data.insert-once"
version = 1
title = "Deduplicate an event transactionally"
summary = "A pre-insert SELECT permits two consumers to win. This protects effects in the same transaction; an external side effect needs its own idempotency or outbox contract."
status = "draft"
priority = "advisory"
delivery = "on_demand"
relations = [{ type = "related_to", target = "data.postgres-txn" }]

[scope]
areas = ["insert-once"]

[provenance]
kind = "upstream"
source = "https://www.postgresql.org/docs/current/sql-insert.html"
+++

## Rule

Assume a unique constraint on (tenant_id, event_id). Run the insert and local business mutation in one transaction; mutate only if the insert returned a row. The placeholders below use psycopg parameter binding.

## Rationale

A pre-insert SELECT permits two consumers to win. This protects effects in the same transaction; an external side effect needs its own idempotency or outbox contract.

## Examples

```sql
INSERT INTO processed_events (tenant_id, event_id)
VALUES (%s, %s)
ON CONFLICT (tenant_id, event_id) DO NOTHING
RETURNING event_id;
```

## Failure modes

Race two consumers, then roll back a first attempt and retry. Assert exactly one committed mutation, not merely one marker row.
