+++
schema_version = 1
id = "cloud.s3-versioning"
version = 1
title = "Test recovery of versioned S3 data"
summary = "A delete marker can hide a key even though its earlier data is still recoverable. Permanently deleting a version is different."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "cloud.rds-restore" }]

[scope]
areas = ["s3-versioning"]

[provenance]
kind = "upstream"
source = "https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html"
+++

## Rule

Where recovery relies on S3 versioning, record which bucket and version are protected and verify lifecycle policies retain noncurrent versions long enough. Treat current-key access separately from retrieval by version.

## Rationale

A delete marker can hide a key even though its earlier data is still recoverable. Permanently deleting a version is different.

## Examples

```python
result = s3.get_object(Bucket=bucket, Key=key, VersionId=known_version)
```

## Failure modes

In a disposable versioned bucket overwrite then delete a fixture key. Read the original version and compare its bytes; close the response stream.
