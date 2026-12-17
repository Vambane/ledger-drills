"""Grade 10 Income Statement of a sole trader (statement of comprehensive income)."""
from __future__ import annotations

import random
from decimal import Decimal

from ..curriculum import CapsPlacement, place
from ..money import money
from . import register
from ._g10 import BUSINESSES, MTG_SRC, SOURCE_MTG, FieldsDrill, Num, rands, val

EXPENSES = ["Salaries and wages", "Rent expense", "Insurance", "Telephone", "Advertising",
            "Water and electricity", "Depreciation", "Bank charges", "Stationery", "Bad debts",
            "Trading stock deficit"]
OTHER = ["Rent income", "Commission income"]


class IncomeStatementDrill(FieldsDrill):
    id = "g10-income-statement"
    topic = "Financial statements"
    title = "Income Statement of a sole trader"

    def build(self, seed: int):
        rng = random.Random(seed)
        owner, business, town = rng.choice(BUSINESSES)
        r = lambda lo, hi, step: Decimal(rng.randrange(lo, hi, step))  # noqa: E731
        markup = rng.choice([40, 50, 60, 75, 100])
        cos = r(400000, 1200000, 1000)
        gross_sales = money(cos * (100 + markup) / 100) + r(3000, 20000, 100)
        allow = gross_sales - money(cos * (100 + markup) / 100)
        sales = gross_sales - allow
        gp = sales - cos
        others = {name: r(6000, 50000, 100) for name in rng.sample(OTHER, rng.randrange(1, 3))}
        exp = {name: Decimal(int(gp * rng.randrange(6, 16) / 100))
               for name in rng.sample(EXPENSES, 5)}
        interest_income, interest_exp = r(1000, 15000, 10), r(2000, 30000, 10)
        ooi, opex = sum(others.values()), sum(exp.values())
        goi = gp + ooi
        op = goi - opex
        pbi = op + interest_income
        np_ = pbi - interest_exp
        items = [
            Num("sales", "Sales (net of debtors allowances)", sales),
            Num("gp", "Gross profit", gp, compute=lambda v: val(v, "sales", sales) - cos),
            Num("ooi", "Other operating income", ooi),
            Num("goi", "Gross operating income", goi,
                compute=lambda v: val(v, "gp", gp) + val(v, "ooi", ooi)),
            Num("opex", "Operating expenses", opex, marks=2),
            Num("op", "Operating profit", op,
                compute=lambda v: val(v, "goi", goi) - val(v, "opex", opex)),
            Num("pbi", "Profit before interest expense", pbi,
                compute=lambda v: val(v, "op", op) + interest_income),
            Num("np", "Net profit for the year", np_, marks=2,
                compute=lambda v: val(v, "pbi", pbi) - interest_exp),
        ]
        facts = [("Business", f"{business}, {town}"), ("Sales", rands(gross_sales)),
                 ("Debtors allowances", rands(allow)), ("Cost of sales", rands(cos))] + [
                 (k, rands(a)) for k, a in others.items()] + [
                 (k, rands(a)) for k, a in exp.items()] + [
                 ("Interest income", rands(interest_income)),
                 ("Interest expense", rands(interest_exp))]
        notes = ("Format: Sales (less debtors allowances) - Cost of sales = Gross profit; + Other "
                 "operating income = Gross operating income; - Operating expenses = Operating "
                 "profit; + Interest income = Profit before interest expense; - Interest expense "
                 "= Net profit for the year.")
        q = self.question(seed, f"The post-adjustment balances of {business} for the year ended "
                          "28 February 2027 are given. Work out the Income Statement figures.",
                          facts, items, notes, SOURCE_MTG)
        return q, items


DRILL = register(IncomeStatementDrill())
place(DRILL.id, CapsPlacement(10, 3, 1, "Financial statements of a sole trader: Income Statement",
                              MTG_SRC))
