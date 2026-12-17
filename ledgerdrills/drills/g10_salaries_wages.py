"""Grade 10 Salaries and wages: gross wage, deductions, net wage and cost to the employer."""
from __future__ import annotations

import random
from decimal import Decimal

from ..curriculum import CapsPlacement, place
from ..money import money
from . import register
from ._g10 import BUSINESSES, CAPS_SRC, MONTHS, SOURCE_CAPS, FieldsDrill, Num, month_year, rands, val

WORKERS = ["L. Mabaso", "S. Daniels", "P. Govender", "K. Mahlangu", "A. Ferreira", "N. Zulu"]


class SalariesWagesDrill(FieldsDrill):
    id = "g10-salaries-wages"
    topic = "Salaries and wages"
    title = "Salaries and wages: deductions and employer contributions"

    def build(self, seed: int):
        rng = random.Random(seed)
        _, business, town = rng.choice(BUSINESSES)
        worker, month = rng.choice(WORKERS), rng.choice(MONTHS)
        rate = Decimal(rng.randrange(40, 160, 2))
        hours, ot = rng.choice([160, 168, 176, 180]), rng.randrange(2, 21)
        paye_pct, pens_pct, emp_pens_pct = rng.choice([8, 10, 12, 15, 18]), rng.choice([6, 7, 8]), \
            rng.choice([8, 10, 12])
        medical, union = Decimal(rng.randrange(600, 2500, 50)), Decimal(rng.randrange(60, 200, 5))
        basic = rate * hours
        overtime = money(rate * Decimal("1.5") * ot)
        gross = basic + overtime
        paye, pension = money(gross * paye_pct / 100), money(basic * pens_pct / 100)
        uif = money(gross / 100)
        deductions = paye + pension + uif + medical + union
        net = gross - deductions
        sdl = money(gross / 100)
        emp_pension = money(basic * emp_pens_pct / 100)
        cost = gross + emp_pension + uif + sdl + medical
        g = lambda v: val(v, "gross", gross)  # noqa: E731
        b = lambda v: val(v, "basic", basic)  # noqa: E731
        items = [
            Num("basic", "Normal wage", basic),
            Num("overtime", "Overtime wage", overtime),
            Num("gross", "Gross wage", gross, compute=lambda v: b(v) + val(v, "overtime", overtime)),
            Num("paye", "PAYE deducted", paye, compute=lambda v: money(g(v) * paye_pct / 100)),
            Num("pension", "Pension fund deducted", pension,
                compute=lambda v: money(b(v) * pens_pct / 100)),
            Num("uif", "UIF deducted from the worker", uif, compute=lambda v: money(g(v) / 100)),
            Num("deductions", "Total deductions", deductions, compute=lambda v: val(v, "paye", paye)
                + val(v, "pension", pension) + val(v, "uif", uif) + medical + union),
            Num("net", "Net wage", net, marks=2,
                compute=lambda v: g(v) - val(v, "deductions", deductions)),
            Num("emp_pension", "Employer's pension fund contribution", emp_pension,
                compute=lambda v: money(b(v) * emp_pens_pct / 100)),
            Num("sdl", "Skills development levy", sdl, compute=lambda v: money(g(v) / 100)),
            Num("cost", "Total cost of this worker to the employer", cost, marks=2,
                compute=lambda v: g(v) + val(v, "emp_pension", emp_pension) + val(v, "uif", uif)
                + val(v, "sdl", sdl) + medical),
        ]
        facts = [("Employer", f"{business}, {town}"), ("Worker", worker),
                 ("Month", month_year(month)), ("Normal rate", f"{rands(rate)} per hour"),
                 ("Normal hours worked", str(hours)), ("Overtime hours", f"{ot} at 1,5 x normal rate"),
                 ("PAYE", f"{paye_pct}% of gross wage"), ("Pension fund", f"{pens_pct}% of normal wage"),
                 ("UIF", "1% of gross wage, and the employer pays the same amount"),
                 ("Medical aid", f"{rands(medical)} deducted; the employer pays the same amount"),
                 ("Union fee", rands(union)),
                 ("Employer's pension contribution", f"{emp_pens_pct}% of normal wage"),
                 ("Skills development levy", "1% of gross wage, paid by the employer")]
        notes = ("Gross wage = normal wage + overtime. Deductions (PAYE, pension, UIF, medical aid, "
                 "union) are subtracted to give the net wage the worker is paid. The employer's "
                 "contributions (pension, UIF, medical aid) and the skills development levy are "
                 "extra costs to the business, so total cost = gross wage + those amounts.")
        q = self.question(seed, f"Calculate {worker}'s wage figures for {month_year(month)} (to the "
                          "nearest cent).", facts, items, notes, SOURCE_CAPS)
        return q, items


DRILL = register(SalariesWagesDrill())
place(DRILL.id, CapsPlacement(10, 2, 1, "Salaries and wages: calculation of gross wages, "
                              "deductions (PAYE, pension, UIF, medical aid, union) and employer "
                              "contributions (pension, UIF, medical aid, SDL)", CAPS_SRC))
