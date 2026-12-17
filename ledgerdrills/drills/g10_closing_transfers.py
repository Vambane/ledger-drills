"""Grade 10 Closing transfers: close nominal accounts to the Trading account, Profit and loss
and Capital. The ledger engine checks that the final accounts close to nil."""
from __future__ import annotations

import random
from decimal import Decimal

from ..accounts import CHART
from ..curriculum import CapsPlacement, place
from ..engine import JournalEntry, Ledger
from ..money import money
from . import register
from ._g10 import BUSINESSES, CAPS_SRC, SOURCE_CAPS, JournalDrill, rands

EXPENSES = ["salaries", "rent_expense", "insurance", "telephone", "advertising",
            "water_and_electricity", "depreciation", "bank_charges", "stationery"]
INCOMES = ["rent_income", "interest_income", "commission_income"]
YE = "28 February 2027"


class ClosingTransfersDrill(JournalDrill):
    id = "g10-closing-transfers"
    topic = "Final accounts and closing transfers"
    title = "Closing transfers"

    def build(self, seed: int):
        rng = random.Random(seed)
        owner, business, town = rng.choice(BUSINESSES)
        markup = rng.choice([40, 50, 60, 75, 100])
        r = lambda lo, hi, step: Decimal(rng.randrange(lo, hi, step))  # noqa: E731
        cost = r(300000, 900000, 1000)
        sales = money(cost * (100 + markup) / 100)
        allow = r(2000, 15000, 100)
        income = rng.choice(INCOMES)
        expenses = rng.sample(EXPENSES, 3)
        balances = {"sales": -(sales + allow), "debtors_allowances": allow,
                    "cost_of_sales": cost, income: -r(5000, 40000, 100), "drawings": r(20000, 90000, 500)}
        budget = (sales - cost) * Decimal("0.5")
        for e in expenses:
            balances[e] = Decimal(int(budget * rng.randrange(15, 32) / 100))
        ledger = Ledger()
        for acc, bal in balances.items():   # opening balances against Bank
            ledger.post(JournalEntry(YE, acc, "bank", bal) if bal > 0
                        else JournalEntry(YE, "bank", acc, -bal))

        lines: list[tuple[str, JournalEntry]] = []

        def close(text, dr, cr, amt):
            entry = JournalEntry(YE, dr, cr, amt, text)
            ledger.post(entry)
            lines.append((text, entry))

        close("Close Debtors allowances off against Sales", "sales", "debtors_allowances", allow)
        close("Close Sales to the Trading account", "sales", "trading_account",
              -ledger.balance("sales"))
        close("Close Cost of sales to the Trading account", "trading_account", "cost_of_sales",
              ledger.balance("cost_of_sales"))
        close("Transfer the gross profit to Profit and loss", "trading_account",
              "profit_and_loss", -ledger.balance("trading_account"))
        close(f"Close {CHART[income].name} to Profit and loss", income, "profit_and_loss",
              -ledger.balance(income))
        for e in expenses:
            close(f"Close {CHART[e].name} to Profit and loss", "profit_and_loss", e,
                  ledger.balance(e))
        close("Transfer the net profit to Capital", "profit_and_loss", "capital",
              -ledger.balance("profit_and_loss"))
        close("Close Drawings to Capital", "capital", "drawings", ledger.balance("drawings"))
        nominal = ["sales", "debtors_allowances", "cost_of_sales", income, "trading_account",
                   "profit_and_loss", "drawings", *expenses]
        assert all(ledger.balance(a) == 0 for a in nominal)
        model = [e for _, e in lines]
        texts = [f"{i + 1}. {t}." for i, (t, _) in enumerate(lines)]
        facts = [("Business", f"{business}, {town}"), ("Year end", YE)] + [
            (CHART[a].name, rands(abs(b))) for a, b in balances.items()]
        notes = ("Close Debtors allowances against Sales first, then close net sales and cost of "
                 f"sales to the Trading account; its balance is the gross profit "
                 f"({rands(sales - cost)}), transferred to Profit and loss. Close other income and "
                 "the expenses to Profit and loss; its balance is the net profit, transferred to "
                 "Capital. Finally close Drawings to Capital.")
        q = self.question(seed, f"The pre-closing balances of {business} are given (all "
                          "adjustments done). Record the closing transfers in the General "
                          "Journal, one line per transfer.", facts, texts, model,
                          ["capital", "trading_account", "profit_and_loss"], notes, SOURCE_CAPS)
        return q, model


DRILL = register(ClosingTransfersDrill())
place(DRILL.id, CapsPlacement(10, 2, 1, "Financial accounting of a sole trader: final accounts "
                              "(Trading account, Profit and loss account) and closing transfers",
                              CAPS_SRC))
