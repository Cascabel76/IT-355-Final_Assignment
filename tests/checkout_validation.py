"""Exploratory TC-05 checkout probes. Run this file explicitly with pytest."""

import pytest
from selenium import webdriver
from selenium.common.exceptions import UnexpectedAlertPresentException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


def checkout_response(driver):
    """Wait for either a validation alert or the visible purchase confirmation."""
    alert = EC.alert_is_present()(driver)
    if alert:
        message = alert.text
        alert.accept()
        return "warning", message

    confirmation = (
        By.XPATH,
        "//h2[normalize-space(.)='Thank you for your purchase!']",
    )
    try:
        for heading in driver.find_elements(*confirmation):
            if heading.is_displayed():
                return "purchase", heading.text
    except UnexpectedAlertPresentException:
        # An alert can arrive between the alert check and the heading lookup.
        # Leave it open so the next poll can capture its wording.
        return False
    return False


@pytest.mark.parametrize(
    "shopper_name, card, expected_field",
    [
        pytest.param("Test_Shopper", "", "card", id="blank-card"),
        pytest.param("   ", "1234567812345678", "name", id="spaces-only-name"),
    ],
)
def test_tc_05_incomplete_checkout(shopper_name, card, expected_field):
    options = webdriver.ChromeOptions()
    options.unhandled_prompt_behavior = "ignore"
    with webdriver.Chrome(options=options) as driver:
        wait = WebDriverWait(driver, 15)
        clickable = EC.element_to_be_clickable
        visible = EC.visibility_of_element_located

        # Build a fresh one-item cart for each input, even after a purchase.
        driver.get("https://www.demoblaze.com/")
        product = (By.LINK_TEXT, "Sony vaio i7")
        wait.until(clickable(product), "Sony laptop missing from catalog.").click()
        add = (By.LINK_TEXT, "Add to cart")
        wait.until(clickable(add), "Add to cart unavailable.").click()
        wait.until(EC.alert_is_present(), "Missing add-to-cart alert.").accept()
        driver.find_element(By.LINK_TEXT, "Cart").click()
        sony_row = (By.XPATH, "//tbody//td[normalize-space(.)='Sony vaio i7']")
        wait.until(visible(sony_row), "Sony laptop missing from cart.")

        place_order = (By.XPATH, "//button[normalize-space(.)='Place Order']")
        wait.until(clickable(place_order)).click()
        wait.until(visible((By.ID, "name")), "Order form did not open.")
        fields = {
            "name": shopper_name,
            "country": "USA",
            "city": "Arlington",
            "card": card,
            "month": "12",
            "year": "2030",
        }
        for field_id, value in fields.items():
            field = driver.find_element(By.ID, field_id)
            field.clear()
            if value:
                field.send_keys(value)
            assert field.get_attribute("value") == value, f"Setup failed for {field_id!r}."

        purchase = (By.XPATH, "//button[normalize-space(.)='Purchase']")
        wait.until(clickable(purchase)).click()
        response, message = (
            wait.until
            (
                checkout_response,
                "No recognized checkout response appeared after Purchase.",
            )
        )
        print(f"Checkout response: {response} — {message}")
        assert response == "warning", f"Checkout accepted the input: {message}"
        assert expected_field in message.lower(), f"Unexpected warning: {message!r}"
