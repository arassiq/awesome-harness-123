+++
schema_version = 1
id = "agents.grader-controls"
version = 1
title = "Calibrate eval graders with positive and negative controls"
summary = "A grader can reward an exact string or tool sequence while missing actual task behavior."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "agents.eval" }]

[scope]
areas = ["grader-controls"]

[provenance]
kind = "external"
source = "https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents"
+++

## Rule

Before scoring agents, run the grader on a known-good alternative implementation and a plausible wrong outcome. Distinguish grader errors from task failures.

## Rationale

A grader can reward an exact string or tool sequence while missing actual task behavior.

## Examples

```python
assert grade(actual_ids=["b", "a"], expected_ids=["a", "b"])
assert not grade(actual_ids=["a", "a"], expected_ids=["a", "b"])
```

## Failure modes

This example assumes unordered results and a multiplicity-sensitive grader. If order matters, make it explicit and add a reversed-order negative.
