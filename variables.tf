variable "AZURE_SUBSCRIPTION_ID" {
  type = string
}

variable "AZURE_TENANT_ID" {
  type = string
}

variable "custom_domain_name" {
  type    = string
}

variable "domain_verified" {
  type = bool
  default = false
}

variable "project_prefix" {
  type = string
}