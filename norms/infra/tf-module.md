+++
schema_version = 1
id = "infra.tf-module"
version = 1
title = "Pass infrastructure dependencies explicitly"
summary = "A convenient module can acquire ownership of resources its caller already manages."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = []

[scope]
areas = ["tf-module"]

[provenance]
kind = "upstream"
source = "https://developer.hashicorp.com/terraform/language/modules/develop/composition"
+++

## Rule

Compose modules at the calling boundary. Pass an existing dependency such as a subnet ID into a workload module instead of making the module create or discover an entire environment implicitly.

## Rationale

A convenient module can acquire ownership of resources its caller already manages.

## Failure modes

Exercise the module against an existing network fixture; verify the plan contains workload changes but no replacement network.
