variable "name_prefix" {
  type = string
}

variable "location" {
  type = string
}

variable "resource_group_name" {
  type = string
}

variable "dns_zone_name" {
  type    = string
  default = ""
}

variable "tags" {
  type    = map(string)
  default = {}
}
