+++
schema_version = 1
id = "infra.tofu-locking"
version = 1
title = "Preserve exclusive state ownership"
summary = "Two writers managing one state can lose updates; a stale-looking lock is not proof that the original job stopped."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "infra.tofu-state" }]

[scope]
areas = ["tofu-locking"]

[provenance]
kind = "upstream"
source = "https://opentofu.org/docs/language/state/locking/"
+++

## Rule

Use a state backend that supports locking for concurrent writers. Investigate the recorded lock holder before recovery. Do not bypass a lock to unblock a second apply.

## Rationale

Two writers managing one state can lose updates; a stale-looking lock is not proof that the original job stopped.

## Examples

```text
job B sees lock held by A → inspect A and backend → wait or recover under runbook
not: contention → apply with locking disabled
```

## Failure modes

Run two writers against disposable state; verify contention prevents parallel mutation. Never use a live workspace for this test.
