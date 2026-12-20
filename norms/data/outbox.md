+++
schema_version = 1
id = "data.outbox"
version = 1
title = "Commit business state and its event together"
summary = "Committing the database then calling a broker leaves a crash gap in which an accepted change never produces an event."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "cloud.sqs-delivery" }]

[scope]
areas = ["outbox"]

[provenance]
kind = "upstream"
source = "https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html"
+++

## Rule

When a PostgreSQL change must emit a message, persist the change and an outbox record in the same transaction. Publish committed rows separately; consumers must tolerate duplicate publication.

## Rationale

Committing the database then calling a broker leaves a crash gap in which an accepted change never produces an event.

## Examples

```sql
BEGIN;
INSERT INTO orders (id) VALUES ($1);
INSERT INTO outbox (event_id, order_id, kind) VALUES ($2, $1, 'order_created');
COMMIT;
```

## Failure modes

Illustrative parameterized statements. Interrupt after commit, and separately after publish before marking sent. Assert eventual delivery and one business effect.
