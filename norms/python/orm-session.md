+++
schema_version = 1
id = "python.orm-session"
version = 2
title = "Give concurrent work its own AsyncSession"
summary = "A session tracks mutable transaction state; extra sessions are not a way to preserve atomicity."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "data.postgres-txn" }]

[scope]
areas = ["orm-session"]

[provenance]
kind = "upstream"
source = "https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html"
+++

## Rule

Scope a session to one sequential unit of work. Concurrent asyncio tasks requiring independent transactions each get their own AsyncSession from the factory; do not pass one session into gather. If writes must commit together, keep one transaction with sequential session use.

## Rationale

A session tracks mutable transaction state; extra sessions are not a way to preserve atomicity.

## Examples

Two tasks running via `asyncio.gather()` each enter `async with factory() as session:` inside their own coroutine. If both writes must succeed together, use sequential writes in **one** transaction instead.

## Failure modes

Inject a failure between coupled writes and assert rollback in a fresh session; verify independent concurrent jobs do not share sessions.
