"""Browser test fixtures.

Isolation: pytest-playwright's `page` fixture opens a new browser context (fresh cookies,
session and storage) for every test and closes it afterwards. The browser itself is shared
per run and per browser type (--browser chromium|firefox|webkit).
"""

import pytest

from tests.e2e.flows.order_flow import OrderFlow
from tests.e2e.pages.home_page import HomePage


@pytest.fixture(autouse=True)
def _starter_menu(live_menu):
    """Every browser test starts with the starter menu (tables emptied again afterwards)."""


@pytest.fixture(autouse=True)
def _quick_prep(settings):
    """Keep the "preparing" animation short in browser tests."""
    settings.COFFEE_PREP_SECONDS = 2


@pytest.fixture
def browser_context_args(browser_context_args):
    """Same window size and language in every browser, so layouts and texts match."""
    return {**browser_context_args, "viewport": {"width": 1440, "height": 900}, "locale": "en-GB"}


@pytest.fixture
def home_page(page, live_server) -> HomePage:
    return HomePage(page, live_server.url)


@pytest.fixture
def order_flow(page, live_server) -> OrderFlow:
    return OrderFlow(page, live_server.url)
