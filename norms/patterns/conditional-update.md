+++
schema_version = 1
id = "patterns.conditional-update"
version = 1
title = "Prevent silent lost updates at the API boundary"
summary = "Two clients can each have valid input but disagree about which revision they edited."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "data.postgres-txn" }]

[scope]
areas = ["conditional-update"]

[provenance]
kind = "upstream"
source = "https://www.rfc-editor.org/rfc/rfc9110.html#section-13.1.1"
+++

## Rule

If edits require optimistic concurrency, issue a strong ETag for the representation and require the current validator on update. Apply compare-and-write atomically. Report a failed If-Match precondition rather than overwriting a newer change.

## Rationale

Two clients can each have valid input but disagree about which revision they edited.

## Examples

```http
PATCH /notes/42 HTTP/1.1
If-Match: "rev-7"
```

## Failure modes

Have two authorized clients edit revision 7. After the first commits revision 8, the second must not modify it; expect 412 for the stale precondition.
