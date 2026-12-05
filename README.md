# IT-355 · Demoblaze Storefront Tests

This project uses Python, Selenium WebDriver, and pytest to test [Demoblaze](https://www.demoblaze.com/) in Chrome. The automated battery runs eight checks. TC-01, account registration and login, is tested manually.

## Setup

Install Git, Python 3.14, and Google Chrome. Internet access is required. Selenium Manager obtains a compatible ChromeDriver when needed.

Clone the repository and open the project folder:

```sh
git clone https://github.com/Cascabel76/IT-355-Final_Assignment.git
cd IT-355-Final_Assignment
```

Create and activate a virtual environment using the commands for your system.

**macOS or Linux**

```sh
python3.14 -m venv .venv
source .venv/bin/activate
```

**Windows PowerShell**

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install the dependencies and verify that Selenium can open Chrome:

```sh
python -m pip install -r requirements.txt
python -m pytest -v checks/browser_setup.py
```

Chrome should open the storefront and close automatically. Look for `1 passed` in the terminal.

## Run the tests

Run commands from the repository root with the virtual environment active.

| Task | Command |
| --- | --- |
| Preview the eight automated checks | `python run_battery.py --collect-only` |
| Run the full battery in sequence | `python run_battery.py` |
| Run only TC-05 and print each navigation checkpoint | `python -m pytest -v -s --tb=short tests/test_storefront_navigation.py` |

Before running the full battery, check that the demo account `user_013` has an empty cart. The runner prompts for the account password unless `DEMOBLAZE_PASSWORD` is already set. It continues after failed assertions and prints a combined summary.

The password for the test acccount is 'password' ... funny I know.

## Test coverage

| Case | What the test checks |
| --- | --- |
| Setup | Opens the homepage and waits for the Phones link to appear. |
| TC-02 · Catalog filtering | Switches between Phones and Laptops. Checks that the expected reference product appears and the other disappears. |
| TC-03 · Add to cart | Adds one Sony vaio i7. Compares its cart title, price, and one-item total with the product page. |
| TC-03 · Signed-in purchase | Logs in, adds a MacBook Pro, checks out with dummy data, and verifies the receipt name and amount. |
| TC-03 · Guest cart at login | Adds a MacBook Pro as a guest and checks whether it remains in the cart after login. |
| TC-04 · Blank card | Leaves the card field empty and checks for a warning that identifies the missing card. |
| TC-04 · Spaces-only name | Enters three spaces as the shopper name and checks for a warning that identifies the name field. |
| TC-05 · Storefront navigation | Opens a laptop, visits and closes Contact, About us, Log in, and Sign up, then opens Cart and returns Home. |

Earlier runs found that the guest cart item disappeared after login and checkout accepted a spaces-only name. If either behavior recurs, the corresponding check reports `FAILED`.

The checkout probe's original function name is `test_tc_05_incomplete_checkout`. Its two input trials correspond to **TC-04** in the report.