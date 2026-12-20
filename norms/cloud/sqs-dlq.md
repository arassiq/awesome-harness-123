+++
schema_version = 1
id = "cloud.sqs-dlq"
version = 1
title = "Quarantine poison messages before redrive"
summary = "Repeatedly replaying malformed messages burns capacity and can amplify downstream writes."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "cloud.sqs-delivery" }]

[scope]
areas = ["sqs-dlq"]

[provenance]
kind = "upstream"
source = "https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-dead-letter-queues.html"
+++

## Rule

Set a redrive policy from the retry and processing contract. Monitor the dead-letter queue and redrive only after correcting the cause and confirming repeat safety.

## Rationale

Repeatedly replaying malformed messages burns capacity and can amplify downstream writes.

## Examples

```text
invalid schema → bounded receives → DLQ + alarm
fix decoder → replay one synthetic failure → verify effect → authorize batch redrive
```

## Failure modes

Check that one malformed message reaches quarantine while a valid one completes. Assess ordering requirements before adding a DLQ to a FIFO workflow.
