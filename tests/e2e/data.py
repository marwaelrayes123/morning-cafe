"""Test data for the browser tests, kept in one place."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Drink:
    """A drink as the customer picks it in the shop, plus the price the shop should show."""

    coffee: str
    variant: str
    size: str
    milk: str | None = None
    syrup: str | None = None
    total: str = ""


@dataclass(frozen=True)
class Card:
    number: str
    expiry: str = "12/30"
    cvc: str = "123"


CUSTOMER = "Sara"
APPROVED_CARD = Card("4242 4242 4242 4242")
DECLINED_CARD = Card("4000 0000 0000 0002")

DOPPIO_SMALL = Drink("Espresso", "Doppio", "Small", total="38 kr.")
CAPPUCCINO_WHOLE_MILK_MEDIUM = Drink(
    "Cappuccino", "Classic Cappuccino", "Medium", milk="Whole milk", total="53 kr."
)
LATTE_OAT_CARAMEL_LARGE = Drink(
    "Latte", "Classic Latte", "Large", milk="Oat milk", syrup="Caramel", total="73 kr."
)
