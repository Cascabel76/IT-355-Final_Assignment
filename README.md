# IT-355-Final_Assignment

## Demoblaze browser setup check

This project uses Python, Selenium WebDriver, pytest, and Google Chrome to test Demoblaze. The setup check opens the storefront in Chrome, waits for the Phones category link to become visible, and closes the browser. It is separate from the five graded test cases.

### Prerequisites

Install Git, Python 3.14, and Google Chrome. Internet access is needed to install the packages, obtain a compatible ChromeDriver if needed, and reach Demoblaze.

The setup check passed on an Apple M3 Pro running macOS 27.2.1 with Python 3.14.7, Chrome 158.0.8127.108, Selenium 4.54.0, and pytest 9.2.0.

### Run from a fresh clone

Clone the repository from a directory where you keep projects:

```sh
git clone https://github.com/Cascabel76/IT-355-Final_Assignment.git
cd IT-355-Final_Assignment
```

From the repository root, run the block for your operating system.

**macOS or Linux** — Use `python3 --version` to confirm Python 3.14 first.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pytest -v checks/browser_setup.py
```

**Windows PowerShell** — With the Python launcher installed:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -v checks/browser_setup.py
```

Chrome should open and close automatically. In the terminal, look for `test_demoblaze_homepage_opens PASSED` and a summary of `1 passed`. Elapsed time will vary.