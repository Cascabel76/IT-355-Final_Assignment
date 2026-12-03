from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


def test_tc_02_switch_from_phones_to_laptops():
    phone = (By.LINK_TEXT, "Samsung galaxy s6")
    laptop = (By.LINK_TEXT, "Sony vaio i7")

    with webdriver.Chrome() as driver:
        wait = WebDriverWait(driver, 15)
        driver.get("https://www.demoblaze.com/")

        # Establish the mixed catalog before clicking either filter.
        initial_catalog = (
            EC.all_of
            (
                EC.visibility_of_element_located(phone),
                EC.visibility_of_element_located(laptop),
            )
        )
        wait.until(initial_catalog, "The initial catalog did not show both test products.")

        # Each filter must show its own product and remove the previous category's product.
        for category, expected, excluded in [
            ("Phones", phone, laptop),
            ("Laptops", laptop, phone),
        ]:
            driver.find_element(By.LINK_TEXT, category).click()

            filtered_catalog = (
                EC.all_of
                (
                    EC.visibility_of_element_located(expected),
                    EC.invisibility_of_element_located(excluded),
                )
            )
            message = f"{category}: expected {expected[1]!r} visible and {excluded[1]!r} hidden."
            wait.until(filtered_catalog, message)