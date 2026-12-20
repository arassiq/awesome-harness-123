resource "terraform_data" "example" {
  input = "fixture"
}

output "example" {
  value = terraform_data.example.output
}
