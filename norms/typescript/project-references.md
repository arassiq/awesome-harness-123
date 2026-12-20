+++
schema_version = 1
id = "typescript.project-references"
version = 1
title = "Build monorepo TypeScript packages across declared boundaries"
summary = "A path alias can make editor navigation work while the built consumer cannot import the package."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "architecture.project_structure" }]

[scope]
areas = ["project-references"]

[provenance]
kind = "upstream"
source = "https://www.typescriptlang.org/docs/handbook/project-references.html"
+++

## Rule

For an existing composite TypeScript workspace, declare project references between dependent packages and use build mode to check the dependency order. Keep package exports and runtime entry points aligned separately.

## Rationale

A path alias can make editor navigation work while the built consumer cannot import the package.

## Examples

```json
{"files": [], "references": [{"path": "./packages/core"}, {"path": "./apps/api"}]}
```

## Failure modes

The consumer also references its dependency; referenced projects use composite builds. Run tsc -b from a clean checkout, then import the built public entry in a runtime smoke test.
