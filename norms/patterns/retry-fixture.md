+++
schema_version = 1
id = "patterns.retry-fixture"
version = 1
title = "Test ambiguous write completion"
summary = "A fixture that throws before committing only tests the easy failure and misses duplicate writes."
status = "draft"
priority = "advisory"
delivery = "on_demand"

[scope]
areas = ["retry"]

[[relations]]
type = "example_of"
target = "patterns.retry"

[provenance]
kind = "upstream"
source = "https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/"
+++

## Rule

Use a fake sink keyed by operation ID. On the first call persist the effect but raise a timeout before returning. Allow the next call to return the persisted receipt. Inject clock and randomness rather than sleeping in the test.

## Rationale

A fixture that throws before committing only tests the easy failure and misses duplicate writes.

## Failure modes

Assert one persisted effect and bounded attempts; a permanent validation failure should not enter backoff.
