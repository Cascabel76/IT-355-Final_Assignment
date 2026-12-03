# Demoblaze automated tests

We used Python, Selenium WebDriver, and pytest to automate two cases from the report: **TC-02, Catalog Navigation**, and **TC-03, Add to Cart**. We also wrote an exploratory script for **TC-05, Checkout Validation**, to check how the store handles incomplete checkout information.

| Case | Source file | Recorded result |
|---|---|---|
| TC-02 — Catalog navigation | `tests/test_catalog.py` | Passed in 2.89 seconds |
| TC-03 — Add to cart | `tests/test_cart.py` | Passed in 4.51 seconds |
| TC-05 — Checkout validation | `probes/checkout_validation.py` | One input passed and one failed in 8.62 seconds total |

## TC-02 — Catalog navigation

The test opens the homepage and confirms that both `Samsung galaxy s6` and `Sony vaio i7` are visible. It selects **Phones** and checks that the Samsung remains visible while the Sony disappears. It then selects **Laptops** and checks the reverse.

Checking both products matters because the homepage initially shows both. A test that only looked for the Sony after clicking **Laptops** could pass even if the filter did nothing. This case covers category filtering. Pagination remains outside its scope.

## TC-03 — Add to cart

The test starts a fresh Chrome session, opens the `Sony vaio i7` product page, and reads its title and price. It clicks **Add to cart** once, dismisses the alert, and opens the cart. It verifies that:

1. The cart contains exactly one product row.
2. The row title matches the product-page title.
3. The row price matches the product-page price.
4. The cart total equals the price of that one item.

The test reads the price during each run because the catalog price could change. It compares numeric amounts because the product page includes a dollar sign and a tax note, while the cart displays the amount alone. This is an **integration test** because it checks that product information carries correctly from the catalog into the cart.

## TC-05 — Checkout validation

This exploratory script runs two input variations. Each starts with a fresh guest cart containing one Sony laptop. Before clicking **Purchase**, the script verifies that the checkout fields contain the intended values.

| Input variation | Expected result | Observed result | Outcome |
|---|---|---|---|
| Name `Test_Shopper`, credit card blank | A warning identifies the missing card | “Please fill out Name and Creditcard.” | Passed |
| Name containing exactly three spaces, dummy card supplied | A warning identifies the missing name | “Thank you for your purchase!” | Failed |

**Candidate defect:** Demoblaze identifies Name as a required field. We interpreted that to mean a name must contain at least one non-whitespace character. Checkout accepted three spaces and displayed a purchase confirmation. The recorded run tested a spaces-only name. A completely empty name with the same dummy card has not yet been tested.

## Running the tests

Follow the setup instructions in `README.md`, activate the project’s virtual environment, and run these commands from the repository root.

Run the two main automated cases together:

    python -m pytest -v tests/

Run the checkout probe and print the store’s response for each input:

    python -m pytest -v -s --tb=short probes/checkout_validation.py

`checks/browser_setup.py` is a separate environment check that confirms Selenium can open Demoblaze. It is excluded from the five graded cases.