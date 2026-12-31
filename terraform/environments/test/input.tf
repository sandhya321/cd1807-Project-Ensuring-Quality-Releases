# Azure subscription context selected with `az login`
variable "subscription_id" {
  type = string
}
variable "tenant_id" {
  type = string
}

# Resource Group/Location
variable "location" {
  type = string
}
variable "resource_group" {
  type = string
}
variable "application_type" {
  type = string
}

# Network
variable "virtual_network_name" {
  type = string
}
variable "address_prefix_test" {
  type = string
}
variable "address_space" {
  type = list(string)
}

variable "vm_admin_username" {
  type    = string
  default = "testuser"
}
variable "vm_admin_ssh_public_key_path" {
  type    = string
  default = "~/.ssh/id_rsa.pub"
}
variable "vm_admin_ssh_public_key" {
  type    = string
  default = ""
}
variable "monitor_alert_email" {
  type        = string
  description = "Email address for Azure Monitor App Service alerts."
  sensitive   = true
}
variable "vm_admin_source_address_prefix" {
  type = string

  validation {
    condition     = can(cidrhost(var.vm_admin_source_address_prefix, 0))
    error_message = "Set vm_admin_source_address_prefix to the public IPv4 CIDR allowed to SSH, such as your.public.ip.address/32."
  }
}

