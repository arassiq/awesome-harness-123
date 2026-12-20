+++
schema_version = 1
id = "infra.ci-pinning"
version = 1
title = "Pin third-party CI actions to reviewed revisions"
summary = "A moving tag can change executable CI code without a repository diff."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "infra.tofu-lock" }]

[scope]
areas = ["ci-pinning"]

[provenance]
kind = "upstream"
source = "https://docs.github.com/en/actions/reference/security/secure-use"
+++

## Rule

For a privileged GitHub Actions workflow, use reviewed full commit SHAs for third-party actions. Keep the human-readable release in a comment and review updates deliberately.

## Rationale

A moving tag can change executable CI code without a repository diff.

## Examples

```text
uses: owner/action@<reviewed-full-commit-sha>  # release reviewed by maintainers
```

## Failure modes

Template, not a valid SHA. Check workflow files for moving references and confirm any pinned commit belongs to the intended upstream repository.
