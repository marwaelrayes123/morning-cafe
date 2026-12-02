import re

from playwright.sync_api import Locator

from .base_page import BasePage, starts_with
from .review_page import ReviewPage


class SizePage(BasePage):
    """Step 3c: the drink's own cup in small, medium and large."""

    path = "/order/size/"
    url_pattern = re.compile(r"/order/size/$")

    # --- Locators ------------------------------------------------------------

    def size_card(self, size: str) -> Locator:
        return self.page.get_by_role("button", name=starts_with(size))

    # --- Actions -------------------------------------------------------------

    def choose(self, size: str) -> ReviewPage:
        self.size_card(size).click()
        return self._arrive_at(ReviewPage)
