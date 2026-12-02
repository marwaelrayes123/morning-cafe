"""BasePage: what every page object shares.

Rules for all page objects:
- Locators are properties at the top of the class; actions are methods below them.
- No assertions. Pages return data or Locators; the tests decide what is correct.
- An action that leads to another page returns that page's object.
"""

import re

from playwright.sync_api import Locator, Page


class UnexpectedPageError(RuntimeError):
    """The browser landed on a page the page objects don't know about."""


def starts_with(text: str) -> re.Pattern:
    """Match an accessible name that begins with `text` (choice cards also contain a price)."""
    return re.compile("^" + re.escape(text))


class BasePage:
    path = "/"
    # How to recognise this page from the browser's URL (used to wait for it after a click).
    url_pattern: re.Pattern = re.compile(r"/$")

    def __init__(self, page: Page, base_url: str) -> None:
        self.page = page
        self.base_url = base_url.rstrip("/")

    # --- Locators ------------------------------------------------------------

    @property
    def heading(self) -> Locator:
        return self.page.get_by_role("heading", level=1)

    # --- Actions -------------------------------------------------------------

    def open(self):
        self.page.goto(self.base_url + self.path)
        return self

    def _arrive_at(self, page_class):
        """Wait until the browser shows `page_class`, then return its page object.

        Clicking a link or a form button starts a navigation; some browsers (WebKit) return
        from the click before the new page has loaded, so always wait for the new URL.
        """
        self.page.wait_for_url(page_class.url_pattern)
        return page_class(self.page, self.base_url)

    def _next_order_step(self):
        """After a choice the shop skips steps that don't apply (e.g. no milk for an espresso).
        Wait for the next step to load and return its page object."""
        from .milk_page import MilkPage
        from .review_page import ReviewPage
        from .size_page import SizePage
        from .syrup_page import SyrupPage

        steps = [step for step in (MilkPage, SyrupPage, SizePage, ReviewPage) if not isinstance(self, step)]
        self.page.wait_for_url(lambda url: any(step.url_pattern.search(url) for step in steps))
        for step in steps:
            if step.url_pattern.search(self.page.url):
                return step(self.page, self.base_url)
        raise UnexpectedPageError(f"Unexpected page after choosing: {self.page.url}")
