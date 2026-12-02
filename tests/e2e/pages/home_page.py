from playwright.sync_api import Locator

from .base_page import BasePage
from .menu_page import MenuPage


class HomePage(BasePage):
    path = "/"

    # --- Locators ------------------------------------------------------------

    @property
    def welcome_text(self) -> Locator:
        return self.page.get_by_test_id("welcome-text")

    @property
    def menu_link(self) -> Locator:
        return self.page.get_by_role("link", name="See our menu")

    # --- Actions -------------------------------------------------------------

    def go_to_menu(self) -> MenuPage:
        self.menu_link.click()
        return self._arrive_at(MenuPage)
