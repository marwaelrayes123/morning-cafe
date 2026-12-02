import re

from playwright.sync_api import Locator

from .base_page import BasePage, starts_with
from .payment_page import PaymentPage


class ReviewPage(BasePage):
    """Step 4: the price, shown before the customer agrees to pay."""

    path = "/order/review/"
    url_pattern = re.compile(r"/order/review/$")

    # --- Locators ------------------------------------------------------------

    @property
    def price_line_labels(self) -> Locator:
        return self.page.get_by_test_id("price-lines").locator("tbody th")

    @property
    def total(self) -> Locator:
        return self.page.get_by_test_id("total")

    @property
    def syrup_bottle(self) -> Locator:
        return self.page.get_by_role("img", name=re.compile(r"syrup bottle$"))

    @property
    def agree_and_pay_button(self) -> Locator:
        # The button also shows the total ("Agree & pay 73 kr."), so match the start only.
        return self.page.get_by_role("button", name=starts_with("Agree & pay"))

    # --- Actions -------------------------------------------------------------

    def line_items(self) -> list[str]:
        return self.price_line_labels.all_inner_texts()

    def agree_and_pay(self) -> PaymentPage:
        self.agree_and_pay_button.click()
        return self._arrive_at(PaymentPage)
