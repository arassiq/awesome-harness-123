+++
schema_version = 1
id = "typescript.exhaustive-state"
version = 1
title = "Handle every validated result variant"
summary = "The compiler can flag a newly added variant. It cannot validate external JSON at runtime."
status = "draft"
priority = "advisory"
delivery = "on_demand"
relations = [{ type = "related_to", target = "typescript.external-input" }]

[scope]
areas = ["exhaustive-state"]

[provenance]
kind = "upstream"
source = "https://www.typescriptlang.org/docs/handbook/2/narrowing.html"
+++

## Rule

After runtime validation, represent outcomes with a discriminated union. Use an exhaustive branch when adding a new state should require a handler change.

## Rationale

The compiler can flag a newly added variant. It cannot validate external JSON at runtime.

## Examples

```typescript
type Result = { kind: "ok"; value: string } | { kind: "denied" };

function label(r: Result): string {
  switch (r.kind) {
    case "ok": return r.value;
    case "denied": return "Permission denied";
    default: { const missing: never = r; return missing; }
  }
}
```

## Failure modes

Add a blocked variant in a type-check fixture. The unchanged handler should no longer compile.
