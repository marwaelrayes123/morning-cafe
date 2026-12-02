import re

from playwright.sync_api import Locator

from .base_page import BasePage
from .preparing_page import PreparingPage


class PaymentPage(BasePage):
    """Step 5: fake card payment."""

    url_pattern = re.compile(r"/order/[\w-]+/pay/$")

    # --- Locators ------------------------------------------------------------

    @property
    def name_input(self) -> Locator:
        return self.page.get_by_label("Your name")

    @property
    def card_number_input(self) -> Locator:
        return self.page.get_by_label("Card number")

    @property
    def expiry_input(self) -> Locator:
        return self.page.get_by_label("Expiry (MM/YY)")

    @property
    def cvc_input(self) -> Locator:
        return self.page.get_by_label("CVC")

    @property
    def pay_button(self) -> Locator:
        return self.page.get_by_role("button", name="Pay")

    @property
    def error_message(self) -> Locator:
        """The message above the form, e.g. "Your card was declined"."""
        return self.page.get_by_role("alert")

    @property
    def field_errors(self) -> Locator:
        """Messages under single fields, e.g. an invalid card number."""
        return self.page.locator(".field-error")

    # --- Actions -------------------------------------------------------------

    def submit(self, name: str, card: str, expiry: str, cvc: str) -> PaymentPage:
        """Fill in the card and press Pay. Use this when the payment should fail (stays on this page)."""
        self.name_input.fill(name)
        self.card_number_input.fill(card)
        self.expiry_input.fill(expiry)
        self.cvc_input.fill(cvc)
        self.pay_button.click()
        return self

    def pay(self, name: str, card: str, expiry: str, cvc: str) -> PreparingPage:
        """Pay with a card that will be approved."""
        self.submit(name, card, expiry, cvc)
        return PreparingPage(self.page, self.base_url)
