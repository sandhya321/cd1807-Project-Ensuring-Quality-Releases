# #!/usr/bin/env python
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def login(user, password):
    print(f"Attempting login for user: {user}")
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
        print(f"Login succeeded for user: {user}")
        print("PASS: login")

        inventory = driver.find_elements(By.CLASS_NAME, "inventory_item")
        assert inventory, "Expected at least one inventory item"
        expected_count = len(inventory)
        product_names = [
            item.find_element(By.CLASS_NAME, "inventory_item_name").text
            for item in inventory
        ]
        assert len(set(product_names)) == expected_count, "Expected unique product names"
        for index in range(expected_count):
            item = driver.find_elements(By.CLASS_NAME, "inventory_item")[index]
            item.find_element(By.CSS_SELECTOR, "button.btn_inventory").click()
            WebDriverWait(driver, 10).until(
                EC.text_to_be_present_in_element(
                    (By.CLASS_NAME, "shopping_cart_badge"), str(index + 1)
                )
            )
            print(f"Added to cart: {product_names[index]}")

        driver.find_element(By.CLASS_NAME, "shopping_cart_link").click()
        WebDriverWait(driver, 10).until(
            lambda current_driver: len(
                current_driver.find_elements(By.CLASS_NAME, "cart_item")
            )
            == expected_count
        )
        cart_items = driver.find_elements(By.CLASS_NAME, "cart_item")
        cart_names = [
            item.find_element(By.CLASS_NAME, "inventory_item_name").text
            for item in cart_items
        ]
        assert set(cart_names) == set(product_names), "Cart contents do not match added products"
        print(f"PASS: all {expected_count} products added to cart")

        removed_items = []
        while cart_items := driver.find_elements(By.CLASS_NAME, "cart_item"):
            remaining_count = len(cart_items)
            item = cart_items[0]
            removed_name = item.find_element(
                By.CLASS_NAME, "inventory_item_name"
            ).text
            item.find_element(By.CSS_SELECTOR, "button.cart_button").click()
            WebDriverWait(driver, 10).until(
                lambda current_driver: len(
                    current_driver.find_elements(By.CLASS_NAME, "cart_item")
                )
                < remaining_count
            )
            removed_items.append(removed_name)
            print(f"Removed from cart: {removed_name}")
        assert set(removed_items) == set(product_names), "Removed products do not match added products"
        print(f"PASS: all {expected_count} products removed from cart")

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