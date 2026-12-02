import re

from playwright.sync_api import Locator

from .base_page import BasePage


class ReadyPage(BasePage):
    """Step 6b: ready for pickup."""

    url_pattern = re.compile(r"/ready/$")

    # --- Locators ------------------------------------------------------------

    @property
    def order_number_label(self) -> Locator:
        return self.page.get_by_test_id("order-number")

    # --- Actions -------------------------------------------------------------

    def order_number(self) -> str:
        return self.order_number_label.inner_text()
