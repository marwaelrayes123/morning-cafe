"""The order journey: choose a drink, see the price, pay, pick it up."""

import re

import pytest
from playwright.sync_api import expect

from tests.e2e.data import (
    APPROVED_CARD,
    CAPPUCCINO_WHOLE_MILK_MEDIUM,
    CUSTOMER,
    DECLINED_CARD,
    DOPPIO_SMALL,
    LATTE_OAT_CARAMEL_LARGE,
)
from tests.e2e.pages.size_page import SizePage


def test_customer_orders_a_latte_step_by_step_and_picks_it_up(home_page):
    """The full journey page by page, without the flow, so every step is checked once."""
    card = APPROVED_CARD
    milk = home_page.open().go_to_menu().choose("Latte").choose("Classic Latte")

    syrup = milk.choose("Oat milk")
    assert "Caramel" in syrup.syrup_names()

    review = syrup.choose("Caramel").choose("Large")
    assert review.line_items() == ["Classic Latte", "Oat milk", "Caramel syrup", "Size: Large"]
    expect(review.total).to_have_text("73 kr.")
    expect(review.syrup_bottle).to_be_visible()

    preparing = review.agree_and_pay().pay(CUSTOMER, card.number, card.expiry, card.cvc)
    expect(preparing.heading).to_have_text("Preparing your Classic Latte…")

    ready = preparing.wait_until_ready()
    expect(ready.heading).to_have_text(f"Your Classic Latte is ready, {CUSTOMER}!")
    assert re.fullmatch(r"MC-[A-Z0-9]{5}", ready.order_number())


@pytest.mark.parametrize(
    "drink",
    [DOPPIO_SMALL, CAPPUCCINO_WHOLE_MILK_MEDIUM, LATTE_OAT_CARAMEL_LARGE],
    ids=lambda drink: drink.variant,
)
def test_price_is_shown_before_paying(order_flow, drink):
    review = order_flow.go_to_review(drink)

    expect(review.total).to_have_text(drink.total)
    expect(review.agree_and_pay_button).to_be_visible()


def test_espresso_skips_the_milk_and_syrup_steps(home_page):
    next_step = home_page.open().go_to_menu().choose("Espresso").choose("Doppio")

    assert isinstance(next_step, SizePage)
    expect(next_step.page).to_have_url(re.compile(r"/order/size/$"))


def test_declined_card_shows_an_error_and_the_customer_can_retry(order_flow):
    payment = order_flow.go_to_payment(DOPPIO_SMALL)

    payment.submit(CUSTOMER, DECLINED_CARD.number, DECLINED_CARD.expiry, DECLINED_CARD.cvc)
    expect(payment.error_message).to_contain_text("declined")

    card = APPROVED_CARD
    ready = payment.pay(CUSTOMER, card.number, card.expiry, card.cvc).wait_until_ready()
    expect(ready.heading).to_have_text(f"Your Doppio is ready, {CUSTOMER}!")


def test_invalid_card_number_is_rejected_before_charging(order_flow):
    payment = order_flow.go_to_payment(DOPPIO_SMALL)

    payment.submit(CUSTOMER, "1234 5678 9012 3456", "12/30", "123")

    expect(payment.page).to_have_url(re.compile(r"/pay/$"))
    expect(payment.field_errors).not_to_have_count(0)
