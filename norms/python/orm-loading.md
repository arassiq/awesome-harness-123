+++
schema_version = 1
id = "python.orm-loading"
version = 2
title = "Make ORM reads explicit at serialization"
summary = "Traversing unloaded attributes can trigger unexpected I/O or fail after the session closes."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = []

[scope]
areas = ["orm-loading"]

[provenance]
kind = "upstream"
source = "https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html"
+++

## Rule

Fetch relationships required by the response within the async query boundary, using an explicit loading strategy suited to the query. Map the result to its response shape before handing it to code that cannot await database access.

## Rationale

Traversing unloaded attributes can trigger unexpected I/O or fail after the session closes.

## Examples

When the response always includes line items, fetch `select(Order).options(selectinload(Order.items))` within the session instead of triggering a lazy read while converting the returned order to JSON.

## Failure modes

Serialize a populated related object after leaving the session. Check result fields and unintended additional queries.
