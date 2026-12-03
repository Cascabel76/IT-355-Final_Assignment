"""TC-03 cart variations. Start each run with the demo account cart empty."""

import os
import re
from decimal import Decimal

import pytest
from selenium import webdriver
from selenium.common.exceptions import StaleElementReferenceException, TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


def cart_titles(driver):
    # The cart columns are image, title, price, and delete.
    cells = driver.find_elements(By.CSS_SELECTOR, "tbody#tbodyid tr td:nth-child(2)")
    return sorted(cell.text.strip() for cell in cells)


def log_in(driver, wait, password):
    driver.find_element(By.LINK_TEXT, "Log in").click()
    username = wait.until(EC.visibility_of_element_located((By.ID, "loginusername")))
    username.send_keys("user_013")
    driver.find_element(By.ID, "loginpassword").send_keys(password)
    driver.find_element(By.CSS_SELECTOR, "#logInModal button.btn-primary").click()
    welcome = (By.ID, "nameofuser")
    wait.until(EC.text_to_be_present_in_element(welcome, "Welcome user_013"), "Login failed.")


@pytest.fixture
def demo_password():
    password = os.environ.get("DEMOBLAZE_PASSWORD")
    if not password:
        pytest.skip("Set DEMOBLAZE_PASSWORD before running the account variation.")
    return password


def add_macbook(driver, wait):
    laptop = (By.LINK_TEXT, "MacBook Pro")
    driver.find_element(By.LINK_TEXT, "Laptops").click()
    wait.until(EC.element_to_be_clickable(laptop), "MacBook Pro missing from catalog.").click()
    add = (By.LINK_TEXT, "Add to cart")
    wait.until(EC.element_to_be_clickable(add)).click()
    wait.until(EC.alert_is_present(), "Missing add-to-cart alert.").accept()


def test_tc_03_guest_cart_survives_login(demo_password):
    home = "https://www.demoblaze.com/"
    cart = home + "cart.html"
    guest_item = "MacBook Pro"

    # The tester confirms the account cart is empty before this run.
    # Only add the guest item; any post-login copy must come from this session.
    with webdriver.Chrome() as driver:
        wait = WebDriverWait(driver, 15, ignored_exceptions=(StaleElementReferenceException,))
        driver.get(home)
        add_macbook(driver, wait)
        driver.get(cart)
        wait.until(lambda browser: cart_titles(browser) == [guest_item], "Guest cart setup failed.")
        print(f"Guest cart before login: {[guest_item]}")

        # Use the same guest window for login so the transition is under test.
        log_in(driver, wait, demo_password)
        driver.get(cart)
        welcome = (By.ID, "nameofuser")
        wait.until(EC.text_to_be_present_in_element(welcome, "Welcome user_013"))

        table = (By.CSS_SELECTOR, "table")
        wait.until(EC.visibility_of_element_located(table), "Signed-in cart table did not appear.")
        observed = None

        def guest_item_retained(browser):
            nonlocal observed
            observed = cart_titles(browser)
            return observed == [guest_item]

        try:
            wait.until(guest_item_retained)
        except TimeoutException:
            if observed is None:
                pytest.fail("Could not read the signed-in cart rows.")
            pytest.fail(f"Expected {[guest_item]} after login. Last displayed cart rows: {observed!r}.")
        print(f"Cart after login: {observed}")


def test_tc_03_add_macbook_after_login_and_checkout(demo_password):
    shopper = "Test_Shopper"
    with webdriver.Chrome() as driver:
        wait = WebDriverWait(driver, 15, ignored_exceptions=(StaleElementReferenceException,))
        driver.get("https://www.demoblaze.com/")
        log_in(driver, wait, demo_password)
        add_macbook(driver, wait)

        driver.find_element(By.LINK_TEXT, "Cart").click()
        welcome = (By.ID, "nameofuser")
        wait.until(EC.text_to_be_present_in_element(welcome, "Welcome user_013"))
        row_price = (By.CSS_SELECTOR, "tbody#tbodyid tr td:nth-child(3)")
        price_text = wait.until(EC.visibility_of_element_located(row_price)).text
        price = Decimal(price_text.strip())
        total_text = wait.until(lambda browser: browser.find_element(By.ID, "totalp").text.strip())
        total = Decimal(total_text)
        titles = cart_titles(driver)
        assert titles == ["MacBook Pro"], f"Expected one MacBook Pro before checkout, saw {titles!r}."
        assert total == price, f"One-item cart total {total} differs from its row price {price}."
        print(f"Signed-in cart: {titles}; total: {total} USD")

        place_order = (By.XPATH, "//button[normalize-space(.)='Place Order']")
        wait.until(EC.element_to_be_clickable(place_order)).click()
        wait.until(EC.visibility_of_element_located((By.ID, "name")))
        fields = {
            "name": shopper,
            "country": "USA",
            "city": "Arlington",
            "card": "1234567812345678",
            "month": "12",
            "year": "2030",
        }
        for field_id, value in fields.items():
            field = driver.find_element(By.ID, field_id)
            field.clear()
            field.send_keys(value)

        purchase = (By.XPATH, "//button[normalize-space(.)='Purchase']")
        wait.until(EC.element_to_be_clickable(purchase)).click()
        confirmation = (By.XPATH, "//h2[normalize-space(.)='Thank you for your purchase!']")
        heading = (
            wait.until
            (
                EC.visibility_of_element_located(confirmation),
                "Demoblaze did not display a purchase confirmation.",
            )
        )
        # Scope receipt details to the confirmation dialog so the form behind it cannot match.
        dialog = heading.find_element(By.XPATH, "..")
        receipt = dialog.text
        amount = re.search(r"^Amount:[ \t]*([\d.]+)[ \t]+USD[ \t]*$", receipt, re.MULTILINE)
        assert amount, "Confirmation did not contain a USD amount."
        receipt_total = Decimal(amount.group(1))
        assert receipt_total == total, f"Receipt amount {receipt_total} differs from cart total {total}."
        assert f"Name: {shopper}" in receipt.splitlines(), "Confirmation showed a different shopper name."
        print(f"Purchase confirmed for {shopper}; receipt amount: {receipt_total} USD")
        dialog.find_element(By.XPATH, ".//button[normalize-space(.)='OK']").click()
