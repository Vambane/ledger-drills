"""Grade 12 Paper 1: Income Statement (Statement of Comprehensive Income) of a company."""
from __future__ import annotations

from decimal import Decimal

from ..marking import FieldSpec
from . import register
from ._g12p1 import COMPANIES, YEARS, Built, FieldsDrill, placement, r, rng_for, val

OTHER_INCOME = ["Rent income", "Commission income", "Bad debts recovered",
                "Profit on sale of asset"]
EXPENSES = ["Salaries and wages", "Directors' fees", "Audit fees", "Depreciation",
            "Bad debts", "Advertising", "Water and electricity", "Insurance",
            "Packing material", "Sundry expenses"]


class IncomeStatementDrill(FieldsDrill):
    id = "g12p1-income-statement"
    topic = "Companies: Income Statement"
    title = "Income Statement of a company"

    def build(self, seed: int) -> Built:
        rng = rng_for(seed)
        company = rng.choice(COMPANIES)
        year_end, _ = rng.choice(YEARS)
        sales = Decimal(rng.randrange(6000, 30001, 10) * 1000)
        allowances = Decimal(rng.randrange(20, 301, 5) * 1000)
        net_sales = sales - allowances
        cos = (net_sales * Decimal(rng.randrange(50, 71)) / 100 // 1000) * 1000
        gp = net_sales - cos
        incomes = [(name, Decimal(rng.randrange(10, 401, 5) * 1000))
                   for name in rng.sample(OTHER_INCOME, 3)]
        other = sum(a for _, a in incomes)
        goi = gp + other
        exp_names = rng.sample(EXPENSES, 7)
        budget = goi * Decimal(rng.randrange(55, 81)) / 100
        weights = [rng.randrange(1, 10) for _ in exp_names]
        expenses = [(nm, (budget * w / sum(weights) // 1000) * 1000 or Decimal(1000))
                    for nm, w in zip(exp_names, weights)]
        opex = sum(a for _, a in expenses)
        op = goi - opex
        interest_income = Decimal(rng.randrange(5, 121) * 1000)
        pbie = op + interest_income
        interest_exp = Decimal(rng.randrange(20, 301, 5) * 1000)
        npbt = pbie - interest_exp
        tax = (npbt * Decimal("0.27") // 100) * 100
        npat = npbt - tax

        specs = [
            FieldSpec("net_sales", "Sales (net of debtors' allowances)", net_sales, marks=2),
            FieldSpec("cos", "Cost of sales", cos),
            FieldSpec("gp", "Gross profit", gp,
                      compute=lambda v: val(v, "net_sales", net_sales) - val(v, "cos", cos)),
            FieldSpec("other_income", "Other operating income", other, marks=2),
            FieldSpec("goi", "Gross operating income", goi,
                      compute=lambda v: val(v, "gp", gp) + val(v, "other_income", other)),
            FieldSpec("opex", "Operating expenses", opex, marks=3),
            FieldSpec("op", "Operating profit", op,
                      compute=lambda v: val(v, "goi", goi) - val(v, "opex", opex)),
            FieldSpec("interest_income", "Interest income", interest_income),
            FieldSpec("pbie", "Profit before interest expense", pbie,
                      compute=lambda v: val(v, "op", op) + val(v, "interest_income", interest_income)),
            FieldSpec("interest_exp", "Interest expense", interest_exp),
            FieldSpec("npbt", "Net profit before tax", npbt,
                      compute=lambda v: val(v, "pbie", pbie) - val(v, "interest_exp", interest_exp)),
            FieldSpec("tax", "Income tax", tax),
            FieldSpec("npat", "Net profit after tax", npat,
                      compute=lambda v: val(v, "npbt", npbt) - val(v, "tax", tax)),
        ]
        facts = ([("Sales", r(sales)), ("Debtors' allowances", r(allowances)),
                  ("Cost of sales", r(cos))] + [(nm, r(a)) for nm, a in incomes]
                 + [(nm, r(a)) for nm, a in expenses]
                 + [("Interest income", r(interest_income)), ("Interest on loan", r(interest_exp)),
                    ("Income tax for the year", r(tax))])
        order = list(range(len(facts)))
        rng.shuffle(order)
        facts = [facts[i] for i in order]
        notes = ("Layout: Sales less debtors' allowances; less cost of sales gives gross profit; "
                 f"add other operating income ({', '.join(nm for nm, _ in incomes)}) for gross "
                 f"operating income; less operating expenses ({r(opex)}) for operating profit; "
                 "add interest income; less interest expense for net profit before tax; less "
                 f"income tax gives net profit after tax of {r(npat)}. Interest is kept out of "
                 "operating expenses and operating income.")
        q = self.question(
            seed,
            instructions=(f"Use the adjusted Trial Balance figures of {company} for the year "
                          f"ended {year_end} to complete the main lines of the Income Statement."),
            facts=facts, specs=specs, notes=notes)
        return Built(q, specs, {}, dict(npat=npat))


DRILL = register(IncomeStatementDrill())
placement(DRILL.id, 1, "Financial statements and notes: Income Statement")
