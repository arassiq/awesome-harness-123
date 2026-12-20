+++
schema_version = 1
id = "agents.paired-eval"
version = 1
title = "Grade pagination independently of an agent report"
summary = "A set comparison misses duplicate IDs. Comparing counts preserves multiplicity without requiring an order the task never specified."
status = "draft"
priority = "advisory"
delivery = "on_demand"
relations = [{ type = "example_of", target = "agents.eval" }]

[scope]
areas = ["paired-eval"]

[provenance]
kind = "external"
source = "https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents"
+++

## Rule

Seed independent expected IDs in the verifier. Compare the observed public result on the same fixture for each arm. Do not require a particular tool sequence or rely on the worker's pass/fail statement.

## Rationale

A set comparison misses duplicate IDs. Comparing counts preserves multiplicity without requiring an order the task never specified.

## Examples

```python
from collections import Counter

def grade(actual_ids, expected_ids):
    return Counter(actual_ids) == Counter(expected_ids)
```

## Failure modes

Reject a missing final page and an extra duplicate; accept a different order if order is not part of the contract.
