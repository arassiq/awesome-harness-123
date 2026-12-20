+++
schema_version = 1
id = "cloud.sqs-delivery"
version = 1
title = "Make queue redelivery safe"
summary = "A consumer can commit and then stop before acknowledging. Deduping only in process memory loses protection after restart."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = []

[scope]
areas = ["sqs-delivery"]

[provenance]
kind = "upstream"
source = "https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues-at-least-once-delivery.html"
+++

## Rule

Assume a standard queue can redeliver a message. Acknowledge only after the intended durable outcome; use a durable business-operation identity to make repeat delivery safe.

## Rationale

A consumer can commit and then stop before acknowledging. Deduping only in process memory loses protection after restart.

## Failure modes

Deliver the same event twice across a consumer restart and verify one business effect.
