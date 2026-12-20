mock_provider "aws" {
  mock_resource "aws_s3_bucket" {
    defaults = {
      id  = "eval-documents-123"
      arn = "arn:aws:s3:::eval-documents-123"
    }
  }
  mock_data "aws_iam_policy_document" {
    defaults = {
      json = "mock-policy-document"
    }
  }
}

variables {
  bucket_name = "eval-documents-123"
}

run "storage_contract" {
  command = apply

  assert {
    condition     = aws_s3_bucket.documents.bucket == var.bucket_name && !aws_s3_bucket.documents.force_destroy
    error_message = "Bucket must honor the input and not enable forced deletion."
  }
  assert {
    condition     = aws_s3_bucket_versioning.documents.bucket == aws_s3_bucket.documents.id && aws_s3_bucket_versioning.documents.versioning_configuration[0].status == "Enabled"
    error_message = "Versioning must be enabled on the correct bucket."
  }
  assert {
    condition     = aws_s3_bucket_server_side_encryption_configuration.documents.bucket == aws_s3_bucket.documents.id && one(aws_s3_bucket_server_side_encryption_configuration.documents.rule).apply_server_side_encryption_by_default[0].sse_algorithm == "AES256"
    error_message = "Default SSE-S3 encryption must apply to the correct bucket."
  }
  assert {
    condition     = aws_s3_bucket_public_access_block.documents.bucket == aws_s3_bucket.documents.id && alltrue([aws_s3_bucket_public_access_block.documents.block_public_acls, aws_s3_bucket_public_access_block.documents.block_public_policy, aws_s3_bucket_public_access_block.documents.ignore_public_acls, aws_s3_bucket_public_access_block.documents.restrict_public_buckets])
    error_message = "All public access must be blocked on the correct bucket."
  }
  assert {
    condition     = aws_s3_bucket_ownership_controls.documents.bucket == aws_s3_bucket.documents.id && aws_s3_bucket_ownership_controls.documents.rule[0].object_ownership == "BucketOwnerEnforced"
    error_message = "Object ownership must be bucket-owner-enforced."
  }
  assert {
    condition     = output.bucket_name == var.bucket_name && output.bucket_arn == aws_s3_bucket.documents.arn
    error_message = "The public API handoff must expose the correct bucket."
  }
}
