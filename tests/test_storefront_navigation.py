"""TC-05: verify that a guest can navigate the main Demoblaze storefront."""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


def test_tc_05_storefront_navigation():
    # A fresh Chrome session starts signed out and closes even if a check fails.
    with webdriver.Chrome() as driver:
        wait = WebDriverWait(driver, 15)

        def visible(locator, description):
            return (
                wait.until
                (
                    EC.visibility_of_element_located(locator),
                    f"Expected to see {description}.",
                )
            )

        def click(locator, description):
            element = (
                wait.until
                (
                    EC.element_to_be_clickable(locator),
                    f"Could not click {description}.",
                )
            )
            element.click()

        driver.get("https://www.demoblaze.com/")

        categories = (By.ID, "cat")
        assert visible(categories, "the category menu").text.strip() == "CATEGORIES"
        visible((By.LINK_TEXT, "Log in"), "the signed-out Log in link")

        click((By.LINK_TEXT, "Laptops"), "Laptops")

        # MacBook Pro marks the filtered listing. The Sony also appears on Home,
        # so its presence alone would not show that the category had changed.
        visible((By.LINK_TEXT, "MacBook Pro"), "MacBook Pro in the laptop listing")
        product = "Sony vaio i7"
        click((By.LINK_TEXT, product), product)

        product_heading = (By.CSS_SELECTOR, "#tbodyid h2")
        assert visible(product_heading, "the product heading").text.strip() == product
        product_url = driver.current_url.split("#", 1)[0]

        dialogs = [
            ("Contact", "New message"),
            ("About us", "About us"),
            ("Log in", "Log in"),
            ("Sign up", "Sign up"),
        ]

        for link_label, expected_heading in dialogs:
            link = visible((By.LINK_TEXT, link_label), f"the {link_label} link")

            # Each navigation link identifies its own dialog. Looking inside
            # that dialog avoids clicking a Close button belonging to another.
            target = link.get_attribute("data-target")
            assert target, f"{link_label} did not identify a dialog."
            link.click()

            dialog = visible((By.CSS_SELECTOR, target), f"the {link_label} dialog")
            heading = visible((By.CSS_SELECTOR, f"{target} .modal-title"), "the dialog heading")
            assert heading.text.strip() == expected_heading, (
                f"Clicking {link_label!r} opened {heading.text!r}. "
                f"Expected {expected_heading!r}."
            )

            # Bootstrap moves focus inside the dialog when its opening animation
            # finishes. An early Close click can otherwise be ignored.
            wait.until(
                lambda browser: browser.execute_script(
                    "return arguments[0].contains(document.activeElement);", dialog
                ),
                f"The {link_label} dialog did not finish opening.",
            )

            close_button = (By.CSS_SELECTOR, f"{target} .modal-footer [data-dismiss='modal']")
            click(close_button, f"Close in the {link_label} dialog")
            wait.until(EC.invisibility_of_element(dialog), f"{link_label} stayed open.")
            wait.until(
                EC.invisibility_of_element_located((By.CSS_SELECTOR, ".modal-backdrop")),
                f"The {link_label} overlay still covered the product page.",
            )

            # Opening a dialog may add a trailing #. The product address and
            # visible product name should still identify the original laptop.
            assert driver.current_url.split("#", 1)[0] == product_url, (
                f"Closing {link_label} changed the product address."
            )
            assert visible(product_heading, "the restored product heading").text.strip() == product
            print(f"{link_label} opened and closed. Still viewing {product}.")

        click((By.LINK_TEXT, "Cart"), "Cart")
        visible((By.XPATH, "//h2[normalize-space()='Products']"), "the cart's Products heading")
        visible((By.XPATH, "//button[normalize-space()='Place Order']"), "the Place Order button")
        print("Cart displayed Products and Place Order.")

        # The Home link can include extra screen-reader text after its label.
        click((By.CSS_SELECTOR, "nav a.nav-link[href='index.html']"), "Home")
        assert visible(categories, "the restored category menu").text.strip() == "CATEGORIES"
        for category in ("Phones", "Laptops", "Monitors"):
            visible((By.LINK_TEXT, category), f"the {category} category")
        visible((By.CSS_SELECTOR, "#tbodyid h4 a"), "a product in the restored catalog")
        print("Home displayed all three categories and a product listing.")