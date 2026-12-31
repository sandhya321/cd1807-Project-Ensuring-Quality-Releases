output "default_hostname" {
  value = azurerm_linux_web_app.test.default_hostname
}

output "app_service_id" {
  value = azurerm_linux_web_app.test.id
}
