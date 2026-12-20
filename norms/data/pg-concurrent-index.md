+++
schema_version = 1
id = "data.pg-concurrent-index"
version = 1
title = "Account for incomplete concurrent index builds"
summary = "An interrupted build can leave an invalid index. The presence of the index name is not proof it is usable."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "data.postgres-plan" }]

[scope]
areas = ["pg-concurrent-index"]

[provenance]
kind = "upstream"
source = "https://www.postgresql.org/docs/current/sql-createindex.html"
+++

## Rule

For an index added to a busy PostgreSQL table, evaluate concurrent building and its operational cost. Run CREATE INDEX CONCURRENTLY outside a transaction block. Check index validity after interruption before declaring the migration complete.

## Rationale

An interrupted build can leave an invalid index. The presence of the index name is not proof it is usable.

## Examples

```sql
SELECT indisvalid FROM pg_index
WHERE indexrelid = to_regclass('public.orders_created_idx');
```

## Failure modes

Check that exactly one row is returned and it is true. Plan invalid-index recovery explicitly before retry; do not rely on IF NOT EXISTS as a repair.
