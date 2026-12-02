"""Menu endpoints: what a customer can choose from."""


def test_list_coffees_returns_every_coffee_type_with_its_lowest_price(api):
    response = api.list_coffees()

    assert response.status == 200
    coffees = {coffee["slug"]: coffee for coffee in response.json()}
    assert {"espresso", "latte", "cappuccino", "mocha", "iced-coffee"} <= coffees.keys()
    assert coffees["espresso"]["from_price"] == "32.00"
    assert coffees["latte"]["from_price"] == "48.00"


def test_get_coffee_returns_its_variants(api):
    response = api.get_coffee("latte")

    assert response.status == 200
    latte = response.json()
    assert latte["name"] == "Latte"
    variants = {variant["slug"]: variant for variant in latte["variants"]}
    assert variants["classic-latte"]["price"] == "48.00"
    assert variants["classic-latte"]["contains_milk"] is True


def test_get_unknown_coffee_returns_not_found_in_the_error_format(api):
    response = api.get_coffee("tea")

    assert response.status == 404
    assert response.json()["error"]["code"] == "not_found"


def test_options_list_milks_syrups_and_sizes(api):
    response = api.get_options()

    assert response.status == 200
    options = response.json()
    assert [size["slug"] for size in options["sizes"]] == ["small", "medium", "large"]
    assert "oat-milk" in {milk["slug"] for milk in options["milks"]}
    assert "caramel" in {syrup["slug"] for syrup in options["syrups"]}
