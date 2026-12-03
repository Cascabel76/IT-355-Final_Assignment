from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


def test_demoblaze_homepage_opens():
    with webdriver.Chrome() as driver:
        driver.get("https://www.demoblaze.com/")

        # Wait for a link a shopper can actually see on the homepage.
        WebDriverWait(driver, 15).until(
            EC.visibility_of_element_located((By.LINK_TEXT, "Phones")),
            message="The Demoblaze homepage did not show the Phones category link.",
        )