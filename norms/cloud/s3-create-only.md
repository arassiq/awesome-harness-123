+++
schema_version = 1
id = "cloud.s3-create-only"
version = 1
title = "Create an S3 object without overwriting it"
summary = "A HEAD followed by an unconditional PUT has a race between observation and write."
status = "draft"
priority = "advisory"
delivery = "on_demand"
relations = [{ type = "related_to", target = "patterns.retry" }]

[scope]
areas = ["s3-create-only"]

[provenance]
kind = "upstream"
source = "https://docs.aws.amazon.com/AmazonS3/latest/userguide/conditional-writes.html"
+++

## Rule

Use a conditional write when an object key must only be created if absent. Use an SDK/service operation supporting this precondition; treat a precondition failure as a conflict, not proof that the existing bytes equal yours.

## Rationale

A HEAD followed by an unconditional PUT has a race between observation and write.

## Examples

```python
def create_manifest(s3, bucket, key, payload):
    return s3.put_object(
        Bucket=bucket, Key=key, Body=payload, IfNoneMatch="*",
    )
```

## Failure modes

Race different payloads for the same key in an isolated bucket. Verify one creation and that the losing writer cannot replace the winner.
