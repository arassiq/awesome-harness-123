+++
schema_version = 1
id = "cloud.sqs-visibility"
version = 1
title = "Extend an SQS processing lease"
summary = "Visibility suppresses normal concurrent delivery temporarily; renewal does not guarantee exactly-once effects."
status = "draft"
priority = "advisory"
delivery = "on_demand"
relations = [{ type = "example_of", target = "cloud.sqs-delivery" }]

[scope]
areas = ["sqs-visibility"]

[provenance]
kind = "upstream"
source = "https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-visibility-timeout.html"
+++

## Rule

If work can outlast its initial visibility timeout, renew while the worker owns the current receipt handle. Use an extension derived from processing time and service limits; stop renewing on completion or loss of ownership.

## Rationale

Visibility suppresses normal concurrent delivery temporarily; renewal does not guarantee exactly-once effects.

## Examples

```python
def renew(sqs, queue_url, receipt, extension_seconds):
    return sqs.change_message_visibility(
        QueueUrl=queue_url, ReceiptHandle=receipt,
        VisibilityTimeout=extension_seconds,
    )
```

## Failure modes

Force a worker to stop after commit but before delete. Allow redelivery and verify the durable effect is not repeated.
