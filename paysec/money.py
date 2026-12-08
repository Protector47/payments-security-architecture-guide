"""Money handling: integer minor units, explicit currency, no floats.

Maps to controls TXN-01 and TXN-02.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, ROUND_HALF_EVEN

# ISO 4217 minor unit exponents for the currencies this example accepts.
# Keep an allow list. Do not accept whatever currency code the client sends.
MINOR_UNITS = {
    "PKR": 2,
    "USD": 2,
    "EUR": 2,
    "GBP": 2,
    "AED": 2,
    "SAR": 2,
    "JPY": 0,
    "KWD": 3,
    "BHD": 3,
}

MAX_MINOR = 10**15  # Hard ceiling. Pick a real per product limit as well.


class MoneyError(ValueError):
    pass


@dataclass(frozen=True)
class Money:
    minor: int
    currency: str

    def __post_init__(self) -> None:
        if not isinstance(self.minor, int) or isinstance(self.minor, bool):
            raise MoneyError("amount must be an integer number of minor units")
        if self.currency not in MINOR_UNITS:
            raise MoneyError(f"currency not allowed: {self.currency!r}")
        if abs(self.minor) > MAX_MINOR:
            raise MoneyError("amount outside allowed range")

    def __add__(self, other: "Money") -> "Money":
        self._same(other)
        return Money(self.minor + other.minor, self.currency)

    def __sub__(self, other: "Money") -> "Money":
        self._same(other)
        return Money(self.minor - other.minor, self.currency)

    def _same(self, other: "Money") -> None:
        if not isinstance(other, Money) or other.currency != self.currency:
            raise MoneyError("currency mismatch")

    def display(self) -> str:
        exp = MINOR_UNITS[self.currency]
        q = Decimal(self.minor).scaleb(-exp)
        return f"{q:.{exp}f} {self.currency}"


def parse_amount(value: str, currency: str) -> Money:
    """Parse a client supplied decimal string into Money.

    Rejects floats, exponents, signs, extra precision, and non ASCII digits.
    A payment amount from a client must be positive. Refunds and reversals
    are separate operations with their own authorization checks.
    """
    if currency not in MINOR_UNITS:
        raise MoneyError(f"currency not allowed: {currency!r}")
    if not isinstance(value, str):
        raise MoneyError("amount must be sent as a string, not a JSON number")
    if not value or not all(c in "0123456789." for c in value) or value.count(".") > 1:
        raise MoneyError("amount must be plain digits with an optional decimal point")
    exp = MINOR_UNITS[currency]
    whole, _, frac = value.partition(".")
    if not whole:
        raise MoneyError("amount needs a whole part")
    if len(frac) > exp:
        raise MoneyError(f"{currency} allows at most {exp} decimal places")
    try:
        d = Decimal(value)
    except InvalidOperation as exc:  # pragma: no cover, guarded above
        raise MoneyError("invalid amount") from exc
    minor = int(d.scaleb(exp))
    if minor <= 0:
        raise MoneyError("amount must be greater than zero")
    return Money(minor, currency)


def apply_rate(amount: Money, rate: Decimal, target: str) -> Money:
    """Convert with an explicit rate and banker's rounding, once, at the end."""
    if not isinstance(rate, Decimal) or rate <= 0:
        raise MoneyError("rate must be a positive Decimal")
    src_exp = MINOR_UNITS[amount.currency]
    dst_exp = MINOR_UNITS[target]
    major = Decimal(amount.minor).scaleb(-src_exp) * rate
    minor = major.scaleb(dst_exp).quantize(Decimal(1), rounding=ROUND_HALF_EVEN)
    return Money(int(minor), target)
