+++
schema_version = 1
id = "agents.langsmith"
version = 1
title = "Keep offline eval cases distinct from traces"
summary = "A changing trace sample or leaked reference output makes experiment scores hard to interpret."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = []

[scope]
areas = ["langsmith"]

[provenance]
kind = "upstream"
source = "https://docs.langchain.com/langsmith/evaluation-concepts"
+++

## Rule

Use reviewed, versioned examples and independent evaluators for offline comparisons. Promote redacted production failures to development fixtures deliberately; keep held-out cases and expected outcomes out of agent input.

## Rationale

A changing trace sample or leaked reference output makes experiment scores hard to interpret.

## Failure modes

Rerun two candidates on the same frozen dataset and check that access to reference outputs is limited to evaluators.
