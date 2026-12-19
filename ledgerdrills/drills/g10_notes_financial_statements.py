"""Grade 10 Notes to the financial statements of a sole trader.

The 2023/24 DBE Grade 10 Annual Teaching Plan (term 3) lists the notes: fixed assets, inventories,
trade and other receivables, cash and cash equivalents, owner's equity, and trade and other
payables. This drill covers the fixed asset note, the owner's equity note and where items go.
"""
from __future__ import annotations

import random
from decimal import Decimal

from ..curriculum import CapsPlacement, place
from ..money import money
from . import register
from ._g10 import BUSINESSES, MONTHS, MTG_SRC, SOURCE_MTG, FieldsDrill, Num, Pick, rands, val

NOTES = ("Inventories", "Trade and other receivables", "Cash and cash equivalents",
         "Trade and other payables")
PLACES = [("Consumable stores on hand", "Inventories"),
          ("Expenses prepaid", "Trade and other receivables"),
          ("Accrued income (income receivable)", "Trade and other receivables"),
          ("Petty cash", "Cash and cash equivalents"),
          ("Cash float", "Cash and cash equivalents"),
          ("Accrued expenses (expenses payable)", "Trade and other payables"),
          ("Income received in advance", "Trade and other payables"),
          ("Trading stock", "Inventories")]


class NotesFinancialStatementsDrill(FieldsDrill):
    id = "g10-notes-financial-statements"
    topic = "Financial statements"
    title = "Notes to the financial statements"

    def build(self, seed: int):
        rng = random.Random(seed)
        owner, business, town = rng.choice(BUSINESSES)
        r = lambda lo, hi, step: Decimal(rng.randrange(lo, hi, step))  # noqa: E731
        cost = r(80000, 300000, 1000)
        acc_open = (cost * rng.randrange(20, 50) / 100).quantize(Decimal(1))
        addition = r(10000, 60000, 500)
        month_i = rng.randrange(1, 11)        # bought in MONTHS[month_i], 1st of the month
        months = 12 - month_i
        rate = rng.choice([10, 15, 20, 25])
        dep_old = money(cost * rate / 100)
        dep_new = money(addition * rate / 100 * months / 12)
        dep = dep_old + dep_new
        cv_open = cost - acc_open
        cv_close = cv_open + addition - dep
        cap_open = r(150000, 500000, 1000)
        extra = r(0, 50000, 5000)
        profit = r(60000, 250000, 10)
        drawings = r(30000, 90000, 100)
        cap_close = cap_open + extra + profit - drawings
        places = rng.sample(PLACES, 4)
        dv = lambda v: val(v, "dep", dep)  # noqa: E731
        items = [
            Num("cv_open", "Equipment: carrying value at the start of the year", cv_open),
            Num("dep_new", "Depreciation on the new equipment", dep_new),
            Num("dep", "Depreciation on equipment for the year", dep,
                compute=lambda v: dep_old + val(v, "dep_new", dep_new)),
            Num("cost_close", "Equipment: cost at the end of the year", cost + addition),
            Num("acc_close", "Equipment: accumulated depreciation at the end of the year",
                acc_open + dep, compute=lambda v: acc_open + dv(v)),
            Num("cv_close", "Equipment: carrying value at the end of the year", cv_close,
                marks=2, compute=lambda v: val(v, "cv_open", cv_open) + addition - dv(v)),
            Num("cap_close", "Owner's equity note: capital at the end of the year", cap_close,
                marks=2),
        ]
        items += [Pick(f"n{i + 1}", f"In which note is '{name}' shown?", NOTES, note)
                  for i, (name, note) in enumerate(places)]
        month = MONTHS[month_i]
        facts = [("Business", f"{business}, {town}"), ("Year", "1 March 2026 to 28 February 2027"),
                 ("Equipment at cost (1 March 2026)", rands(cost)),
                 ("Accumulated depreciation on equipment (1 March 2026)", rands(acc_open)),
                 ("New equipment bought", f"{rands(addition)} on 1 {month} 2026"
                  if month not in ("January", "February") else
                  f"{rands(addition)} on 1 {month} 2027"),
                 ("Depreciation", f"{rate}% p.a. on cost (straight line)"),
                 ("Capital (1 March 2026)", rands(cap_open)),
                 ("Additional capital contributed by " + owner, rands(extra)),
                 ("Net profit for the year", rands(profit)), ("Drawings", rands(drawings))]
        notes = (f"Depreciation on cost: old equipment {rands(cost)} x {rate}% for the full year; "
                 f"new equipment {rands(addition)} x {rate}% x {months}/12 for the months owned. "
                 "Carrying value at the end = carrying value at the start + additions - "
                 "depreciation. Owner's equity: opening capital + capital contributed + net "
                 "profit - drawings. Stock and consumables are inventories; prepaid expenses and "
                 "accrued income are receivables; petty cash and the cash float are cash and cash "
                 "equivalents; accrued expenses and income received in advance are payables.")
        q = self.question(seed, f"Prepare figures for the notes to the Balance Sheet of {business} "
                          "on 28 February 2027.", facts, items, notes, SOURCE_MTG)
        return q, items


DRILL = register(NotesFinancialStatementsDrill())
place(DRILL.id, CapsPlacement(10, 3, 1, "Financial statements of a sole trader: notes (fixed "
                              "assets, inventories, trade and other receivables, cash and cash "
                              "equivalents, owner's equity, trade and other payables)", MTG_SRC))
