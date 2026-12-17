"""Grade 10 Credit journals (DJ, DAJ, CJ, CAJ): analyse credit transactions (perpetual system)."""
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
               "debtors_allowances", "bank", "stationery", "equipment", "capital"]


class CreditJournalsDrill(JournalDrill):
    id = "g10-credit-journals"
    topic = "Debtors and Creditors Journals"
    title = "Credit journals: DJ, DAJ, CJ and CAJ"

    def build(self, seed: int):
        rng = random.Random(seed)
        owner, business, town = rng.choice(BUSINESSES)
        month = rng.choice(MONTHS)
        markup = rng.choice([25, 40, 50, 60, 75, 100])
        d1, d2 = rng.sample(DEBTORS, 2)
        c1, c2 = rng.sample(CREDITORS, 2)
        r = lambda lo, hi, step: Decimal(rng.randrange(lo, hi, step))  # noqa: E731
        sell = lambda cost: money(cost * (100 + markup) / 100)  # noqa: E731
        sale_cost, ret_cost = r(2000, 15000, 100), r(200, 1500, 20)
        groups = [
            [(f"Sold goods on credit to {d1}, {rands(sell(sale_cost))}: selling price", "debtors_control",
              "sales", sell(sale_cost)),
             ("Same sale: cost of the goods sold", "cost_of_sales", "trading_stock", sale_cost)],
            [(f"{d2} returned goods sold on credit, {rands(sell(ret_cost))}: selling price",
              "debtors_allowances", "debtors_control", sell(ret_cost)),
             ("Same return: cost of the goods returned to stock", "trading_stock",
              "cost_of_sales", ret_cost)],
            [(f"Bought trading stock on credit from {c1}, {rands(a)}", "trading_stock",
              "creditors_control", a) for a in [r(3000, 30000, 50)]],
            [(f"Returned damaged trading stock to {c2}, {rands(a)}", "creditors_control",
              "trading_stock", a) for a in [r(200, 2500, 10)]],
            [(f"Bought stationery on credit from {c2}, {rands(a)}", "stationery",
              "creditors_control", a) for a in [r(300, 2500, 5)]],
            [(f"Bought a computer on credit from {c1}, {rands(a)}", "equipment",
              "creditors_control", a) for a in [r(6000, 20000, 250)]],
        ]
        picks = groups[:2] + rng.sample(groups[2:], 3)
        rng.shuffle(picks)
        days = sorted(rng.sample(range(1, 29), len(picks)))
        texts, model = [], []
        for day, group in zip(days, picks):
            for text, dr, cr, amt in group:
                date = f"{day} {month_year(month)}"
                texts.append(f"{date}: {text}.")
                model.append(JournalEntry(date, dr, cr, amt, text))
        notes = ("DJ: debit Debtors control, credit Sales, and move the cost from Trading stock to "
                 "Cost of sales. DAJ: debit Debtors allowances, credit Debtors control, and put "
                 "the cost back into Trading stock. CJ: debit what was bought, credit Creditors "
                 "control. CAJ: debit Creditors control, credit Trading stock. Cost = selling "
                 f"price x 100/{100 + markup} at a {markup}% mark-up.")
        q = self.question(seed, f"Record these credit transactions of {business} as they would be "
                          "posted from the DJ, DAJ, CJ and CAJ to the General Ledger.",
                          [("Business", f"{business}, {town}"), ("Inventory system", "Perpetual"),
                           ("Mark-up on cost", f"{markup}%")],
                          texts, model, DISTRACTORS, notes, SOURCE_CAPS)
        return q, model


DRILL = register(CreditJournalsDrill())
place(DRILL.id, CapsPlacement(10, 1, 1, "Financial accounting of a sole trader: recording of "
                              "credit transactions (DJ, DAJ, CJ, CAJ) and posting to the ledgers",
                              CAPS_SRC))
