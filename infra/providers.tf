terraform {
  required_version = ">= 1.8.0"

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.14"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.6"
    }
  }

  # Remote state. Create the backend storage once, out-of-band, e.g.:
  #
  #   RG=tfstate-rg; LOC=westeurope; SA=forgetfstate$(openssl rand -hex 3)
  #   az group create -n $RG -l $LOC
  #   az storage account create -n $SA -g $RG -l $LOC --sku Standard_LRS
  #   az storage container create --account-name $SA -n tfstate
  #
  # Then override via `tofu init -backend-config=...` or a backend.hcl file.
  backend "azurerm" {
    resource_group_name  = "tfstate-rg"
    storage_account_name = "forgetfstate"
    container_name       = "tfstate"
    key                  = "azure-platform-forge.dev.tfstate"
    use_oidc             = true
  }
}

provider "azurerm" {
  features {
    resource_group {
      prevent_deletion_if_contains_resources = false
    }
  }
}
