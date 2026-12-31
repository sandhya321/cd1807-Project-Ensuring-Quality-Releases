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

The pipeline in `azure-pipelines.yaml` runs Terraform init, validate, and apply on a hosted Ubuntu agent. It packages the Linux-compatible FakeRestAPI implementation from `automatedtesting/jmeter/fakerestapi/linux`, then the `DeployFakeRestAPI` deployment job downloads that ZIP and deploys it to the Terraform App Service using the Azure Resource Manager service connection. The deployment job is associated with the Azure DevOps Environment `test-vm`. The App Service uses Python 3.11, disables remote Oryx builds for this standard-library WSGI app, has `WEBSITE_RUN_FROM_PACKAGE=0`, and runs on a billable Basic B1 plan; change the pipeline variable `azureWebAppName` if the App Service name derived from `application_type` changes.

The Linux implementation provides the FakeRestAPI v1 resource routes used by the Postman and JMeter suites. It uses seeded in-memory data, which resets when the app process restarts; the original .NET Framework 4.6.1 package remains in the repository but is excluded from the Linux deployment ZIP. This port keeps the demo API usable on the Linux App Service, but it does not provide durable database storage.

After deployment, Newman runs the Postman data-validation and regression collections against the App Service and publishes JUnit results. The Selenium stage runs on the Linux VM resource in the Azure DevOps Environment `test-vm`; it logs in to Sauce Demo, adds every inventory product, verifies the cart, and removes each product. The VM needs Google Chrome and Python virtual-environment support before the first run. Connect to the VM and install these prerequisites:

```sh
sudo apt-get update
curl -fsSLO https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb
sudo apt-get install -y python3-venv ./google-chrome-stable_current_amd64.deb
google-chrome --version
```

The pipeline uses Selenium Manager to obtain a compatible ChromeDriver, so the VM needs outbound internet access. It forces UTF-8 output, prefixes each line with an ISO 8601 UTC timestamp, validates the log encoding, writes it to `/home/testuser/selenium-logs/saucedemo-<BuildId>.log`, and publishes the log as the `SeleniumTestLog` artifact even if the test fails.

Terraform configures Azure Monitor Agent on the VM and creates a Log Analytics workspace, custom table, data collection endpoint, and Linux data collection rule for `/home/<vm_admin_username>/selenium-logs/*.log`. The table is `SeleniumTestLogs_CL`. The ISO 8601 prefix is required by the data collection rule to parse each log record. After a pipeline run, query the workspace:

```kusto
SeleniumTestLogs_CL
| where TimeGenerated > ago(1h)
| project TimeGenerated, Computer, FilePath, RawData
| order by TimeGenerated desc
```

Allow a few minutes for Azure Monitor Agent to ingest the file. The VM username used in the log path is the Terraform variable `vm_admin_username`; keep it aligned with the `seleniumLogDirectory` pipeline variable.

Terraform also creates the `quality-release-app-alerts` email action group and an enabled App Service metric alert. The alert checks the `Requests` total every minute over a five-minute window and notifies when it exceeds 100, a threshold intended to fire during JMeter load tests without alerting on ordinary single requests. Set the Azure DevOps pipeline secret variable `monitorAlertEmail` to the recipient address; the Terraform stage passes it as `TF_VAR_monitor_alert_email`.

Queue the pipeline with `runPerformanceTests` set to `true` to additionally run the JMeter stress and endurance suites against the deployed App Service; their HTML reports are published and each suite must stay at or below a 10% error rate.

When the test stages pass, ArchiveFiles creates ZIPs for `automatedtesting/selenium`, the Linux FakeRestAPI, and `automatedtesting/jmeter/test-suite` on a hosted Ubuntu agent and publishes the `QualityReleasePackages` artifact. The `test-vm` remains required for Selenium execution and log collection.

The pipeline leaves the Terraform-managed resources running; use `terraform destroy` when you intend to remove them. Create an Azure Resource Manager service connection named `myServiceConnection`, or change `azureServiceConnectionId` to its actual name. The pipeline uses the existing `Azuredevops` state group. The VM module currently uses the standard Ubuntu 22.04 image; create a custom image before changing it to a custom image ID. The SSH public key is passed to Terraform as a pipeline variable; never add the private key to the repository.
