"""Grade 10 Bookkeeping: combined cash and credit transactions of a sole trader.

For each transaction the learner names the subsidiary journal (CRJ, CPJ, PCJ, DJ, DAJ, CJ,
CAJ or GJ), the account debited, the account credited and the amount, as in the DBE
Annual Teaching Plan's combined cash and credit work (term 1 weeks 9-10, term 2 weeks 1-3).
"""
from __future__ import annotations

import random
from decimal import Decimal

from ..accounts import CHART
from ..curriculum import CapsPlacement, place
from . import register
from ._g10 import (BUSINESSES, CAPS_SRC, CREDITORS, DEBTORS, MONTHS, SOURCE_CAPS, FieldsDrill,
                   Num, Pick, month_year, rands)

JOURNALS = ("Cash Receipts Journal", "Cash Payments Journal", "Petty Cash Journal",
            "Debtors Journal", "Debtors Allowances Journal", "Creditors Journal",
            "Creditors Allowances Journal", "General Journal")

# journal -> [(text template, debit, credit, (lo, hi, step))]
POOL = {
    "Cash Receipts Journal": [
        ("Cash sales of goods, R{amt} (give the selling price entry)", "bank", "sales",
         (3000, 30000, 50)),
        ("Received R{amt} from debtor {debtor} in settlement of the account", "bank",
         "debtors_control", (800, 12000, 10)),
        ("Received rent of R{amt} from the tenant", "bank", "rent_income", (3000, 12000, 50)),
        ("{owner} deposited R{amt} into the business bank account as additional capital",
         "bank", "capital", (10000, 80000, 1000)),
    ],
    "Cash Payments Journal": [
        ("Paid {creditor} R{amt} by EFT on account", "creditors_control", "bank",
         (1000, 20000, 10)),
        ("Bought trading stock by EFT, R{amt}", "trading_stock", "bank", (2000, 25000, 50)),
        ("Paid wages by EFT, R{amt}", "salaries", "bank", (4000, 30000, 50)),
        ("{owner} withdrew R{amt} from the bank for personal use", "drawings", "bank",
         (1000, 8000, 50)),
    ],
    "Petty Cash Journal": [
        ("Paid R{amt} from petty cash for stationery", "stationery", "petty_cash",
         (40, 600, 5)),
        ("Paid a casual worker R{amt} from petty cash for cleaning the shop", "salaries",
         "petty_cash", (100, 800, 10)),
    ],
    "Debtors Journal": [
        ("Sold goods on credit to {debtor}, R{amt} (give the selling price entry)",
         "debtors_control", "sales", (1000, 18000, 10)),
    ],
    "Debtors Allowances Journal": [
        ("{debtor} returned goods bought on credit, R{amt} (give the selling price entry)",
         "debtors_allowances", "debtors_control", (200, 3000, 10)),
    ],
    "Creditors Journal": [
        ("Bought trading stock on credit from {creditor}, R{amt}", "trading_stock",
         "creditors_control", (2000, 25000, 10)),
        ("Bought shop equipment on credit from {creditor}, R{amt}", "equipment",
         "creditors_control", (3000, 30000, 50)),
    ],
    "Creditors Allowances Journal": [
        ("Returned damaged trading stock to {creditor}, R{amt}", "creditors_control",
         "trading_stock", (200, 3000, 10)),
    ],
    "General Journal": [
        ("Wrote off the account of debtor {debtor} as irrecoverable, R{amt}", "bad_debts",
         "debtors_control", (300, 4000, 10)),
        ("{owner} took trading stock for personal use, R{amt}", "drawings", "trading_stock",
         (200, 3000, 10)),
        ("{creditor} charged interest on the overdue account, R{amt}", "interest_expense",
         "creditors_control", (50, 900, 5)),
    ],
}
ACCOUNTS = sorted({a for rows in POOL.values() for _, dr, cr, _ in rows for a in (dr, cr)},
                  key=lambda a: CHART[a].name)
NAMES = tuple(CHART[a].name for a in ACCOUNTS)


class CombinedTransactionsDrill(FieldsDrill):
    id = "g10-combined-transactions"
    topic = "Bookkeeping of a sole trader"
    title = "Combined cash and credit transactions"

    def build(self, seed: int):
        rng = random.Random(seed)
        owner, business, town = rng.choice(BUSINESSES)
        month = rng.choice(MONTHS)
        journals = rng.sample(JOURNALS, 6)
        days = sorted(rng.sample(range(1, 29), 6))
        items, rows = [], []
        for i, (journal, day) in enumerate(zip(journals, days)):
            tpl, dr, cr, (lo, hi, step) = rng.choice(POOL[journal])
            amt = Decimal(rng.randrange(lo, hi + 1, step))
            text = tpl.format(owner=owner, debtor=rng.choice(DEBTORS),
                              creditor=rng.choice(CREDITORS), amt=rands(amt).removeprefix("R"))
            label = f"{i + 1}. {day} {month_year(month)}: {text}"
            rows.append((label, journal, dr, cr, amt))
            items += [Pick(f"j{i + 1}", f"{label}: journal", JOURNALS, journal),
                      Pick(f"d{i + 1}", f"{i + 1}. Account debited", NAMES, CHART[dr].name),
                      Pick(f"c{i + 1}", f"{i + 1}. Account credited", NAMES, CHART[cr].name),
                      Num(f"a{i + 1}", f"{i + 1}. Amount", amt)]
        notes = ("Money in goes in the CRJ and money out of the bank in the CPJ; small cash "
                 "payments from the petty cash box go in the PCJ. Credit sales and returns by "
                 "debtors go in the DJ and DAJ; credit purchases and returns to creditors in the CJ "
                 "and CAJ. Anything with no cash and no credit invoice or credit note (bad debts, "
                 "drawings of stock, interest charged on overdue accounts) goes in the GJ. Under "
                 "the perpetual inventory system a sale also has a cost of sales entry, which this "
                 "drill leaves out.")
        q = self.question(seed, f"For each transaction of {business}, choose the journal it is "
                          "recorded in, the account debited, the account credited and the amount.",
                          [("Business", f"{business}, {town}"), ("Owner", owner),
                           ("Month", month_year(month)),
                           ("Inventory system", "Perpetual")], items, notes, SOURCE_CAPS)
        return q, items


DRILL = register(CombinedTransactionsDrill())
place(DRILL.id, CapsPlacement(10, 2, 1, "Bookkeeping of a sole trader: combined cash and credit "
                              "transactions (CRJ, CPJ, PCJ, DJ, DAJ, CJ, CAJ, GJ)", CAPS_SRC))
