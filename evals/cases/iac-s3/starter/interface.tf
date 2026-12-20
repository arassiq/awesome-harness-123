variable "bucket_name" {
  type = string
}

output "bucket_name" {
  value = aws_s3_bucket.documents.bucket
}

output "bucket_arn" {
  value = aws_s3_bucket.documents.arn
}

output "upload_policy" {
  value = data.aws_iam_policy_document.uploads.json
}
