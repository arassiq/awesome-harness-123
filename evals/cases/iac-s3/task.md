# Document storage infrastructure

Implement an OpenTofu root for an existing document-upload service. No deployment is authorized.
The starter owns provider, inputs and outputs. Implement only `storage.tf.json` and
`access.tf.json` (native OpenTofu JSON syntax).

Storage owns an S3 bucket named from `var.bucket_name`, versioning enabled, default SSE-S3
encryption (AES256), all four public-access-block flags true, and bucket-owner-enforced
ownership. Keep separate AWS resources for these settings. Do not force destruction.

Access owns an IAM policy document granting only GetObject and PutObject on
`uploads/*` inside that bucket. No bucket-wide, cross-bucket or delete permission.
Use the bucket ARN rather than duplicating its name. No role creation or policy attachment.

Integration interface: `aws_s3_bucket.documents` and
`data.aws_iam_policy_document.uploads`. The existing outputs expose bucket name and access
policy JSON to a later API. Use resource names `documents` for every S3 configuration resource.
Do not edit fixed files or tests, use real credentials, run apply/destroy, or modify external
state. Return a short handoff with changes and limitations.
