+++
schema_version = 1
id = "data.pg-online-check"
version = 1
title = "Stage PostgreSQL constraint validation"
summary = "Doing validation in the same long transaction as the initial DDL can defeat the intended lock-duration reduction."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "python.alembic" }]

[scope]
areas = ["pg-online-check"]

[provenance]
kind = "upstream"
source = "https://www.postgresql.org/docs/current/sql-altertable.html"
+++

## Rule

For a supported CHECK constraint on a large live table, consider adding it NOT VALID, repairing legacy rows, then validating in a later transaction. Check lock requirements for the target PostgreSQL version.

## Rationale

Doing validation in the same long transaction as the initial DDL can defeat the intended lock-duration reduction.

## Examples

```sql
ALTER TABLE jobs ADD CONSTRAINT jobs_qty CHECK (qty >= 0) NOT VALID;
-- Commit; repair legacy rows; run separately:
ALTER TABLE jobs VALIDATE CONSTRAINT jobs_qty;
```

## Failure modes

Test that new invalid writes fail before validation and that validation detects legacy violations. A CHECK alone does not reject NULL.
