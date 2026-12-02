"""Card number helpers. Card numbers are only checked, never stored or logged."""

MIN_CARD_DIGITS = 12
MAX_CARD_DIGITS = 19


def normalize_card_number(raw: str) -> str:
    """Remove spaces and dashes: "4242 4242-4242 4242" -> "4242424242424242"."""
    return "".join(ch for ch in raw if ch not in " -")


def is_luhn_valid(number: str) -> bool:
    """True if `number` is 12-19 digits and passes the Luhn checksum."""
    if not number.isdigit() or not MIN_CARD_DIGITS <= len(number) <= MAX_CARD_DIGITS:
        return False
    total = 0
    for index, char in enumerate(reversed(number)):
        digit = int(char)
        if index % 2 == 1:
            digit = sum(divmod(digit * 2, 10))  # double it and add its digits: 7 -> 14 -> 1 + 4 = 5
        total += digit
    return total % 10 == 0
