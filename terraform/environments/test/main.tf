provider "azurerm" {
  subscription_id = var.subscription_id
  tenant_id       = var.tenant_id
  features {}
}
terraform {
  backend "azurerm" {}
}
data "azurerm_resource_group" "deployment" {
  name = var.resource_group
}
module "network" {
  source               = "../../modules/network"
  address_space        = var.address_space
  location             = var.location
  virtual_network_name = var.virtual_network_name
  application_type     = var.application_type
  resource_type        = "NET"
  resource_group       = data.azurerm_resource_group.deployment.name
  address_prefix_test  = var.address_prefix_test
}

module "nsg-test" {
  source                      = "../../modules/networksecuritygroup"
  location                    = var.location
  application_type            = var.application_type
  resource_type               = "NSG"
  resource_group              = data.azurerm_resource_group.deployment.name
  subnet_id                   = module.network.subnet_id_test
  address_prefix_test         = var.address_prefix_test
  admin_source_address_prefix = var.vm_admin_source_address_prefix
}
module "appservice" {
  source           = "../../modules/appservice"
  location         = var.location
  application_type = var.application_type
  resource_type    = "AppService"
  resource_group   = data.azurerm_resource_group.deployment.name
}
module "publicip" {
  source           = "../../modules/publicip"
  location         = var.location
  application_type = var.application_type
  resource_type    = "publicip"
  resource_group   = data.azurerm_resource_group.deployment.name
}

module "vm" {
  source                    = "../../modules/vm"
  location                  = var.location
  application_type          = var.application_type
  resource_type             = "vm"
  resource_group            = data.azurerm_resource_group.deployment.name
  subnet_id                 = module.network.subnet_id_test
  public_ip_id              = module.publicip.public_ip_address_id
  admin_username            = var.vm_admin_username
  admin_ssh_public_key_path = var.vm_admin_ssh_public_key_path
  admin_ssh_public_key      = var.vm_admin_ssh_public_key
}

output "app_service_url" {
  value = "https://${module.appservice.default_hostname}"
}

output "vm_public_ip" {
  value = module.publicip.public_ip_address
}