variable "cloudflare_api_token" {
  description = "A token of the API of Cloudflare with Zone:Edit and Zone:DNS:Edit of all the zones of the account, in terraform.tfvars, which git ignores"
  type        = string
  sensitive   = true
}

variable "cloudflare_account_id" {
  description = "The ID of the account of Cloudflare of the zone of the domain, in terraform.tfvars"
  type        = string
}

variable "aws_profile" {
  description = "A profile of AWS of the account, in terraform.tfvars, for the provider and the backend, or null for the credentials that the AWS CLI finds, as of AWS_PROFILE"
  type        = string
  default     = null
}

variable "runtime" {
  description = "The runtime of Python of the function, the one of \"generate lambda-zip --runtime\""
  type        = string
  default     = "python3.15"
}
