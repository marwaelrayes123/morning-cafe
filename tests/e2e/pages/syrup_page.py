import re

from playwright.sync_api import Locator

from .base_page import BasePage, starts_with
from .size_page import SizePage

NO_SYRUP = "No syrup"


class SyrupPage(BasePage):
    """Step 3b: syrup bottles in their own colour with the name on the label."""

    path = "/order/syrup/"
    url_pattern = re.compile(r"/order/syrup/$")

    # --- Locators ------------------------------------------------------------

    @property
    def syrup_titles(self) -> Locator:
        return self.page.locator(".shelf-card:not(.shelf-card--none) .option-title")

    def syrup_card(self, syrup: str) -> Locator:
        return self.page.get_by_role("button", name=starts_with(syrup))

    # --- Actions -------------------------------------------------------------

    def syrup_names(self) -> list[str]:
        return self.syrup_titles.all_inner_texts()

    def choose(self, syrup: str) -> SizePage:
        self.syrup_card(syrup).click()
        return self._arrive_at(SizePage)

    def no_syrup(self) -> SizePage:
        return self.choose(NO_SYRUP)
