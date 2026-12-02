"""Home page and menu: the customer can find the coffees."""

import re

from playwright.sync_api import expect


def test_home_shows_welcome_message(home_page):
    home_page.open()

    expect(home_page.heading).to_have_text("Welcome to Morning Cafe")
    expect(home_page.welcome_text).to_contain_text("Build your perfect coffee")


def test_see_our_menu_opens_the_menu(home_page):
    menu = home_page.open().go_to_menu()

    expect(menu.page).to_have_url(re.compile(r"/menu/$"))
    expect(menu.heading).to_have_text("Our menu")


def test_menu_lists_coffee_types(home_page):
    menu = home_page.open().go_to_menu()

    assert {"Espresso", "Americano", "Cappuccino", "Latte", "Mocha"} <= set(menu.coffee_names())


def test_choosing_a_coffee_shows_its_variants(home_page):
    coffee = home_page.open().go_to_menu().choose("Latte")

    expect(coffee.heading).to_have_text("Latte")
    assert coffee.variant_names() == ["Classic Latte", "Latte Macchiato", "Double Shot Latte"]
