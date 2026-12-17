"""Grade 10 Analysis and interpretation of financial statements: profitability, liquidity,
solvency and return ratios of a sole trader."""
from __future__ import annotations

import random
from decimal import Decimal

from ..curriculum import CapsPlacement, place
from . import register
from ._g10 import BUSINESSES, MTG_SRC, SOURCE_MTG, FieldsDrill, Num, pct, rands, ratio

TOL = Decimal("0.1")


class FinancialAnalysisDrill(FieldsDrill):
    id = "g10-financial-analysis"
    topic = "Analysis and interpretation"
    title = "Financial indicators of a sole trader"

    def build(self, seed: int):
        rng = random.Random(seed)
        _, business, town = rng.choice(BUSINESSES)
        r = lambda lo, hi, step: Decimal(rng.randrange(lo, hi, step))  # noqa: E731
        sales = r(500000, 2000000, 1000)
        cos = (sales * rng.randrange(50, 75) / 100).quantize(Decimal(1))
        gp = sales - cos
        other_income = r(5000, 60000, 100)
        opex = (gp * rng.randrange(50, 85) / 100).quantize(Decimal(1))
        op = gp + other_income - opex
        interest = r(2000, 30000, 10)
        np_ = op - interest
        inventory, ca_other = r(40000, 250000, 10), r(20000, 200000, 10)
        ca = inventory + ca_other
        cl = (ca * rng.randrange(35, 90) / 100).quantize(Decimal(1))
        ta = ca + r(150000, 900000, 1000)
        tl = cl + r(0, 300000, 1000)
        close_eq = ta - tl
        open_eq = (close_eq * rng.randrange(80, 115) / 100).quantize(Decimal(1))
        avg_eq = (open_eq + close_eq) / 2
        items = [
            Num("gp_sales", "Gross profit on sales (%)", pct(gp, sales), tol=TOL, kind="pct"),
            Num("gp_cos", "Gross profit on cost of sales (mark-up %)", pct(gp, cos), tol=TOL,
                kind="pct"),
            Num("np_sales", "Net profit on sales (%)", pct(np_, sales), tol=TOL, kind="pct"),
            Num("opex_sales", "Operating expenses on sales (%)", pct(opex, sales), tol=TOL,
                kind="pct"),
            Num("op_sales", "Operating profit on sales (%)", pct(op, sales), tol=TOL, kind="pct"),
            Num("current", "Current ratio (x : 1)", ratio(ca, cl), tol=TOL, kind="ratio"),
            Num("acid", "Acid-test ratio (x : 1)", ratio(ca - inventory, cl), tol=TOL,
                kind="ratio"),
            Num("solvency", "Solvency ratio (x : 1)", ratio(ta, tl), tol=TOL, kind="ratio"),
            Num("roe", "Return on average owner's equity (%)", pct(np_, avg_eq), tol=TOL,
                kind="pct"),
        ]
        facts = [("Business", f"{business}, {town}"), ("Sales", rands(sales)),
                 ("Cost of sales", rands(cos)), ("Other operating income", rands(other_income)),
                 ("Operating expenses", rands(opex)), ("Operating profit", rands(op)),
                 ("Interest expense", rands(interest)), ("Net profit", rands(np_)),
                 ("Inventories", rands(inventory)), ("Current assets", rands(ca)),
                 ("Current liabilities", rands(cl)), ("Total assets", rands(ta)),
                 ("Total liabilities", rands(tl)), ("Owner's equity at the start of the year",
                                                    rands(open_eq)),
                 ("Owner's equity at the end of the year", rands(close_eq))]
        notes = ("Percentages: item / base x 100 (gross profit on sales uses sales, mark-up uses "
                 "cost of sales). Current ratio = current assets : current liabilities; acid-test "
                 "leaves out inventories; solvency = total assets : total liabilities. Return on "
                 "equity = net profit / average owner's equity ((opening + closing) / 2) x 100. "
                 "Answers to one decimal place are accepted.")
        q = self.question(seed, f"Calculate the financial indicators of {business} to one decimal "
                          "place. Type percentages without the % sign and ratios as the first "
                          "number only (for 1,8 : 1 type 1,8).", facts, items, notes, SOURCE_MTG)
        return q, items


DRILL = register(FinancialAnalysisDrill())
place(DRILL.id, CapsPlacement(10, 3, 1, "Analysis and interpretation of financial statements of a "
                              "sole trader: profitability, liquidity, solvency and return ratios",
                              MTG_SRC))
