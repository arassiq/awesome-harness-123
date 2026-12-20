+++
schema_version = 1
id = "agents.eval"
version = 2
title = "Grade task outcomes independently"
summary = "One lucky run or a grader based on the agent's own claims can reverse a comparison."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "agents.eval-diagnosis" }]

[scope]
areas = ["eval"]

[provenance]
kind = "external"
source = "https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents"
+++

## Rule

Freeze the task, clean fixture and acceptance checks before comparing variants. Grade end state, not one preferred tool sequence unless that sequence is itself required. Repeat paired trials; include retries and review work in cost per accepted task.

## Rationale

One lucky run or a grader based on the agent's own claims can reverse a comparison.

## Examples

For “return all IDs,” seed three across two pages. `[a, b]` must fail and `[a, b, c]` must pass even if implementations make different valid calls. A worker reporting “all tests passed” is not an input to this grader.

## Failure modes

Include a plausible but incorrect output and a valid alternate solution; the grader should reject only the former. Keep hidden answers outside instructions.
