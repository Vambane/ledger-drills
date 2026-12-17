"""Grade 11 partnerships: analysis and interpretation (financial indicators)."""
from __future__ import annotations

from decimal import Decimal

from ..marking import FieldSpec
from ..money import money
from . import register
from ._g11 import FIRST_NAMES, SRC_MTG, Choice, FieldsDrill, g11_place, rands, shuffled

PCT = Decimal("0.06")     # answers rounded to one decimal place are accepted
DAYS = Decimal("1.00")


def pct(x, y) -> Decimal:
    return money(Decimal(x) * 100 / Decimal(y))


def ratio(x, y) -> Decimal:
    return money(Decimal(x) / Decimal(y))


class PartnershipRatiosDrill(FieldsDrill):
    id = "g11-partnership-ratios"
    topic = "Partnerships"
    title = "Partnership: analysis and interpretation"
    source = SRC_MTG

    def parts(self, rng):
        a, b = rng.sample(FIRST_NAMES, 2)
        sales = rng.randrange(1_500_000, 4_000_001, 1_000)
        credit_pct = rng.choice([60, 70, 80, 90])
        credit_sales = sales * credit_pct // 100
        markup = rng.choice([40, 50, 60, 75, 80])
        cos = sales * 100 // (100 + markup)
        gp = sales - cos
        opex = gp * rng.randrange(55, 80) // 100
        other_inc = rng.randrange(10_000, 60_001, 10)
        loan_int = rng.randrange(10_000, 50_001, 10)
        net = gp + other_inc - opex - loan_int
        stock0, stock1 = (rng.randrange(cos // 12, cos // 5, 10) for _ in range(2))
        debt0, debt1 = (rng.randrange(credit_sales // 14, credit_sales // 6, 10) for _ in range(2))
        purchases = cos + stock1 - stock0
        credit_purch = purchases * rng.choice([80, 90, 100]) // 100
        cred0, cred1 = (rng.randrange(credit_purch // 14, credit_purch // 7, 10) for _ in range(2))
        cash = rng.randrange(5_000, 90_001, 10)
        ca = stock1 + debt1 + cash
        cl = cred1 + rng.randrange(10_000, 80_001, 10)
        loan = rng.randrange(150_000, 700_001, 1_000)
        nca = rng.randrange(600_000, 2_000_001, 1_000)
        loan = min(loan, (nca + ca - cl) // 2 // 1_000 * 1_000)
        ta = nca + ca
        tl = loan + cl
        eq1 = ta - tl
        eq0 = eq1 + rng.randrange(-80_000, 80_001, 1_000)
        last_cr = ratio(ca, cl) + rng.choice([Decimal("-0.4"), Decimal("0.3"), Decimal("0.5")])
        last_cr = max(last_cr, Decimal("0.30")).quantize(Decimal("0.1"))
        if abs(last_cr - ratio(ca, cl)) < Decimal("0.2"):
            last_cr += Decimal("0.3")
        terms = rng.choice([30, 45, 60])

        m = dict(
            gp_sales=pct(gp, sales), gp_cos=pct(gp, cos), np_sales=pct(net, sales),
            opex_sales=pct(opex, sales), current=ratio(ca, cl), acid=ratio(ca - stock1, cl),
            solvency=ratio(ta, tl), debt_equity=ratio(loan, eq1),
            stock_turn=ratio(cos, Decimal(stock0 + stock1) / 2),
            debtors_days=money(Decimal(debt0 + debt1) / 2 / credit_sales * 365),
            creditors_days=money(Decimal(cred0 + cred1) / 2 / credit_purch * 365),
            roe=pct(net, Decimal(eq0 + eq1) / 2),
        )
        labels = [
            ("gp_sales", "Gross profit on sales (%)", PCT), ("gp_cos", "Gross profit on cost of sales (mark-up %)", PCT),
            ("opex_sales", "Operating expenses on sales (%)", PCT), ("np_sales", "Net profit on sales (%)", PCT),
            ("current", "Current ratio (x : 1, enter x)", PCT), ("acid", "Acid-test ratio (x : 1, enter x)", PCT),
            ("solvency", "Solvency ratio (x : 1, enter x)", PCT), ("debt_equity", "Debt-equity ratio (x : 1, enter x)", PCT),
            ("stock_turn", "Stock turnover rate (times)", PCT), ("debtors_days", "Average debtors' collection period (days)", DAYS),
            ("creditors_days", "Average creditors' payment period (days)", DAYS),
            ("roe", "Return on average partners' equity (%)", PCT),
        ]
        parts = [FieldSpec(k, lab, m[k], marks=2, tolerance=tol) for k, lab, tol in labels]
        better = "improved" if m["current"] > last_cr else "weakened"
        within = ("Debtors pay within the credit terms" if m["debtors_days"] <= terms
                  else "Debtors take longer than the credit terms")
        parts += [
            Choice("liquidity", f"Compared with last year's current ratio of {last_cr} : 1, "
                                "liquidity has", shuffled(rng, ["improved", "weakened"]), better, 2),
            Choice("collection", f"The business allows debtors {terms} days to pay. Therefore",
                   shuffled(rng, ["Debtors pay within the credit terms",
                                  "Debtors take longer than the credit terms"]), within, 2),
        ]
        facts = [
            ("Sales (of which credit sales)", f"{rands(sales)} ({rands(credit_sales)})"),
            ("Cost of sales / Gross profit", f"{rands(cos)} / {rands(gp)}"),
            ("Operating expenses / Other operating income", f"{rands(opex)} / {rands(other_inc)}"),
            ("Interest on loan / Net profit", f"{rands(loan_int)} / {rands(net)}"),
            ("Credit purchases", rands(credit_purch)),
            ("Trading stock: start / end of year", f"{rands(stock0)} / {rands(stock1)}"),
            ("Debtors: start / end of year", f"{rands(debt0)} / {rands(debt1)}"),
            ("Creditors: start / end of year", f"{rands(cred0)} / {rands(cred1)}"),
            ("Current assets / Current liabilities", f"{rands(ca)} / {rands(cl)}"),
            ("Total assets / Total liabilities", f"{rands(ta)} / {rands(tl)}"),
            ("Loan (non-current)", rands(loan)),
            ("Partners' equity: start / end of year", f"{rands(eq0)} / {rands(eq1)}"),
        ]
        notes = (f"Percentages divide by sales (or cost of sales for the mark-up) and multiply by "
                 f"100: gross profit {rands(gp)} / {rands(sales)} = {m['gp_sales']}%. Current ratio "
                 f"{rands(ca)} : {rands(cl)} = {m['current']} : 1; the acid-test leaves out "
                 f"trading stock. Solvency compares total assets with total liabilities; "
                 f"debt-equity compares the non-current loan with partners' equity. Stock turnover "
                 f"is cost of sales over average stock. Collection and payment periods are average "
                 f"debtors (creditors) over credit sales (credit purchases) x 365. Return on "
                 f"equity is net profit over average partners' equity x 100 = {m['roe']}%. "
                 f"Answers rounded to one decimal place (whole days) are accepted.")
        instructions = (f"Calculate the financial indicators for {a} & {b} for the year ended "
                        "28 February 2027, then interpret two of them. Use averages where the "
                        "start and end figures are given.")
        return parts, instructions, facts, notes


DRILL = register(PartnershipRatiosDrill())
g11_place(DRILL.id, 2, "Financial accounting of partnerships: analysis and interpretation",
          mtg=True)
