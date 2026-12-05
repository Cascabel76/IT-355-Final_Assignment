"""Run from the repository root with: python run_battery.py"""

import argparse
import os
from getpass import getpass

import pytest


# Run the signed-in purchase first. If the subsequent guest-cart test
# retains an item in the account, it cannot affect the earlier purchase.
TESTS = [
    "checks/browser_setup.py",
    "tests/test_catalog.py",
    "tests/test_cart.py",
    "tests/test_cart_login.py::test_tc_03_add_macbook_after_login_and_checkout",
    "tests/test_cart_login.py::test_tc_03_guest_cart_survives_login",
    "probes/checkout_validation.py",
    "tests/test_storefront_navigation.py",
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect-only", action="store_true", help="List the tests and exit.")
    args = parser.parse_args()

    options = ["-v", "-s", "-ra", "--tb=short", "--maxfail=0"]
    if args.collect_only:
        options.append("--collect-only")
    elif not os.environ.get("DEMOBLAZE_PASSWORD"):
        password = getpass("Demo account password for user_013: ")
        if not password:
            parser.exit(2, "A password is required to include both login tests.\n")
        os.environ["DEMOBLAZE_PASSWORD"] = password

    # One pytest session runs the listed tests in order. Keep its exit code
    # so a failed assertion is visible both in the summary and to the shell.
    return pytest.main(options + TESTS)


if __name__ == "__main__":
    raise SystemExit(main())