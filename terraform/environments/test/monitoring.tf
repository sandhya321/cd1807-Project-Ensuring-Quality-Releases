locals {
  selenium_log_table_name  = "SeleniumTestLogs_CL"
  selenium_log_stream      = "Custom-SeleniumTextLog"
  selenium_log_destination = "selenium-log-analytics"
}

resource "azurerm_log_analytics_workspace" "selenium" {
  name                = "${var.application_type}-logs"
  location            = var.location
  resource_group_name = data.azurerm_resource_group.deployment.name
  sku                 = "PerGB2018"
  retention_in_days   = 30
}

resource "azurerm_resource_group_template_deployment" "selenium_log_table" {
  name                = "${var.application_type}-selenium-table"
  resource_group_name = data.azurerm_resource_group.deployment.name
  deployment_mode     = "Incremental"

  template_content = jsonencode({
    "$schema"      = "https://schema.management.azure.com/schemas/2019-04-01/deploymentTemplate.json#"
    contentVersion = "1.0.0.0"
    parameters = {
      workspaceName = { type = "string" }
      tableName     = { type = "string" }
    }
    resources = [{
      type       = "Microsoft.OperationalInsights/workspaces/tables"
      apiVersion = "2022-10-01"
      name       = "[format('{0}/{1}', parameters('workspaceName'), parameters('tableName'))]"
      properties = {
        schema = {
          name = "[parameters('tableName')]"
          columns = [
            { name = "TimeGenerated", type = "dateTime" },
            { name = "RawData", type = "string" },
            { name = "Computer", type = "string" },
            { name = "FilePath", type = "string" }
          ]
        }
        retentionInDays = 30
      }
    }]
  })

  parameters_content = jsonencode({
    workspaceName = { value = azurerm_log_analytics_workspace.selenium.name }
    tableName     = { value = local.selenium_log_table_name }
  })
}

resource "azurerm_monitor_data_collection_endpoint" "selenium" {
  name                = "${var.application_type}-selenium-dce"
  resource_group_name = data.azurerm_resource_group.deployment.name
  location            = var.location
}

resource "azurerm_monitor_data_collection_rule" "selenium" {
  name                        = "${var.application_type}-selenium-dcr"
  resource_group_name         = data.azurerm_resource_group.deployment.name
  location                    = var.location
  data_collection_endpoint_id = azurerm_monitor_data_collection_endpoint.selenium.id
  kind                        = "Linux"
  description                 = "Collect Selenium UI test logs from the DevOps Linux VM."

  destinations {
    log_analytics {
      name                  = local.selenium_log_destination
      workspace_resource_id = azurerm_log_analytics_workspace.selenium.id
    }
  }

  data_flow {
    streams       = [local.selenium_log_stream]
    destinations  = [local.selenium_log_destination]
    output_stream = "Custom-${local.selenium_log_table_name}"
    transform_kql = "source"
  }

  data_sources {
    log_file {
      name          = "selenium-ui-test-log"
      file_patterns = ["/home/${var.vm_admin_username}/selenium-logs/*.log"]
      format        = "text"
      streams       = [local.selenium_log_stream]

      settings {
        text {
          record_start_timestamp_format = "ISO 8601"
        }
      }
    }
  }

  stream_declaration {
    stream_name = local.selenium_log_stream

    column {
      name = "TimeGenerated"
      type = "datetime"
    }

    column {
      name = "RawData"
      type = "string"
    }

    column {
      name = "Computer"
      type = "string"
    }

    column {
      name = "FilePath"
      type = "string"
    }
  }

  depends_on = [azurerm_resource_group_template_deployment.selenium_log_table]
}

resource "azurerm_monitor_data_collection_rule_association" "selenium" {
  name                    = "${var.application_type}-selenium-dcr"
  target_resource_id      = module.vm.vm_id
  data_collection_rule_id = azurerm_monitor_data_collection_rule.selenium.id

  depends_on = [module.vm]
}

resource "azurerm_monitor_action_group" "app_service" {
  name                = "${var.application_type}-app-alerts"
  resource_group_name = data.azurerm_resource_group.deployment.name
  short_name          = "qltyapp"
  location            = "global"

  email_receiver {
    name                    = "project-owner"
    email_address           = var.monitor_alert_email
    use_common_alert_schema = true
  }
}

resource "azurerm_monitor_metric_alert" "app_service_requests" {
  name                = "${var.application_type}-app-requests"
  resource_group_name = data.azurerm_resource_group.deployment.name
  scopes              = [module.appservice.app_service_id]
  description         = "Notify when App Service request volume exceeds 100 in five minutes."
  severity            = 3
  enabled             = true
  frequency           = "PT1M"
  window_size         = "PT5M"
  auto_mitigate       = true

  criteria {
    metric_namespace = "Microsoft.Web/sites"
    metric_name      = "Requests"
    aggregation      = "Total"
    operator         = "GreaterThan"
    threshold        = 100
  }

  action {
    action_group_id = azurerm_monitor_action_group.app_service.id
  }
}
