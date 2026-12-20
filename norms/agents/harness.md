+++
schema_version = 1
id = "agents.harness"
version = 1
title = "Separate worker reports from verified outcomes"
summary = "A successful process exit or confident report is not acceptance evidence."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = []

[scope]
areas = ["harness"]

[provenance]
kind = "external"
source = "https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents"
+++

## Rule

Bind the task, attempt, source revision and verifier before execution. Keep worker-reported completion distinct from an independent check of resulting state. An interrupted or denied run stays distinguishable from a failed assertion.

## Rationale

A successful process exit or confident report is not acceptance evidence.

## Failure modes

Replay a report claiming success while the verifier fails; the coordinator must not mark the task accepted.
