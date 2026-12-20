+++
schema_version = 1
id = "infra.tf-move"
version = 1
title = "Rename a Terraform resource address"
summary = "Changing a configuration label alone can look like deleting one resource and creating another. A moved block preserves the address association, not every provider attribute."
status = "draft"
priority = "advisory"
delivery = "on_demand"
relations = [{ type = "example_of", target = "infra.tf-plan" }]

[scope]
areas = ["tf-move"]

[provenance]
kind = "upstream"
source = "https://developer.hashicorp.com/terraform/language/modules/develop/refactoring"
+++

## Rule

When renaming a resource in a compatible Terraform configuration, declare the old-to-new address and rename the resource block. Inspect the actual plan for other replacement causes.

## Rationale

Changing a configuration label alone can look like deleting one resource and creating another. A moved block preserves the address association, not every provider attribute.

## Examples

```hcl
moved {
  from = aws_s3_bucket.logs
  to   = aws_s3_bucket.audit_logs
}
```

## Failure modes

Plan against a disposable state containing the old address. Require the expected move and no unexpected destroy/create.
