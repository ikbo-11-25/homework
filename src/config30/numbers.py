"""Keep exact numeric text while normalizing it for YAML readers."""

from dataclasses import dataclass
from unicodedata import decimal


@dataclass(frozen=True)
class Number:
    """Hold a normalized YAML number and its scalar type."""

    text: str
    is_float: bool


def ascii_digits(text: str) -> str:
    """Convert the Unicode decimal digits accepted by the grammar to ASCII."""
    if text.isascii():
        return text
    return "".join(str(decimal(char)) if char.isdecimal() else char
                   for char in text)


def normalize_number(literal: str) -> Number:
    """Normalize an accepted literal without rounding or expanding it."""
    text = ascii_digits(literal).lower()
    sign = "-" if text.startswith("-") else ""
    significand, marker, exponent = text.removeprefix("-").partition("e")
    integer, point, fraction = significand.partition(".")
    whole = integer.lstrip("0") or "0"
    if not (point or marker):
        return Number(sign + whole, False)
    result = f"{sign}{whole}.{fraction or '0'}"
    if marker:
        exp_sign = "-" if exponent.startswith("-") else "+"
        digits = exponent.lstrip("+-").lstrip("0") or "0"
        result += f"e{exp_sign}{digits}"
    return Number(result, True)
