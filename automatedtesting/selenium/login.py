# #!/usr/bin/env python
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def login(user, password):
    print("Starting the browser...")
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    driver = webdriver.Chrome(options=options)

    try:
        print("Browser started successfully. Navigating to the demo page.")
        driver.get("https://www.saucedemo.com/")

        driver.find_element(By.ID, "user-name").send_keys(user)
        driver.find_element(By.ID, "password").send_keys(password)
        driver.find_element(By.ID, "login-button").click()

        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CLASS_NAME, "inventory_item"))
        )
        assert "inventory" in driver.current_url
        print("PASS: login")

        driver.find_element(By.CLASS_NAME, "inventory_item").click()
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CLASS_NAME, "inventory_details"))
        )
        driver.find_element(By.NAME, "add-to-cart").click()
        driver.find_element(By.CLASS_NAME, "shopping_cart_link").click()
        assert driver.find_elements(By.CLASS_NAME, "cart_item")
        print("PASS: add item to cart")

        driver.find_element(By.NAME, "remove").click()
        assert not driver.find_elements(By.CLASS_NAME, "cart_item")
        print("PASS: remove item from cart")

        driver.find_element(By.ID, "react-burger-menu-btn").click()
        WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, "logout_sidebar_link"))
        ).click()
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "login-button"))
        )
        print("PASS: logout")
    finally:
        driver.quit()


if __name__ == "__main__":
    login("standard_user", "secret_sauce")