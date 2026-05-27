variable "project" {
  type        = string
  description = "Short project identifier used in resource names."
  default     = "forge"
}

variable "environment" {
  type        = string
  description = "Environment name (dev, prod, ...). Drives naming and sizing."
  default     = "dev"
}

variable "location" {
  type        = string
  description = "Azure region."
  default     = "westeurope"
}

variable "tags" {
  type        = map(string)
  description = "Tags applied to every resource."
  default = {
    project    = "azure-platform-forge"
    managed_by = "opentofu"
  }
}

variable "vnet_cidr" {
  type        = string
  description = "CIDR for the platform VNet."
  default     = "10.40.0.0/16"
}

variable "aks_subnet_cidr" {
  type        = string
  description = "CIDR for the AKS node subnet (Azure CNI overlay)."
  default     = "10.40.1.0/24"
}

variable "aks_kubernetes_version" {
  type        = string
  description = "AKS control plane version. See README versions.md."
  default     = "1.30"
}

variable "aks_system_node_count" {
  type    = number
  default = 2
}

variable "aks_system_vm_size" {
  type    = string
  default = "Standard_B2s"
}

variable "aks_spot_enabled" {
  type    = bool
  default = true
}

variable "aks_spot_vm_size" {
  type    = string
  default = "Standard_B2s"
}

variable "aks_spot_max_count" {
  type    = number
  default = 3
}

variable "enable_private_cluster" {
  type        = bool
  description = "If true, AKS API server is exposed only on the VNet."
  default     = false
}

variable "dns_zone_name" {
  type        = string
  description = "Optional public DNS zone to create (e.g. lab.example.com). Empty = skip."
  default     = ""
}
