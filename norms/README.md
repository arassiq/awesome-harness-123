# Coding norms

This directory contains proposed runtime-neutral coding norms. Read
`docs/specs/norm-library.md` before authoring or promoting a norm.

The domain cards, including the three revised backend Python entries, are draft guidance.
The domain indexes list the exact area selectors; selection does not infer installed packages.
In an initialized repository use `harness norms resolve . --area s3-list --include-drafts`.
Add `--include-on-demand` to include the corresponding optional recipe.
`architecture.project_structure` is active,
advisory guidance added at the user's request, scoped to design/scaffolding/refactoring tasks.
Adding it does not activate other drafts or mandate a particular source-tree reorganization.

Author one independently applicable rule per norm. Keep the rule and rationale together, but place
long examples in separate `on_demand` norms linked with `example_of`. Directory hierarchy is for
humans and indexing; it does not imply that every ancestor, sibling, or related node is ingested.
