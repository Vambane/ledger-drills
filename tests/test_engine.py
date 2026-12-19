from decimal import Decimal as D

import pytest

from ledgerdrills.engine import JournalEntry, Ledger
from ledgerdrills.money import fmt, parse_money


def test_posting_and_trial_balance():
    led = Ledger().post_all([
        JournalEntry("1", "bank", "capital", D("10000")),
        JournalEntry("2", "equipment", "bank", D("2500.50")),
    ])
    assert led.balance("bank") == D("7499.50")
    assert led.balance("capital") == D("-10000.00")
    assert led.trial_balance() == {"bank": D("7499.50"), "capital": D("-10000.00"),
                                   "equipment": D("2500.50")}
    assert led.is_balanced()


@pytest.mark.parametrize("dr,cr,amt", [("nope", "bank", 1), ("bank", "bank", 1),
                                        ("bank", "capital", 0), ("bank", "capital", -5)])
def test_invalid_entries_raise(dr, cr, amt):
    with pytest.raises(ValueError):
        JournalEntry("1", dr, cr, D(amt))


@pytest.mark.parametrize("text,expected", [
    ("R 12 500,50", D("12500.50")), ("12,500.50", D("12500.50")),
    ("(300)", D("-300.00")), ("", None), ("abc", None), (None, None),
    ("33,33%", D("33.33")), ("33.33 %", D("33.33")), ("-2,5%", D("-2.50")), ("%", None), ("50%%", None),
    ("2,5 : 1", D("2.50")), ("2.5:1", D("2.50")), ("4,2 times", D("4.20")), ("1 time", D("1.00")),
    ("45 days", D("45.00")), ("1 Day", D("1.00")), ("R1 200,00", D("1200.00")), (": 1", None), ("days", None),
    ("1 : 2", None), ("9 750 units", D("9750.00")), ("1 unit", D("1.00")),
])
def test_parse_money(text, expected):
    assert parse_money(text) == expected


def test_fmt():
    assert fmt(D("12500.5")) == "R12 500,50"
    assert fmt(D("-300")) == "-R300,00"
    assert fmt(None) == ""
