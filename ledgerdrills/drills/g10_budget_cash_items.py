"""Grade 10 Budgeting: cash and non-cash items, and receipts from debtors.

The 2023/24 DBE Grade 10 Annual Teaching Plan (term 4) expects learners to tell cash from
non-cash items and to perform basic budget calculations.
"""
from __future__ import annotations

import random
from decimal import Decimal

from ..curriculum import CapsPlacement, place
from ..money import money
from . import register
from ._g10 import BUSINESSES, CAPS_SRC, MONTHS, SOURCE_CAPS, FieldsDrill, Num, Pick, rands, val

OPTIONS = ("Cash receipt", "Cash payment", "Not in the cash budget")
POOL = [
    ("Depreciation on equipment", "Not in the cash budget"),
    ("Bad debts written off", "Not in the cash budget"),
    ("Goods sold on credit this month", "Not in the cash budget"),
    ("Trading stock taken by the owner for personal use", "Not in the cash budget"),
    ("Trading stock bought on credit this month", "Not in the cash budget"),
    ("Cash received from debtors", "Cash receipt"),
    ("A loan received from the bank", "Cash receipt"),
    ("Rent received from a tenant", "Cash receipt"),
    ("Interest received on a fixed deposit", "Cash receipt"),
    ("Cash withdrawn by the owner for personal use", "Cash payment"),
    ("A new delivery vehicle paid for by EFT", "Cash payment"),
    ("Payments to creditors", "Cash payment"),
    ("Salaries paid to employees", "Cash payment"),
]


class BudgetCashItemsDrill(FieldsDrill):
    id = "g10-budget-cash-items"
    topic = "Budgeting"
    title = "Budgeting: cash and non-cash items"

    def build(self, seed: int):
        rng = random.Random(seed)
        _, business, town = rng.choice(BUSINESSES)
        picks = rng.sample(POOL, 6)
        items = [Pick(f"i{i + 1}", f"{i + 1}. {text}", OPTIONS, answer)
                 for i, (text, answer) in enumerate(picks)]
        m = rng.randrange(2, 12)
        two_back, one_back, month = MONTHS[m - 2], MONTHS[m - 1], MONTHS[m]
        s2, s1 = Decimal(rng.randrange(20000, 90000, 1000)), Decimal(rng.randrange(20000, 90000,
                                                                                   1000))
        a, b = rng.choice([(60, 30), (50, 40), (70, 25), (40, 50)])
        from_s1, from_s2 = money(s1 * a / 100), money(s2 * b / 100)
        purchases = Decimal(rng.randrange(20000, 70000, 1000))
        pay_pct = rng.choice([50, 60, 75, 80])
        pay = money(purchases * pay_pct / 100)
        items += [
            Num("s1", f"Received in {month} from {one_back}'s credit sales", from_s1),
            Num("s2", f"Received in {month} from {two_back}'s credit sales", from_s2),
            Num("debtors", f"Total expected receipts from debtors in {month}", from_s1 + from_s2,
                compute=lambda v: val(v, "s1", from_s1) + val(v, "s2", from_s2)),
            Num("creditors", f"Expected payment to creditors in {month}", pay),
        ]
        facts = [("Business", f"{business}, {town}"),
                 (f"Credit sales in {two_back}", rands(s2)),
                 (f"Credit sales in {one_back}", rands(s1)),
                 ("Collection from debtors", f"{a}% in the month after the sale, {b}% in the "
                  f"second month after the sale; the rest is written off"),
                 (f"Credit purchases of stock in {one_back}", rands(purchases)),
                 ("Payment to creditors", f"{pay_pct}% of credit purchases in the month after "
                  "the purchase")]
        notes = ("A cash budget shows only money coming in and going out. Depreciation, bad "
                 "debts, credit sales and credit purchases are not cash, so they are left out; the "
                 "cash shows up later, when debtors pay or the business pays its creditors. "
                 f"Receipts in {month}: {a}% of {one_back}'s credit sales plus {b}% of "
                 f"{two_back}'s.")
        q = self.question(seed, f"Answer the cash budget questions for {business}.", facts, items,
                          notes, SOURCE_CAPS)
        return q, items


DRILL = register(BudgetCashItemsDrill())
place(DRILL.id, CapsPlacement(10, 4, 1, "Budgeting: cash and non-cash items and basic budget "
                              "calculations (receipts from debtors, payments to creditors)",
                              CAPS_SRC))
