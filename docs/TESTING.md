# Testing Morning Cafe

Python + pytest for everything, Playwright for the browser (UI) tests and for HTTP calls in the API tests.

## Layout

```
tests/
├── conftest.py            # shared fixtures (menu, live_menu, instant_prep) + layer markers by folder
├── unit/                  # domain, services, views in-process (fast, no browser, no live server)
├── api/
│   ├── client.py          # CafeApiClient: the one place that knows URLs, prefix, headers, timeout
│   ├── conftest.py        # api_request_context (fresh per test, disposed) + api client fixture
│   └── test_*.py          # status codes, JSON bodies, error format
└── e2e/
    ├── conftest.py        # starter menu, short prep time, viewport, home_page / order_flow fixtures
    ├── data.py            # test data: Drink, Card, CUSTOMER, ready-made drinks with expected prices
    ├── pages/             # Page Object Model: one class per page
    ├── flows/             # Flow Model: journeys that several tests repeat (OrderFlow)
    └── test_*.py          # scenarios and their assertions
```

## Patterns and rules

**Page Object Model (`tests/e2e/pages/`)**
- One class per page. Locators are properties at the top of the class, actions are methods below.
- No assertions in page objects. They return data or Playwright `Locator`s; tests assert with `expect(...)`.
- An action that opens another page waits for it to load and returns its page object
  (`menu.choose("Latte")` → `CoffeePage`). Each page has a `url_pattern` used for that wait.

**Flow Model (`tests/e2e/flows/order_flow.py`)**
- Only for a journey that more than one test repeats. `OrderFlow.go_to_review(drink)` and
  `go_to_payment(drink)` walk menu → coffee → variant → milk → syrup → size using page objects.
- The step-by-step journey test does not use the flow, so every page is still checked once on its own.

**Shared API client (`tests/api/client.py`)**
- `CafeApiClient` wraps Playwright's `APIRequestContext`: `list_coffees()`, `get_coffee()`,
  `get_options()`, `quote()`, `create_order()`, `get_order()`, `post_raw()`.
- It returns the raw `APIResponse`, so each test asserts status and JSON itself.

**Isolation and cleanup**
- UI: pytest-playwright's `page` fixture opens a new browser context per test (own cookies,
  session and storage) and closes it after the test. One browser process is shared per run.
- API: `api_request_context` is created per test and disposed afterwards.
- Database: API and UI tests use `live_menu` (`transactional_db` + starter menu), so the live test
  server sees committed data and the tables are emptied after every test. Unit tests use `menu` (`db`).
- On a failing UI test, a screenshot and a Playwright trace are kept in `test-results/`
  (open a trace with `playwright show-trace test-results/<test>/trace.zip`).

## Setup (once)

```powershell
.venv\Scripts\activate
pip install -r requirements-dev.txt
playwright install chromium            # the default browser
playwright install firefox webkit      # only needed for cross-browser runs
```

Tests use the database from `.env` (`DB_ENGINE=mysql`; MySQL must be running). To run without
MySQL, use SQLite for that run: `$env:DB_ENGINE = "sqlite"` (PowerShell), then run pytest.

## Commands

```powershell
# Everything (UI tests on Chromium)
pytest

# By layer
pytest -m unit
pytest -m api                 # or: pytest tests/api
pytest -m e2e                 # or: pytest tests/e2e  (Chromium)

# UI tests on one browser
pytest tests/e2e --browser firefox
pytest tests/e2e --browser webkit

# UI tests on all three browsers (same tests, run once per browser)
pytest tests/e2e --browser chromium --browser firefox --browser webkit

# Watch a UI test in a visible window, slowed down
pytest tests/e2e --headed --slowmo 300 -k declined
```

`--browser` only affects UI tests; unit and API tests run once whatever you pass.

## HTML report

`scripts/test_report.py` runs pytest with the arguments you give it and writes
`reports/test-report.html` (plus `reports/junit.xml`). It needs no extra packages and exits with
pytest's exit code. Add `--open` to open the report in your browser.

```powershell
python scripts/test_report.py --open                 # all tests
python scripts/test_report.py tests/api --open       # API tests only
python scripts/test_report.py -m unit --open         # unit tests only
python scripts/test_report.py tests/e2e --browser chromium --browser firefox --browser webkit --open
```

The report shows a pass/fail banner, a box per test layer (UI tests split per browser), and every
test with its result and time. A failed test shows its error message under its name.
`reports/` is not committed to git.
