# Reuse the existing Azuredevops resource group; Terraform will not manage its lifecycle.
subscription_id = "0c7436df-9359-4a04-b572-96ab6d89334c"
tenant_id       = "f958e84a-92b8-439f-a62d-4f45996b6d07"

location         = "East US"
resource_group   = "Azuredevops"
application_type = "quality-release"

virtual_network_name = "quality-release-vnet"
address_space        = ["10.5.0.0/16"]
address_prefix_test  = "10.5.1.0/24"

vm_admin_username              = "testuser"
vm_admin_ssh_public_key_path   = "~/.ssh/id_rsa.pub"
vm_admin_source_address_prefix = "47.185.226.157/32"
