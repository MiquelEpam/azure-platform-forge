variable "name_prefix" {
  type = string
}

variable "location" {
  type = string
}

variable "resource_group_name" {
  type = string
}

variable "subnet_id" {
  type = string
}

variable "kubernetes_version" {
  type = string
}

variable "system_node_count" {
  type    = number
  default = 2
}

variable "system_vm_size" {
  type    = string
  default = "Standard_B2s"
}

variable "spot_enabled" {
  type    = bool
  default = true
}

variable "spot_vm_size" {
  type    = string
  default = "Standard_B2s"
}

variable "spot_max_count" {
  type    = number
  default = 3
}

variable "enable_private_cluster" {
  type    = bool
  default = false
}

variable "log_analytics_workspace" {
  type        = string
  description = "Log Analytics workspace ID for the monitoring addon."
}

variable "acr_id" {
  type        = string
  description = "ACR resource ID to attach AcrPull role on."
}

variable "tags" {
  type    = map(string)
  default = {}
}
