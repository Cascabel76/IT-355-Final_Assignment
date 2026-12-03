import re
from decimal import Decimal

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


def test_tc_03_add_one_product_to_cart():
    selected_product = "Sony vaio i7"

    # A fresh Chrome session gives each run its own guest cart.
    # The context manager closes Chrome even if a wait or assertion fails.
    with webdriver.Chrome() as driver:
        wait = WebDriverWait(driver, 15)
        driver.get("https://www.demoblaze.com/")

        product_link = (
            wait.until
            (
                EC.element_to_be_clickable
                (
                    (By.LINK_TEXT, selected_product)
                ),
                f"Catalog did not show a clickable link for {selected_product}.",
            )
        )
        product_link.click()

        title = (
            wait.until
            (
                EC.visibility_of_element_located
                (
                    (By.CSS_SELECTOR, "#tbodyid h2")
                ),
                "Product title did not appear.",
            )
            .text.strip()
        )
        assert title == selected_product, "Catalog link opened the wrong product."

        price_line = (
            wait.until
            (
                EC.visibility_of_element_located
                (
                    (By.CSS_SELECTOR, "#tbodyid h3")
                ),
                "Product price did not appear.",
            )
            .text
        )

        # The product page includes a dollar sign and a tax note.
        # The cart shows the amount alone, so compare numeric values.
        price_match = re.match(r"^\s*\$(\d+(?:\.\d+)?)\b", price_line)
        assert price_match, f"Could not read a dollar amount from {price_line!r}."
        product_price = Decimal(price_match.group(1))

        driver.find_element(By.LINK_TEXT, "Add to cart").click()
        alert = wait.until(EC.alert_is_present(), "Add-to-cart alert did not appear.")
        alert.accept()

        driver.find_element(By.LINK_TEXT, "Cart").click()

        # The cart table can appear before its rows and total are populated.
        rows = (
            wait.until
            (
                EC.visibility_of_all_elements_located
                (
                    (By.CSS_SELECTOR, "tbody#tbodyid tr")
                ),
                "No visible product row appeared in the cart.",
            )
        )
        assert len(rows) == 1, f"Expected one cart row after one add, found {len(rows)}."

        # The visible columns are Pic, Title, Price, and Delete.
        cells = rows[0].find_elements(By.TAG_NAME, "td")
        assert cells[1].text.strip() == title, "Cart title differs from the product page."
        assert Decimal(cells[2].text.strip()) == product_price, "Cart row price differs."

        total_text = (
            wait.until
            (
                lambda browser: browser.find_element(By.ID, "totalp").text.strip(),
                "Cart total stayed blank.",
            )
        )
        assert Decimal(total_text) == product_price, "One-item cart total differs."
