+++
schema_version = 1
id = "cloud.s3-fixture"
version = 1
title = "Force a second page with three objects"
summary = "PageSize exercises service pagination; MaxItems would cap the whole iterator and test a different behavior."
status = "draft"
priority = "advisory"
delivery = "on_demand"

[scope]
areas = ["s3-list"]

[[relations]]
type = "example_of"
target = "cloud.s3-list"

[provenance]
kind = "upstream"
source = "https://docs.aws.amazon.com/boto3/latest/guide/paginators.html"
+++

## Rule

In a disposable bucket seed p/a, p/b, p/c and other/x. Iterate client.get_paginator('list_objects_v2').paginate(Bucket=bucket, Prefix='p/', PaginationConfig={'PageSize': 2}). Collect Key from each page's Contents, treating missing Contents as empty.

## Rationale

PageSize exercises service pagination; MaxItems would cap the whole iterator and test a different behavior.

## Failure modes

Use the production listing function with the page-size seam; assert the three expected keys and an empty result for a missing prefix.
