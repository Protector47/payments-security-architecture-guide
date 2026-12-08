from decimal import Decimal

import pytest

from paysec.money import Money, MoneyError, apply_rate, parse_amount


@pytest.mark.parametrize("value,cur,minor", [
    ("10", "PKR", 1000), ("10.5", "USD", 1050), ("0.01", "USD", 1),
    ("1500", "JPY", 1500), ("1.234", "KWD", 1234),
])
def test_parse_ok(value, cur, minor):
    assert parse_amount(value, cur) == Money(minor, cur)


@pytest.mark.parametrize("value,cur", [
    ("0", "USD"), ("-5", "USD"), ("1e3", "USD"), ("10.001", "USD"), ("1.5", "JPY"),
    ("", "USD"), (".5", "USD"), ("1..2", "USD"), ("\u0661\u0660", "USD"), ("10", "XXX"),
    ("+5", "USD"), (" 5", "USD"),
])
def test_parse_rejects(value, cur):
    with pytest.raises(MoneyError):
        parse_amount(value, cur)


def test_json_number_rejected():
    with pytest.raises(MoneyError):
        parse_amount(10.1, "USD")


def test_no_float_or_bool_amounts():
    with pytest.raises(MoneyError):
        Money(10.0, "USD")
    with pytest.raises(MoneyError):
        Money(True, "USD")


def test_currency_mismatch():
    with pytest.raises(MoneyError):
        Money(100, "USD") + Money(100, "PKR")


def test_range_ceiling():
    with pytest.raises(MoneyError):
        Money(10**16, "USD")


def test_convert_rounds_once_half_even():
    # 1.00 USD at 278.125 PKR -> 278.125 -> 278.12 (half even)
    assert apply_rate(Money(100, "USD"), Decimal("278.125"), "PKR") == Money(27812, "PKR")
    assert apply_rate(Money(100, "USD"), Decimal("278.135"), "PKR") == Money(27814, "PKR")


def test_display():
    assert Money(1234, "KWD").display() == "1.234 KWD"
