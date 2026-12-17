"""Grade 10 Cash journals (CRJ and CPJ): analyse cash transactions into debit and credit.

Perpetual inventory: a cash sale gives two lines, the selling price and the cost of the goods.
"""
from __future__ import annotations

import random
from decimal import Decimal

from ..curriculum import CapsPlacement, place
from ..engine import JournalEntry
from ..money import money
from . import register
from ._g10 import (BUSINESSES, CAPS_SRC, CREDITORS, DEBTORS, MONTHS, SOURCE_CAPS, JournalDrill,
                   month_year, rands)

DISTRACTORS = ["sales", "cost_of_sales", "trading_stock", "debtors_control", "creditors_control",
               "capital", "drawings", "rent_income", "bank", "salaries", "equipment", "telephone",
               "petty_cash", "interest_income"]


def _receipts(rng, owner, markup):
    cost = Decimal(rng.randrange(4000, 30000, 100))
    sell = money(cost * (100 + markup) / 100)
    d = rng.choice(DEBTORS)
    return [
        [(f"Cash sales {rands(sell)} (cost price {rands(cost)}): selling price", "bank", "sales",
          sell), ("Same cash sales: cost of the goods sold", "cost_of_sales", "trading_stock",
                  cost)],
        [(f"Received {rands(a)} from debtor {d} on account", "bank", "debtors_control", a)
         for a in [Decimal(rng.randrange(800, 9000, 10))]],
        [(f"{owner} increased capital by depositing {rands(a)}", "bank", "capital", a)
         for a in [Decimal(rng.randrange(10000, 60000, 1000))]],
        [(f"Received rent of {rands(a)} from the tenant", "bank", "rent_income", a)
         for a in [Decimal(rng.randrange(3000, 12000, 250))]],
        [(f"Interest of {rands(a)} received on the fixed deposit", "bank", "interest_income", a)
         for a in [Decimal(rng.randrange(300, 3000, 10))]],
    ]


def _payments(rng, owner):
    c = rng.choice(CREDITORS)
    r = lambda lo, hi, step: Decimal(rng.randrange(lo, hi, step))  # noqa: E731
    return [
        [(f"Paid {c} {rands(a)} on account by EFT", "creditors_control", "bank", a)
         for a in [r(2000, 20000, 50)]],
        [(f"Bought trading stock by EFT, {rands(a)}", "trading_stock", "bank", a)
         for a in [r(3000, 25000, 100)]],
        [(f"Paid wages of {rands(a)}", "salaries", "bank", a) for a in [r(4000, 20000, 100)]],
        [(f"Paid the telephone account, {rands(a)}", "telephone", "bank", a)
         for a in [r(400, 2500, 5)]],
        [(f"{owner} withdrew {rands(a)} for personal use", "drawings", "bank", a)
         for a in [r(1000, 8000, 100)]],
        [(f"Bought a cash register by EFT, {rands(a)}", "equipment", "bank", a)
         for a in [r(3000, 15000, 250)]],
        [(f"Cashed a cheque of {rands(a)} to start the petty cash imprest", "petty_cash", "bank",
          a) for a in [r(500, 2000, 100)]],
    ]


class CashJournalsDrill(JournalDrill):
    id = "g10-cash-journals"
    topic = "Cash Receipts and Cash Payments Journals"
    title = "Cash journals: CRJ and CPJ"

    def build(self, seed: int):
        rng = random.Random(seed)
        owner, business, town = rng.choice(BUSINESSES)
        month = rng.choice(MONTHS)
        markup = rng.choice([25, 40, 50, 60, 75, 100])
        rec, pay = _receipts(rng, owner, markup), _payments(rng, owner)
        groups = [rec[0]] + rng.sample(rec[1:], 2) + rng.sample(pay, 3)
        days = sorted(rng.sample(range(1, 29), len(groups)))
        order = rng.sample(range(len(groups)), len(groups))
        texts, model = [], []
        for day, gi in zip(days, order):
            for text, dr, cr, amt in groups[gi]:
                date = f"{day} {month_year(month)}"
                texts.append(f"{date}: {text}.")
                model.append(JournalEntry(date, dr, cr, amt, text))
        notes = ("Money received is recorded in the CRJ: Bank is debited and the source of the "
                 "money credited. Money paid is recorded in the CPJ: Bank is credited and the "
                 "account the money was spent on debited. Under the perpetual system each sale "
                 f"also moves the cost of the goods from Trading stock to Cost of sales; with a "
                 f"{markup}% mark-up, cost = selling price x 100/{100 + markup}.")
        q = self.question(seed, f"Record these cash transactions of {business} as they would be "
                          "posted from the CRJ and CPJ to the General Ledger. Give the account "
                          "debited, the account credited and the amount for each line.",
                          [("Business", f"{business}, {town}"), ("Owner", owner),
                           ("Inventory system", "Perpetual"), ("Mark-up on cost", f"{markup}%")],
                          texts, model, DISTRACTORS, notes, SOURCE_CAPS)
        return q, model


DRILL = register(CashJournalsDrill())
place(DRILL.id, CapsPlacement(10, 1, 1, "Financial accounting of a sole trader: recording of cash "
                              "transactions (CRJ, CPJ) and posting to the General Ledger",
                              CAPS_SRC))
