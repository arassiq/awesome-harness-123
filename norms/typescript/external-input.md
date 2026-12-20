+++
schema_version = 1
id = "typescript.external-input"
version = 1
title = "Validate unknown TypeScript inputs"
summary = "A type assertion changes the compiler's view, not the payload."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = []

[scope]
areas = ["external-input"]

[provenance]
kind = "upstream"
source = "https://www.typescriptlang.org/docs/handbook/2/everyday-types.html"
+++

## Rule

Receive untrusted parsed data as unknown. Narrow or validate the fields used by the operation before passing them into domain code. Use the project's existing validator when it expresses the contract.

## Rationale

A type assertion changes the compiler's view, not the payload.

## Failure modes

Pass structurally invalid JSON data to the public boundary and verify rejection before persistence or other effects.
