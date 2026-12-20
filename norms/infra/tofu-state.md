+++
schema_version = 1
id = "infra.tofu-state"
version = 2
title = "Protect OpenTofu state artifacts"
summary = "A redacted CLI display can coexist with retrievable values in state."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = []

[scope]
areas = ["tofu-state"]

[provenance]
kind = "upstream"
source = "https://opentofu.org/docs/language/state/sensitive-data/"
+++

## Rule

Use the project's OpenTofu version and protect plan/state artifacts and backups. Marking a value sensitive changes presentation; it does not establish that its stored value is absent. Do not attach raw state to worker reports.

## Rationale

A redacted CLI display can coexist with retrievable values in state.

## Examples

A database password may display as `(sensitive value)` in a plan while the saved artifact still needs restricted storage and access. Test report redaction with a synthetic sentinel, not a real password.

## Failure modes

Use a synthetic sentinel in a disposable fixture to audit report outputs and state access separately; never inspect production secrets for a test.
