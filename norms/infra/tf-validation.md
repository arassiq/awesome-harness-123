+++
schema_version = 1
id = "infra.tf-validation"
version = 1
title = "Reject invalid module inputs before provisioning"
summary = "An invalid value otherwise fails later in a provider call, or creates an unintended configuration."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "infra.tf-module" }]

[scope]
areas = ["tf-validation"]

[provenance]
kind = "upstream"
source = "https://developer.hashicorp.com/terraform/language/expressions/custom-conditions"
+++

## Rule

Encode a module's known input constraints in its public contract. Use variable validation for input-only checks; don't invent infrastructure thresholds that the workload hasn't justified.

## Rationale

An invalid value otherwise fails later in a provider call, or creates an unintended configuration.

## Examples

```hcl
variable "replicas" {
  type = number
  validation {
    condition     = var.replicas >= 1 && floor(var.replicas) == var.replicas
    error_message = "This always-on service requires a positive integer."
  }
}
```

## Failure modes

For this always-on module, test zero, a fractional value and one. Do not reuse this restriction for a workload intended to scale to zero.
