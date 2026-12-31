
variable "location" {
  type = string
}
variable "application_type" {
  type = string
}
variable "resource_type" {
  type = string
}
variable "resource_group" {
  type = string
}
variable "subnet_id" {
  type = string
}
variable "public_ip_id" {
  type = string
}
variable "admin_username" {
  type = string
}
variable "admin_ssh_public_key_path" {
  type = string
}
variable "admin_ssh_public_key" {
  type    = string
  default = ""
}
