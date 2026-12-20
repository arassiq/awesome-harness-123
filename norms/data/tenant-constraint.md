+++
schema_version = 1
id = "data.tenant-constraint"
version = 1
title = "Enforce tenant-scoped relationships in PostgreSQL"
summary = "An ordinary foreign key can confirm that a parent exists without confirming it belongs to the same tenant."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "patterns.object-auth" }]

[scope]
areas = ["tenant-constraint"]

[provenance]
kind = "upstream"
source = "https://www.postgresql.org/docs/current/ddl-constraints.html"
+++

## Rule

When tenant identity is part of a relationship, constrain the pair, not just the foreign ID. Make both columns non-null for a mandatory relationship.

## Rationale

An ordinary foreign key can confirm that a parent exists without confirming it belongs to the same tenant.

## Examples

```sql
-- parent has UNIQUE (tenant_id, id); both child columns are NOT NULL
FOREIGN KEY (tenant_id, parent_id) REFERENCES parent (tenant_id, id)
```

## Failure modes

Insert a cross-tenant parent reference directly through a test connection and assert constraint failure. This integrity check does not authorize reads.
