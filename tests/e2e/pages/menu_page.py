import re

from playwright.sync_api import Locator

from .base_page import BasePage, starts_with


class MenuPage(BasePage):
    """Step 1: the coffee types."""

    path = "/menu/"
    url_pattern = re.compile(r"/menu/$")

    # --- Locators ------------------------------------------------------------

    @property
    def coffee_titles(self) -> Locator:
        return self.page.locator(".menu-card-title")

    def coffee_card(self, coffee: str) -> Locator:
        return self.page.get_by_role("link", name=starts_with(coffee))

    # --- Actions -------------------------------------------------------------

    def coffee_names(self) -> list[str]:
        return self.coffee_titles.all_inner_texts()

    def choose(self, coffee: str):
        from .coffee_page import CoffeePage

        self.coffee_card(coffee).click()
        return self._arrive_at(CoffeePage)
