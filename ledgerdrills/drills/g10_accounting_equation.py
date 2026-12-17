"""Grade 10 Accounting equation: effect of transactions on assets, owner's equity and liabilities.

Effects are worked out from the journal entries and the chart of accounts, not stored.
"""
from __future__ import annotations

import random
from decimal import Decimal

from ..accounts import CHART, Kind
from ..curriculum import CapsPlacement, place
from ..engine import JournalEntry
from ..money import money
from . import register
from ._g10 import BUSINESSES, CAPS_SRC, CREDITORS, DEBTORS, SOURCE_CAPS, FieldsDrill, Num, rands


def effect(entries: list[JournalEntry]) -> tuple[Decimal, Decimal, Decimal]:
    """(assets, owner's equity, liabilities) change for the entries of one transaction."""
    a = e = l = Decimal("0")
    for entry in entries:
        for acc_id, sign in ((entry.debit, 1), (entry.credit, -1)):
            kind, amt = CHART[acc_id].kind, money(entry.amount) * sign
            if kind == Kind.ASSET:
                a += amt
            elif kind == Kind.LIABILITY:
                l -= amt
            else:   # equity, income and expenses all sit in owner's equity
                e -= amt
    assert a == e + l
    return a, e, l


def _pool(rng, owner, markup):
    r = lambda lo, hi, step: Decimal(rng.randrange(lo, hi, step))  # noqa: E731
    J = lambda dr, cr, amt: JournalEntry("", dr, cr, amt)  # noqa: E731
    cost = r(2000, 20000, 100)
    sell = money(cost * (100 + markup) / 100)
    items = [
        (f"{owner} deposited {rands(a)} as additional capital", [J("bank", "capital", a)])
        for a in [r(10000, 80000, 1000)]]
    items += [
        (f"Bought equipment on credit from {rng.choice(CREDITORS)}, {rands(a)}",
         [J("equipment", "creditors_control", a)]) for a in [r(3000, 30000, 500)]]
    items += [(f"Paid {rng.choice(CREDITORS)} {rands(a)} on account",
               [J("creditors_control", "bank", a)]) for a in [r(1000, 15000, 50)]]
    items.append((f"Sold goods for cash, {rands(sell)} (cost price {rands(cost)})",
                  [J("bank", "sales", sell), J("cost_of_sales", "trading_stock", cost)]))
    items += [(f"Paid salaries, {rands(a)}", [J("salaries", "bank", a)])
              for a in [r(5000, 25000, 100)]]
    items += [(f"{owner} took trading stock for personal use, {rands(a)}",
               [J("drawings", "trading_stock", a)]) for a in [r(300, 3000, 10)]]
    items += [(f"Received rent, {rands(a)}", [J("bank", "rent_income", a)])
              for a in [r(2000, 10000, 50)]]
    items += [(f"Received {rands(a)} from debtor {rng.choice(DEBTORS)}",
               [J("bank", "debtors_control", a)]) for a in [r(500, 8000, 10)]]
    items += [(f"Recorded depreciation on equipment, {rands(a)}",
               [J("depreciation", "acc_dep_equipment", a)]) for a in [r(1000, 9000, 50)]]
    items += [(f"Obtained a loan from the bank, {rands(a)}", [J("bank", "loan", a)])
              for a in [r(20000, 100000, 1000)]]
    items += [(f"{rng.choice(CREDITORS)} charged interest on an overdue account, {rands(a)}",
               [J("interest_expense", "creditors_control", a)]) for a in [r(50, 900, 5)]]
    return items


class AccountingEquationDrill(FieldsDrill):
    id = "g10-accounting-equation"
    topic = "Accounting equation"
    title = "Accounting equation: effect of transactions"

    def build(self, seed: int):
        rng = random.Random(seed)
        owner, business, town = rng.choice(BUSINESSES)
        markup = rng.choice([25, 50, 60, 75, 100])
        items = []
        for i, (text, entries) in enumerate(rng.sample(_pool(rng, owner, markup), 4)):
            a, e, l = effect(entries)
            items += [Num(f"a{i + 1}", f"{i + 1}. {text}: effect on assets", a),
                      Num(f"e{i + 1}", f"{i + 1}. {text}: effect on owner's equity", e),
                      Num(f"l{i + 1}", f"{i + 1}. {text}: effect on liabilities", l)]
        notes = ("Assets = owner's equity + liabilities after every transaction. Income raises "
                 "owner's equity; expenses and drawings lower it. A cash sale raises Bank by the "
                 "selling price and lowers Trading stock by the cost, so assets and equity both "
                 "rise by the profit. Accumulated depreciation lowers assets.")
        q = self.question(seed, f"Show the effect of each transaction of {business} on the "
                          "accounting equation. Type a decrease as a negative amount and 0 for no "
                          "effect.", [("Business", f"{business}, {town}"),
                                      ("Inventory system", "Perpetual")], items, notes, SOURCE_CAPS)
        return q, items


DRILL = register(AccountingEquationDrill())
place(DRILL.id, CapsPlacement(10, 1, 1, "Accounting equation: analysis of transactions of a sole "
                              "trader", CAPS_SRC))
