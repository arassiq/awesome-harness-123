+++
schema_version = 1
id = "patterns.retry"
version = 2
title = "Own retries at one boundary"
summary = "Layered retries multiply load. A timeout does not mean a write failed."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = []

[scope]
areas = ["retry"]

[provenance]
kind = "upstream"
source = "https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/"
+++

## Rule

Check SDK retries first. Retry only eligible transient failures within the request deadline and only when replay is safe. Use bounded backoff with jitter according to the service contract. For ambiguous write outcomes require idempotency or reconciliation.

## Rationale

Layered retries multiply load. A timeout does not mean a write failed.

## Examples

If a payment POST times out after submission, reuse the service's supported idempotency key for that operation or reconcile its status. Do not generate a fresh key for every retry.

## Failure modes

Simulate a committed write followed by response loss; verify one effect. Use a fake clock to test exhaustion without sleeping.
