import re

from playwright.sync_api import Locator

from .base_page import BasePage, starts_with


class MilkPage(BasePage):
    """Step 3a: milk cartons (only for drinks with milk)."""

    path = "/order/milk/"
    url_pattern = re.compile(r"/order/milk/$")

    # --- Locators ------------------------------------------------------------

    def milk_card(self, milk: str) -> Locator:
        return self.page.get_by_role("button", name=starts_with(milk))

    # --- Actions -------------------------------------------------------------

    def choose(self, milk: str):
        """Returns SyrupPage (if the drink can have syrup) or SizePage."""
        self.milk_card(milk).click()
        return self._next_order_step()
