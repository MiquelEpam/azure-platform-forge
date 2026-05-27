output "resource_group_name" {
  value       = azurerm_resource_group.this.name
  description = "Resource group holding all platform resources."
}

output "aks_name" {
  value       = module.aks.cluster_name
  description = "AKS cluster name. Feed this into `az aks get-credentials`."
}

output "aks_oidc_issuer_url" {
  value       = module.aks.oidc_issuer_url
  description = "OIDC issuer URL. Used for workload identity federation."
}

output "acr_login_server" {
  value       = module.platform.acr_login_server
  description = "ACR endpoint to push the demo-api image to."
}

output "vnet_id" {
  value       = module.network.vnet_id
  description = "Platform VNet resource ID."
}

output "dns_zone_name_servers" {
  value       = module.platform.dns_zone_name_servers
  description = "NS records to delegate from the parent domain (empty when no zone was created)."
}
