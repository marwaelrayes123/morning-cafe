"""OrderFlow: menu -> coffee -> variant -> (milk) -> (syrup) -> size -> price -> pay.

Several tests need a drink in the basket before they can check what they care about
(the price, a declined card, ...). This flow walks the pages for them, using only the
page objects, so a change to the order steps is fixed in one place. Like page objects,
flows contain no assertions.
"""

from playwright.sync_api import Page

from tests.e2e.data import Drink
from tests.e2e.pages.menu_page import MenuPage
from tests.e2e.pages.milk_page import MilkPage
from tests.e2e.pages.payment_page import PaymentPage
from tests.e2e.pages.review_page import ReviewPage
from tests.e2e.pages.syrup_page import SyrupPage


class OrderFlow:
    def __init__(self, page: Page, base_url: str) -> None:
        self.page = page
        self.base_url = base_url

    def go_to_review(self, drink: Drink) -> ReviewPage:
        """Choose the drink step by step and stop at the price page."""
        step = MenuPage(self.page, self.base_url).open().choose(drink.coffee).choose(drink.variant)

        if isinstance(step, MilkPage):
            if drink.milk is None:
                raise ValueError(f"{drink.variant} needs a milk; set Drink.milk")
            step = step.choose(drink.milk)

        if isinstance(step, SyrupPage):
            step = step.choose(drink.syrup) if drink.syrup else step.no_syrup()

        return step.choose(drink.size)

    def go_to_payment(self, drink: Drink) -> PaymentPage:
        """Choose the drink, agree to the price and stop at the card form."""
        return self.go_to_review(drink).agree_and_pay()
