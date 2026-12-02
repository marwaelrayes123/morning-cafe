"""Order endpoints: pricing a drink, placing an order, reading it back."""

import re

import pytest


@pytest.mark.parametrize(
    ("selection", "expected_total"),
    [
        ({"variant": "doppio", "size": "small"}, "38.00"),
        ({"variant": "classic-cappuccino", "size": "medium", "milk": "whole-milk"}, "53.00"),
        ({"variant": "classic-latte", "size": "large", "milk": "oat-milk", "syrup": "caramel"}, "73.00"),
    ],
    ids=["no-milk", "milk", "milk-and-syrup"],
)
def test_quote_prices_a_drink(api, selection, expected_total):
    response = api.quote(**selection)

    assert response.status == 200
    assert response.json()["total"] == expected_total


def test_quote_lists_every_price_line(api):
    quote = api.quote("classic-latte", "large", milk="oat-milk", syrup="caramel").json()

    assert quote["lines"] == [
        {"label": "Classic Latte", "amount": "48.00"},
        {"label": "Oat milk", "amount": "6.00"},
        {"label": "Caramel syrup", "amount": "5.00"},
        {"label": "Size: Large", "amount": "14.00"},
    ]


@pytest.mark.parametrize(
    ("selection", "message"),
    [
        ({"variant": "classic-latte", "size": "small"}, "type of milk"),
        ({"variant": "doppio", "size": "small", "milk": "oat-milk"}, "without milk"),
        ({"variant": "doppio", "size": "small", "syrup": "vanilla"}, "without syrup"),
    ],
    ids=["milk-drink-without-milk", "milk-on-espresso", "syrup-on-espresso"],
)
def test_quote_rejects_selections_that_break_menu_rules(api, selection, message):
    response = api.quote(**selection)

    assert response.status == 400
    error = response.json()["error"]
    assert error["code"] == "invalid_order"
    assert message in error["message"]


def test_quote_with_missing_fields_returns_field_errors(api):
    response = api.post_raw("/orders/quote/", {"variant": "doppio"})

    assert response.status == 400
    error = response.json()["error"]
    assert error["code"] == "invalid_input"
    assert "size" in error["fields"]


def test_create_order_saves_a_pending_order_that_can_be_read_back(api):
    created = api.create_order("classic-latte", "medium", milk="whole-milk")

    assert created.status == 201
    order = created.json()
    assert re.fullmatch(r"MC-[A-Z0-9]{5}", order["number"])
    assert order["status"] == "pending"
    assert order["total"] == "56.00"

    fetched = api.get_order(order["number"])
    assert fetched.status == 200
    assert fetched.json() == order


def test_get_unknown_order_returns_not_found(api):
    response = api.get_order("MC-NOPE0")

    assert response.status == 404
    assert response.json()["error"]["code"] == "not_found"
