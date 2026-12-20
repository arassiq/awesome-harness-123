+++
schema_version = 1
id = "patterns.object-auth"
version = 1
title = "Authorize access to the specific resource"
summary = "Authentication alone identifies the caller; it does not decide which records they may access."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "backend.python.api_design" }]

[scope]
areas = ["object-auth"]

[provenance]
kind = "upstream"
source = "https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html"
+++

## Rule

Use the authenticated principal and the requested object together when authorizing reads and writes. Do not trust a tenant ID from a URL, model tool argument or request body as proof of membership.

## Rationale

Authentication alone identifies the caller; it does not decide which records they may access.

## Examples

```sql
-- Bind tenant from trusted authorization context, not from the JSON body.
SELECT id, title FROM notes WHERE tenant_id = $1 AND id = $2;
```

## Failure modes

This predicate fits a tenant-owned model; also enforce roles or record grants where required. Test same-role callers from two tenants against the same object ID.
