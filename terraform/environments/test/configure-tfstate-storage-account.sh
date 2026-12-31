#!/bin/bash
set -euo pipefail

RESOURCE_GROUP_NAME="Azuredevops"
STORAGE_ACCOUNT_NAME="tfstate$RANDOM$RANDOM"
CONTAINER_NAME="tfstate"

az storage account create \
  --resource-group "$RESOURCE_GROUP_NAME" \
  --name "$STORAGE_ACCOUNT_NAME" \
  --sku Standard_LRS \
  --encryption-services blob \
  --output none

ACCOUNT_KEY="$(az storage account keys list \
  --resource-group "$RESOURCE_GROUP_NAME" \
  --account-name "$STORAGE_ACCOUNT_NAME" \
  --query '[0].value' \
  --output tsv)"

az storage container create \
  --name "$CONTAINER_NAME" \
  --account-name "$STORAGE_ACCOUNT_NAME" \
  --account-key "$ACCOUNT_KEY" \
  --output none

echo "State resource group: $RESOURCE_GROUP_NAME"
echo "State storage account: $STORAGE_ACCOUNT_NAME"
echo "State container: $CONTAINER_NAME"
echo "Use these values for Terraform backend configuration. The existing Azuredevops resource group is not managed by the test Terraform configuration."
echo "Set ARM_ACCESS_KEY in your shell using the account key from Azure CLI; do not add it to source control."

