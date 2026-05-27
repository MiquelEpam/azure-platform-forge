output "acr_id" {
  value = azurerm_container_registry.this.id
}

output "acr_login_server" {
  value = azurerm_container_registry.this.login_server
}

output "log_analytics_workspace_id" {
  value = azurerm_log_analytics_workspace.this.id
}

output "dns_zone_name_servers" {
  value       = try(azurerm_dns_zone.this[0].name_servers, [])
  description = "NS records for the created DNS zone; empty when no zone was requested."
}
