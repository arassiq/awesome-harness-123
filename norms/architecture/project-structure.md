+++
schema_version = 1
id = "architecture.project_structure"
version = 1
title = "Project structure and module boundaries"
summary = "Organize by cohesive responsibility; separate package layout from deployment architecture."
status = "active"
priority = "advisory"
delivery = "scoped"
relations = []

[scope]
tasks = ["design", "scaffolding", "refactoring"]

[provenance]
kind = "repository"
source = "User-requested reusable guidance; docs/design/project-structure.md"
owner = "project-maintainers"
reviewed_at = "2026-12-03"
+++

## Rule

Respect the existing parent project's purpose, packaging, conventions, and ownership boundaries.
Place a new capability within that architecture unless a reviewed requirement justifies separation.
Organize code around cohesive capabilities and explicit dependencies, not file-count thresholds.
Keep a small application in one deployable unit unless independent deployment, scaling, ownership,
or security requirements justify a service boundary. Python modules/subpackages are not microservices.

Introduce a subpackage when it groups meaningful related responsibilities or establishes an
interface; keep simple cohesive modules flat. Avoid speculative empty directories, one-class-per-file
rules, and generic `utils` or `services` dumping grounds. Separate entry points from application
behavior and runtime/infrastructure adapters. CLI, future API, and UI callers should reuse the same
application operations rather than duplicate lifecycle logic.

Use the ecosystem's packaging conventions. For an installable Python project already using a
`src/` layout, preserve it unless a concrete requirement justifies changing it. Do not confuse a
flat module directory inside `src/package/` with a repository-level flat packaging layout.

Add frontend and deployment/IaC code in clearly named areas when those components exist. They do
not, by themselves, require separate services, repositories, or a microservice framework.
Review existing imports before restructuring. Preserve public entry points and behavior, update
packaging/resource paths, and verify the installed CLI and relevant E2E paths after a move.
Separate mechanical moves from behavioral changes when practical.

## Rationale

Directory depth is not an architectural guarantee. Grouping code that changes together improves
navigation; explicit dependencies improve maintainability and testing. Independent services add
deployment and communication responsibilities that module organization does not require.

This is reviewed project guidance, not a universal industry-mandated directory tree. Python's
documentation describes modules and packages; PyPA explains packaging layouts; neither prescribes
our feature folder names. Sources:

- [Python modules and packages](https://docs.python.org/3/tutorial/modules.html#packages).
- [PyPA source layout](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/).
- [Microservice boundaries and tradeoffs](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/microservices).

## Failure modes

Renaming directories without reducing coupling; adding abstraction layers with no real consumer;
splitting services merely to reduce file count; creating circular imports; moving assets without
checking wheel contents; and silently changing architecture during an unrelated implementation.
