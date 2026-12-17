"""Grade 10 Balance Sheet of a sole trader (statement of financial position)."""
from __future__ import annotations

import random
from decimal import Decimal

from ..curriculum import CapsPlacement, place
from . import register
from ._g10 import BUSINESSES, MTG_SRC, SOURCE_MTG, FieldsDrill, Num, rands, val


class BalanceSheetDrill(FieldsDrill):
    id = "g10-balance-sheet"
    topic = "Financial statements"
    title = "Balance Sheet of a sole trader"

    def build(self, seed: int):
        rng = random.Random(seed)
        owner, business, town = rng.choice(BUSINESSES)
        r = lambda lo, hi, step: Decimal(rng.randrange(lo, hi, step))  # noqa: E731
        f = {"Equipment at cost": r(80000, 250000, 1000),
             "Accumulated depreciation on equipment": r(20000, 70000, 10),
             "Vehicles at cost": r(150000, 450000, 1000),
             "Accumulated depreciation on vehicles": r(30000, 140000, 10),
             "Trading stock": r(40000, 180000, 10), "Consumable stores on hand": r(300, 3000, 10),
             "Debtors control": r(15000, 90000, 10), "Expenses prepaid": r(500, 6000, 10),
             "Accrued income": r(500, 5000, 10), "Bank": r(5000, 60000, 10),
             "Petty cash": r(500, 2500, 100), "Loan (repayable after 2030)": r(50000, 200000, 1000),
             "Creditors control": r(15000, 80000, 10), "Accrued expenses": r(500, 8000, 10),
             "Income received in advance": r(500, 9000, 10),
             "Net profit for the year": r(60000, 250000, 10), "Drawings": r(30000, 90000, 100)}
        tangible = (f["Equipment at cost"] - f["Accumulated depreciation on equipment"]
                    + f["Vehicles at cost"] - f["Accumulated depreciation on vehicles"])
        inv = f["Trading stock"] + f["Consumable stores on hand"]
        rec = f["Debtors control"] + f["Expenses prepaid"] + f["Accrued income"]
        cash = f["Bank"] + f["Petty cash"]
        ca = inv + rec + cash
        ta = tangible + ca
        ncl = f["Loan (repayable after 2030)"]
        cl = f["Creditors control"] + f["Accrued expenses"] + f["Income received in advance"]
        equity = ta - ncl - cl
        cap_open = equity - f["Net profit for the year"] + f["Drawings"]
        if cap_open <= 0:   # keep the opening capital realistic
            f["Loan (repayable after 2030)"] = ncl = max(Decimal(10000), ncl + cap_open - 50000)
            equity = ta - ncl - cl
            cap_open = equity - f["Net profit for the year"] + f["Drawings"]
        items = [
            Num("tangible", "Tangible (fixed) assets: carrying value", tangible, marks=2),
            Num("inv", "Inventories", inv),
            Num("rec", "Trade and other receivables", rec, marks=2),
            Num("cash", "Cash and cash equivalents", cash),
            Num("ca", "Total current assets", ca, compute=lambda v: val(v, "inv", inv)
                + val(v, "rec", rec) + val(v, "cash", cash)),
            Num("ta", "Total assets", ta,
                compute=lambda v: val(v, "tangible", tangible) + val(v, "ca", ca)),
            Num("equity", "Owner's equity (closing capital)", equity, marks=2,
                compute=lambda v: cap_open + f["Net profit for the year"] - f["Drawings"]),
            Num("ncl", "Non-current liabilities", ncl),
            Num("cl", "Current liabilities", cl, marks=2),
            Num("tel", "Total equity and liabilities", ta, compute=lambda v: val(v, "equity", equity)
                + val(v, "ncl", ncl) + val(v, "cl", cl)),
        ]
        facts = [("Business", f"{business}, {town}"),
                 ("Capital (1 March 2026)", rands(cap_open))] + [(k, rands(a)) for k, a in f.items()]
        notes = ("Tangible assets at carrying value = cost - accumulated depreciation. Inventories "
                 "= trading stock + consumables on hand; trade and other receivables = debtors + "
                 "prepaid expenses + accrued income; cash and cash equivalents = bank + petty cash. "
                 "Closing capital = opening capital + net profit - drawings. Current liabilities = "
                 "creditors + accrued expenses + income received in advance. Both totals agree.")
        q = self.question(seed, f"Use the post-adjustment balances of {business} on 28 February "
                          "2027 to work out the Balance Sheet figures.", facts, items, notes,
                          SOURCE_MTG)
        return q, items


DRILL = register(BalanceSheetDrill())
place(DRILL.id, CapsPlacement(10, 3, 1, "Financial statements of a sole trader: Balance Sheet and "
                              "notes", MTG_SRC))
