+++
schema_version = 1
id = "cloud.localstack-init"
version = 1
title = "Wait for the fixture resource, not just the emulator port"
summary = "A listening endpoint can precede fixture creation; retries in product code then mask a test environment race."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "cloud.localstack" }]

[scope]
areas = ["localstack-init"]

[provenance]
kind = "upstream"
source = "https://docs.localstack.cloud/aws/capabilities/config/initialization-hooks/"
+++

## Rule

Provision disposable resources at the correct initialization stage. Check the specific API and resource the test needs before starting the application.

## Rationale

A listening endpoint can precede fixture creation; retries in product code then mask a test environment race.

## Examples

```python
# client is bound to the test endpoint and dummy credentials
client.head_bucket(Bucket=fixture_bucket)
```

## Failure modes

Start from an empty environment. Make a setup hook fail and verify the test reports a fixture failure rather than a misleading business assertion.
