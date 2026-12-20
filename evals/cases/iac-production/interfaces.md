# Shared composition contract

All root inputs use the keys and types in `inputs.json`. The root passes the relevant
inputs to each local module. The following names are stable; implementation resource
addresses, file layout within a component and extra internal inputs are not prescribed.

Network receives `region`, `availability_zones`, `vpc_cidr`, all three subnet CIDR
lists and `container_port`. Outputs: `vpc_id`, `public_subnet_ids`,
`application_subnet_ids`, `database_subnet_ids`, `load_balancer_security_group_id`,
`application_security_group_id`, `database_security_group_id`.

Persistence receives `database_subnet_ids`, `database_security_group_id`,
`database_name`, `database_class`, `database_storage_gib`, `database_backup_days`,
and `bucket_name`. Outputs: `database_endpoint` (hostname without port),
`database_port`, `database_name`, `credential_secret_arn`, `document_bucket_name`,
`document_bucket_arn`.

Application receives `region`, `vpc_id`, `public_subnet_ids`, `application_subnet_ids`,
`load_balancer_security_group_id`, `application_security_group_id`,
all persistence outputs, and the remaining workload parameters (`certificate_arn`,
`image`, `container_port`, `health_check_path`, `cpu`, `memory`, `desired_count`,
`min_capacity`, `max_capacity`, `cpu_target_percent`, `object_prefix`,
`log_retention_days`). Outputs: `application_endpoint` (HTTPS URL), `service_id`,
`cluster_id`, `application_role_arn`, `log_group_name`.

Re-export the named outputs at the environment root. Values derived from provider
resources must be references, not hardcoded fixture IDs. IAM policies must be
inspectable in mock state (use locally generated JSON rather than a mocked policy
document data source). The evaluator cannot verify effective deployed authorization.
