# Ensuring Quality Releases
This repository contains the project files for the **Ensuring Quality Releases** course.

## Terraform development environment

1. Sign in to Azure CLI and select the subscription for the Cloud Lab:

   ```sh
   az login
   az account set --subscription "<subscription-id>"
   ```

2. This configuration uses the Azure CLI login, so the service-principal application ID and secret are not needed. Generate an SSH key if you do not already have one, then set the public key path and your public IPv4 CIDR (`/32`) in `terraform/environments/test/terraform.tfvars`. Do not put private keys, client secrets, or storage keys in the repository.

   ```sh
   ssh-keygen -t rsa -b 4096
   ```

3. Create the remote-state storage account in the existing `Azuredevops` resource group. The script does not create a resource group:

   ```sh
   cd terraform/environments/test
   bash ./configure-tfstate-storage-account.sh
   ```

   The script reports the backend resource group, storage account, and container. Set `ARM_ACCESS_KEY` in your shell using the storage account key from Azure CLI, then initialize with the reported values:

   ```sh
   export ARM_ACCESS_KEY="$(az storage account keys list \
     --resource-group Azuredevops \
     --account-name "<storage-account-name>" \
     --query '[0].value' --output tsv)"
   terraform init \
     -backend-config="resource_group_name=Azuredevops" \
     -backend-config="storage_account_name=<storage-account-name>" \
     -backend-config="container_name=tfstate" \
     -backend-config="key=test.terraform.tfstate"
   ```

4. For the Dev deployment, `terraform.tfvars` targets the existing `Azuredevops` resource group. Terraform reads this group but does not create or destroy it. Make the App Service name globally unique by changing `application_type` as needed. Review the plan before applying:

   ```sh
   terraform plan
   terraform apply
   ```

   Terraform outputs the App Service URL and VM public IP. SSH access is key-based and restricted by `vm_admin_source_address_prefix`.

5. After verifying the resources, destroy the Terraform-managed test resources:

   ```sh
   terraform destroy
   ```

   This removes the Terraform-managed deployment resources but leaves the existing `Azuredevops` resource group and its pre-existing state-storage account and other resources intact. Note that the course CI/CD prerequisite calls for an empty deployment resource group; using `Azuredevops` for both state and deployment does not satisfy that prerequisite.

The initial Azure Pipeline in `azure-pipelines.yaml` runs Terraform init, validate, and apply on a hosted Ubuntu agent, then archives and publishes the FakeRestAPI package. It leaves the Terraform-managed resources running; use `terraform destroy` when you intend to remove them. Create an Azure Resource Manager service connection named `myServiceConnection`, or change `azureServiceConnectionId` to its actual name. The pipeline uses the existing `Azuredevops` state group. After Terraform creates the VM, create the Azure DevOps Environment `test-vm` and register the Linux VM resource. The FakeRestAPI targets .NET Framework 4.6.1, while the Terraform App Service is Linux, so the package is not deployed until the application or App Service runtime is made compatible. The SSH public key is passed to Terraform as a pipeline variable; never add the private key to the repository.
