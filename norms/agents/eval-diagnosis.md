+++
schema_version = 1
id = "agents.eval-diagnosis"
version = 1
title = "Separate discovery from execution in evals"
summary = "An incorrect outcome after supplying the correct rule cannot be diagnosed as a retrieval miss from task failure alone."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = []

[scope]
areas = ["eval-diagnosis"]

[provenance]
kind = "external"
source = "https://arxiv.org/abs/2609.22231v2"
+++

## Rule

Run an exact-rule oracle beside normal retrieval with the same source, worker, task and independent verifier. Record eligible, selected and delivered rule IDs before inspecting behavior. Keep hidden grading facts out of both prompts.

## Rationale

An incorrect outcome after supplying the correct rule cannot be diagnosed as a retrieval miss from task failure alone.

## Failure modes

Pair a paraphrased task with a distractor and compare selection and compliance separately; log variation across repeats.
