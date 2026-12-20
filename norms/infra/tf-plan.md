+++
schema_version = 1
id = "infra.tf-plan"
version = 1
title = "Review actual infrastructure effects"
summary = "A valid configuration can target the wrong environment; a speculative plan is not an applied change."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = []

[scope]
areas = ["tf-plan"]

[provenance]
kind = "upstream"
source = "https://developer.hashicorp.com/terraform/cli/commands/plan"
+++

## Rule

Use the project's pinned Terraform CLI, provider lockfile, backend and intended workspace. Inspect the plan for replacements, deletes and effects outside scope. Treat apply as a separate authorized operation.

## Rationale

A valid configuration can target the wrong environment; a speculative plan is not an applied change.

## Failure modes

In a disposable fixture change a replacement-sensitive attribute and check that review exposes replacement, not merely a successful plan exit.
