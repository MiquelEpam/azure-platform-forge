locals {
  name_prefix = "${var.project}-${var.environment}"
  tags = merge(var.tags, {
    environment = var.environment
  })
}

resource "azurerm_resource_group" "this" {
  name     = "${local.name_prefix}-rg"
  location = var.location
  tags     = local.tags
}

module "network" {
  source = "./modules/network"

  name_prefix         = local.name_prefix
  location            = var.location
  resource_group_name = azurerm_resource_group.this.name
  vnet_cidr           = var.vnet_cidr
  aks_subnet_cidr     = var.aks_subnet_cidr
  tags                = local.tags
}

module "platform" {
  source = "./modules/platform"

  name_prefix         = local.name_prefix
  location            = var.location
  resource_group_name = azurerm_resource_group.this.name
  dns_zone_name       = var.dns_zone_name
  tags                = local.tags
}

module "aks" {
  source = "./modules/aks"

  name_prefix             = local.name_prefix
  location                = var.location
  resource_group_name     = azurerm_resource_group.this.name
  subnet_id               = module.network.aks_subnet_id
  kubernetes_version      = var.aks_kubernetes_version
  system_node_count       = var.aks_system_node_count
  system_vm_size          = var.aks_system_vm_size
  spot_enabled            = var.aks_spot_enabled
  spot_vm_size            = var.aks_spot_vm_size
  spot_max_count          = var.aks_spot_max_count
  enable_private_cluster  = var.enable_private_cluster
  log_analytics_workspace = module.platform.log_analytics_workspace_id
  acr_id                  = module.platform.acr_id
  tags                    = local.tags
}
