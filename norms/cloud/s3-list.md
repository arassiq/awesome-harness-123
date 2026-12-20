+++
schema_version = 1
id = "cloud.s3-list"
version = 2
title = "Traverse S3 object pages"
summary = "A successful first response need not contain the whole prefix."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "cloud.localstack" }]

[scope]
areas = ["s3-list"]

[provenance]
kind = "upstream"
source = "https://docs.aws.amazon.com/AmazonS3/latest/API/API_ListObjectsV2.html"
+++

## Rule

For a complete listing, preserve bucket and prefix and follow ListObjectsV2 continuation until the response is not truncated. Prefer the SDK paginator. Distinguish an intentionally bounded preview from complete results.

## Rationale

A successful first response need not contain the whole prefix.

## Examples

With boto3, iterate `s3.get_paginator('list_objects_v2').paginate(Bucket=bucket, Prefix=prefix)`. Use `PaginationConfig={'PageSize': 2}` and three matching keys in the fixture; do not use `MaxItems=2` to exercise full traversal.

## Failure modes

Force a second page; assert the exact keys including the final page and excluding a neighboring prefix.
