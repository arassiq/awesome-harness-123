# Project structure: modular package, not microservices

Status: Layout proposal for discussion; no source moves authorized or performed. The user requested
the general guidance be recorded as the advisory norm `architecture.project_structure`.

## What the current repository actually is

One Python distribution (`awesome-harness-123`) exposes one `harness` CLI from a `src/` package.
Its 18 Python files total roughly 3,250 lines at inspection. There are no independently deployed
harness microservices. Invoking OpenCode as a subprocess and using test-service containers does
not make every Python module an independent service.

The outer packaging layout is already conventional. The flat *module directory* under
`src/awesome_harness/` is distinct from PyPA's repository-level “flat layout”. It is not inherently
wrong or a performance problem. File count alone does not justify a refactor.

## Actual pressure points

- `coordination.py` is about 680 lines and combines SQLite persistence, contracts, task lifecycle,
  OpenCode command construction, observation ingestion, and verification/JUnit handling.
- OpenCode-specific behavior is distributed between coordinator launch, `runtime.py`, `usage.py`,
  and `runtime_observation.py`.
- Installation has several cohesive related modules: bootstrap, managed projections, local-install
  tracking, and bundled assets.
- CLI handlers and future API/UI callers need the same application operations. Folder organization
  should clarify that boundary rather than move lifecycle logic into each interface.

Line counts are observations, not proposed cutoffs. `norms.py` is also substantial but remains a
cohesive feature; it need not be fragmented merely to make files shorter.

## Proposed organization

Awesome Harness is the parent product. Coordination is one feature of that product, alongside
initialization, policy/configuration projection, compaction, norms, and evaluations. The proposed
packages stay under `awesome_harness`; this is not a coordination-only application restructure.
Preserve shared assets, packaging, policy/runtime separation, and existing commands. Any later
frontend or deployment component remains part of the same parent product unless separately reviewed.

Keep a modular monolith: one installable Python application with capability-oriented packages.
An illustrative target is:

```text
src/awesome_harness/
    cli.py
    config.py
    validate.py
    compaction.py
    norms.py
    installation/
        bootstrap.py
        managed.py
        local_install.py
        assets.py
    coordination/
        service.py
        store.py
        contracts.py
        reports.py
        verification.py
    adapters/
        opencode.py
        git.py
        compose.py
```

This omits package `__init__.py` files for brevity. It is not a request to create every file now.
Start with proven groupings; extract coordinator storage/contracts/verification only in small
reviewable steps. Avoid a generic catch-all `core/`, `services/`, or `utils/` package.

The application operations orchestrate lifecycle and use adapters for external operations. Runtime
adapters should not import CLI argument parsing or own task acceptance. Stable public re-exports
can preserve existing imports during migration. Only introduce adapter protocols or dependency
injection where an actual alternate implementation or test boundary calls for them.

## Future components

When a frontend exists, place its own language tooling under a root `frontend/` (or a deliberately
chosen equivalent). Add an API adapter around existing application operations if needed; a UI
does not require splitting the Python backend into services. Deployment/IaC belongs under a clear
root `infra/` once there are real deployment definitions. Do not create speculative empty trees.

“Copilot” needs clarification before assigning a location: a provider/runtime integration belongs
with adapters; a separate UI/product could be a different component. Its name alone is insufficient
to determine architecture. New tools should not duplicate coordinator state or lifecycle rules.

Group tests by capability when navigation warrants it, preserving E2E coverage through the public
CLI. Existing cross-test imports (`test_coordination_e2e.call`) need a deliberate shared test helper
before moving tests. Directory grouping does not replace clear test contracts.

## Migration and verification

1. Checkpoint the tested behavior before reorganizing files.
2. Move one cohesive group, update imports, and keep public entry points stable.
3. Do not mix functional changes with broad mechanical moves.
4. Exercise the relevant CLI E2E first, then lint, types, full tests, and harness validation.
5. Build/install a wheel in a disposable environment and verify the CLI plus bundled scaffold and
   norms; source-checkout tests alone can miss packaging/resource regressions.
6. Review imports for circular dependencies and duplicated operations before proceeding.

The current changes add documentation and a portable norm, not this reorganization. The pending
observability/event-contract discussion remains separate from directory moves.

## Evidence versus our judgment

[Python's package documentation](https://docs.python.org/3/tutorial/modules.html#packages) supports
hierarchical organization. [PyPA](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/)
explains the source/import packaging distinction. [Microsoft's architecture guidance](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/microservices)
describes independent service boundaries and operational tradeoffs. These sources do not mandate
our folder names or prove one universal layout. Capability-based packages and deferred service
splitting are our recommendation based on this repository's actual responsibilities.
