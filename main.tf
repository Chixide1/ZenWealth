terraform {
  backend "azurerm" {}

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "4.55.0"
    }
  }
}

provider "azurerm" {
  features {}
  subscription_id = var.AZURE_SUBSCRIPTION_ID
  tenant_id = var.AZURE_TENANT_ID
  # auth: OIDC in GitHub Actions (ARM_USE_OIDC + ARM_CLIENT_ID), az CLI login locally
}


locals {
	project_name = "zenwealth"
    resource_prefix = "${var.project_prefix}-${local.project_name}"
    location = "uksouth"
    data_location = "UK"
}


resource "azurerm_resource_group" "rg" {
  location = local.location
  name     = local.project_name
}
