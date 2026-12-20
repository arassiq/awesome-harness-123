+++
schema_version = 1
id = "python.txn-owner"
version = 1
title = "Give one layer ownership of a database transaction"
summary = "An inner commit can leave half the workflow durable after a later failure."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "python.orm-session" }]

[scope]
areas = ["txn-owner"]

[provenance]
kind = "upstream"
source = "https://docs.sqlalchemy.org/en/20/orm/session_basics.html"
+++

## Rule

Use the service operation to define commit or rollback across related writes. Helpers using its session should not commit independently; flush only when a generated value or early constraint check is needed.

## Rationale

An inner commit can leave half the workflow durable after a later failure.

## Examples

```python
async with session_factory.begin() as session:
    session.add(order)
    await session.flush()
    session.add(make_order_event(order.id))
```

## Failure modes

Assumes async_sessionmaker and an event row in the same database. Force the second write to fail and check from a fresh session that neither row exists.
