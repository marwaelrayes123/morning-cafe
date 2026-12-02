import re

from playwright.sync_api import Locator

from .base_page import BasePage, starts_with


class CoffeePage(BasePage):
    """Step 2: the variants (sub-categories) of one coffee type, e.g. /menu/latte/."""

    url_pattern = re.compile(r"/menu/[\w-]+/$")

    # --- Locators ------------------------------------------------------------

    @property
    def variant_titles(self) -> Locator:
        return self.page.locator(".option-title")

    def variant_card(self, variant: str) -> Locator:
        return self.page.get_by_role("button", name=starts_with(variant))

    # --- Actions -------------------------------------------------------------

    def variant_names(self) -> list[str]:
        return self.variant_titles.all_inner_texts()

    def choose(self, variant: str):
        """Returns MilkPage, SyrupPage or SizePage, depending on the drink."""
        self.variant_card(variant).click()
        return self._next_order_step()
