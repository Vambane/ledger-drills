"""Grade 10 Budgeting: budget concepts and a simple projected bank balance."""
from __future__ import annotations

import random
from decimal import Decimal

from ..curriculum import CapsPlacement, place
from ..money import money
from . import register
from ._g10 import BUSINESSES, CAPS_SRC, MONTHS, SOURCE_CAPS, FieldsDrill, Num, Pick, rands, val

TYPES = ("Cash budget", "Capital budget", "Zero-based budget", "Long-term budget",
         "Medium-term budget")
POOL = [
    ("A month-by-month plan of the cash the business expects to receive and pay.", "Cash budget"),
    ("A plan for buying new delivery vehicles and shop fittings.", "Capital budget"),
    ("Every expense is planned from nothing and must be justified, not copied from last year.",
     "Zero-based budget"),
    ("A plan of where the business wants to be in ten years, such as three new branches.",
     "Long-term budget"),
    ("A plan covering the next three years, linking yearly targets to the long-term goals.",
     "Medium-term budget"),
]


class BudgetingDrill(FieldsDrill):
    id = "g10-budgeting"
    topic = "Budgeting"
    title = "Budgeting: concepts and projected bank balance"

    def build(self, seed: int):
        rng = random.Random(seed)
        _, business, town = rng.choice(BUSINESSES)
        m = rng.randrange(1, 12)
        prev, month = MONTHS[m - 1], MONTHS[m]
        items = [Pick(f"t{i + 1}", f"{i + 1}. {text}", TYPES, answer)
                 for i, (text, answer) in enumerate(rng.sample(POOL, 3))]
        items.append(Pick("dep", "Is depreciation shown in a cash budget?", ("Yes", "No"), "No"))
        opening = Decimal(rng.randrange(5000, 40000, 100))
        cash_sales = Decimal(rng.randrange(30000, 90000, 500))
        credit_prev = Decimal(rng.randrange(20000, 80000, 1000))
        rate = rng.choice([40, 50, 60, 70, 80])
        purchases = Decimal(rng.randrange(25000, 60000, 500))
        salaries = Decimal(rng.randrange(12000, 30000, 500))
        rent = Decimal(rng.randrange(4000, 12000, 250))
        collect = money(credit_prev * rate / 100)
        receipts = cash_sales + collect
        payments = purchases + salaries + rent
        closing = opening + receipts - payments
        items += [
            Num("collect", f"Expected receipts from debtors in {month}", collect),
            Num("receipts", "Total expected receipts", receipts,
                compute=lambda v: cash_sales + val(v, "collect", collect)),
            Num("payments", "Total expected payments", payments),
            Num("closing", f"Expected bank balance at the end of {month} (overdraft negative)",
                closing, marks=2, compute=lambda v: opening + val(v, "receipts", receipts)
                - val(v, "payments", payments)),
        ]
        notes = ("A cash budget lists only cash coming in and going out, so non-cash items such "
                 f"as depreciation are left out. Debtors pay {rate}% of {prev}'s credit sales in "
                 f"{month}: {rands(credit_prev)} x {rate}% = {rands(collect)}. Closing balance = "
                 "opening balance + receipts - payments.")
        facts = [("Business", f"{business}, {town}"),
                 (f"Bank balance at the start of {month}", rands(opening)),
                 (f"Expected cash sales in {month}", rands(cash_sales)),
                 (f"Credit sales in {prev}", rands(credit_prev)),
                 ("Collection from debtors", f"{rate}% of credit sales, in the month after the sale"),
                 (f"Expected payments to creditors in {month}", rands(purchases)),
                 (f"Expected salaries in {month}", rands(salaries)),
                 (f"Expected rent paid in {month}", rands(rent))]
        q = self.question(seed, f"Answer the budget questions for {business}.", facts, items,
                          notes, SOURCE_CAPS)
        return q, items


DRILL = register(BudgetingDrill())
place(DRILL.id, CapsPlacement(10, 4, 1, "Budgeting: budget concepts (cash, zero-based, capital, "
                              "long-term and medium-term budgets)", CAPS_SRC))
