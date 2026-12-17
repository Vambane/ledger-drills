"""Grade 10 Accounting concepts: classify accounts and give their normal balance.

The correct answers come from the chart of accounts, not from a stored key.
"""
from __future__ import annotations

import random

from ..accounts import CHART, Kind
from ..curriculum import CapsPlacement, place
from . import register
from ._g10 import BUSINESSES, CAPS_SRC, SOURCE_CAPS, FieldsDrill, Pick

ELEMENTS = ("Asset", "Liability", "Owner's equity", "Income", "Expense")
KIND_NAME = {Kind.ASSET: "Asset", Kind.LIABILITY: "Liability", Kind.EQUITY: "Owner's equity",
             Kind.INCOME: "Income", Kind.EXPENSE: "Expense"}
POOL = ["bank", "trading_stock", "debtors_control", "equipment", "vehicles", "fixed_deposit",
        "creditors_control", "loan", "capital", "drawings", "sales", "rent_income",
        "interest_income", "commission_income", "cost_of_sales", "bad_debts", "salaries",
        "insurance", "telephone", "stationery", "accrued_expenses", "income_received_in_advance",
        "expenses_prepaid", "accrued_income", "consumable_stores_on_hand", "debtors_allowances",
        "petty_cash"]


class AccountingConceptsDrill(FieldsDrill):
    id = "g10-accounting-concepts"
    topic = "Accounting concepts"
    title = "Accounting concepts: elements and normal balances"

    def build(self, seed: int):
        rng = random.Random(seed)
        _, business, town = rng.choice(BUSINESSES)
        items = []
        for i, acc_id in enumerate(rng.sample(POOL, 5)):
            acc = CHART[acc_id]
            items.append(Pick(f"e{i + 1}", f"{acc.name}: element", ELEMENTS, KIND_NAME[acc.kind]))
            items.append(Pick(f"b{i + 1}", f"{acc.name}: normal balance", ("Debit", "Credit"),
                              acc.normal_side.capitalize()))
        notes = ("Assets and expenses normally have debit balances; liabilities, owner's equity "
                 "and income normally have credit balances. Drawings reduce owner's equity, so "
                 "they have a debit balance; debtors allowances reduce sales income, so they have "
                 "a debit balance too.")
        q = self.question(seed, f"For each account in the books of {business}, choose the "
                          "accounting element it belongs to and the side of its normal balance.",
                          [("Business", f"{business}, {town}")], items, notes, SOURCE_CAPS)
        return q, items


DRILL = register(AccountingConceptsDrill())
place(DRILL.id, CapsPlacement(10, 1, 1, "Financial accounting of a sole trader: accounting "
                              "concepts (assets, liabilities, equity, income, expenses, debit, "
                              "credit)", CAPS_SRC))
