+++
schema_version = 1
id = "infra.tofu-lock"
version = 1
title = "Review OpenTofu provider selections"
summary = "Regenerating a lockfile opportunistically can turn a narrow configuration edit into an unreviewed dependency change."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = []

[scope]
areas = ["tofu-lock"]

[provenance]
kind = "upstream"
source = "https://opentofu.org/docs/language/files/dependency-lock/"
+++

## Rule

Distinguish a compatibility constraint from the concrete provider selection in the root lockfile. Review provider upgrades independently; verify the pinned engine, provider version and checksums in the intended environment.

## Rationale

Regenerating a lockfile opportunistically can turn a narrow configuration edit into an unreviewed dependency change.

## Failure modes

Initialize a clean copy with the reviewed lockfile; investigate unexpected version or checksum changes rather than bypassing them.
