+++
schema_version = 1
id = "cloud.localstack"
version = 1
title = "Isolate LocalStack verification"
summary = "A shared bucket can make an empty test pass. Emulator success is not evidence of production IAM, scaling or latency."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = []

[scope]
areas = ["localstack"]

[provenance]
kind = "upstream"
source = "https://docs.localstack.cloud/aws/connecting/credentials/"
+++

## Rule

Use a test-only client with an explicit emulator endpoint and dummy credentials. Refuse an unexpected endpoint before seeding data. Allocate resources per run; wait for the service operation you need, then clean up only this run's resources.

## Rationale

A shared bucket can make an empty test pass. Emulator success is not evidence of production IAM, scaling or latency.

## Failure modes

Run two fixtures with different seeds; verify isolation. An invalid endpoint should fail closed, not fall back to AWS.
