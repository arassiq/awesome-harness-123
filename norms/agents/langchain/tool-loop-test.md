+++
schema_version = 1
id = "agents.langchain.tool-loop-test"
version = 1
title = "Test the agent loop independently of model randomness"
summary = "A scripted model tests wiring but cannot establish production selection quality. A real model alone makes wiring regressions harder to isolate."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "agents.eval" }]

[scope]
areas = ["langchain-tool-loop-test"]

[provenance]
kind = "upstream"
source = "https://docs.langchain.com/oss/python/langchain/test"
+++

## Rule

Script the model's tool request and final response in one deterministic fixture. Exercise the real registration, arguments, tool implementation and loop. Separately use held-out live-model trials to test whether the model chooses that tool.

## Rationale

A scripted model tests wiring but cannot establish production selection quality. A real model alone makes wiring regressions harder to isolate.

## Examples

```text
script: tool_call(count_notes, folder=inbox) → tool result → final answer
fixture: inbox contains 3 notes
assert: tool observed folder=inbox; tool result was 3; run terminated
```

## Failure modes

Make a fixture tool return an error and verify the loop doesn't report successful evidence. Keep the tool-selection eval free to choose any valid sequence.
