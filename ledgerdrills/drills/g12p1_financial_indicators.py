"""Grade 12 Paper 1: analysis and interpretation of company financial statements.

Financial indicators from the Grade 12 Paper 1 list, then short interpretation choices.
"""
from __future__ import annotations

from decimal import Decimal

from ..marking import FieldSpec
from . import register
from ._g12p1 import COMPANIES, YEARS, Built, FieldsDrill, n, one_dp, placement, r, rng_for, val

PCT = Decimal("0.06")      # answers to one decimal; small slack for rounding differences
DAYS = Decimal("1.00")
CENTS = Decimal("0.60")

GEARING = ["Positively geared: return on capital employed is higher than the interest rate",
           "Negatively geared: return on capital employed is lower than the interest rate"]
ROSHE = ["Yes: the return is higher than the fixed deposit rate",
         "No: the return is lower than the fixed deposit rate"]
PAYOUT = ["Paying out a larger part of earnings than last year",
          "Retaining a larger part of earnings than last year"]
RISK = ["Low: the company is financed mainly by shareholders' equity",
        "High: the company is financed mainly by loans"]
PRICE = ["Above net asset value", "Below net asset value"]


def _th(rng, lo, hi, step=5):
    return Decimal(rng.randrange(lo, hi + 1, step) * 1000)


class FinancialIndicatorsDrill(FieldsDrill):
    id = "g12p1-financial-indicators"
    topic = "Companies: analysis and interpretation"
    title = "Financial indicators and interpretation"
    PLAIN = frozenset({"gp_cos", "opex_sales", "current", "acid", "de", "roshe", "rotce", "eps",
                       "dps", "payout", "nav", "dcp", "str"})

    def build(self, seed: int) -> Built:
        rng = rng_for(seed)
        company = rng.choice(COMPANIES)
        year_end, prev_end = rng.choice(YEARS)
        shares = rng.randrange(400, 3001, 50) * 1000
        sales = _th(rng, 8000, 40000, 50)
        credit_pct = rng.choice([60, 70, 80, 100])
        credit_sales = sales * credit_pct / 100
        cos = (sales * Decimal(rng.randrange(50, 72)) / 100 // 1000) * 1000
        gp = sales - cos
        opex = (gp * Decimal(rng.randrange(45, 80)) / 100 // 1000) * 1000
        op_profit = gp - opex + _th(rng, 20, 300)   # includes other operating income
        int_exp = min(_th(rng, 50, 600), (op_profit / 3 // 1000) * 1000)
        npbt = op_profit + _th(rng, 5, 80) - int_exp
        npat = npbt - (npbt * Decimal("0.27") // 1000) * 1000
        equity1 = Decimal(shares) * Decimal(rng.randrange(200, 2001, 5)) / 100 // 1000 * 1000
        equity0 = (equity1 * Decimal(rng.randrange(85, 106)) / 100 // 1000) * 1000
        de_target = Decimal(rng.choice([15, 25, 35, 50, 65, 80, 120, 140, 160])) / 100
        loan1 = (equity1 * de_target // 1000) * 1000
        loan0 = (loan1 * Decimal(rng.randrange(90, 131)) / 100 // 1000) * 1000
        inv0, inv1 = _th(rng, 500, 4000), _th(rng, 500, 4000)
        deb0, deb1 = _th(rng, 300, 3000), _th(rng, 300, 3000)
        cl = _th(rng, 800, 5000, 10)
        ca = inv1 + deb1 + _th(rng, 50, 1500)

        gp_cos = one_dp(gp / cos * 100)
        opex_sales = one_dp(opex / sales * 100)
        current = one_dp(ca / cl)
        acid = one_dp((ca - inv1) / cl)
        de = one_dp(loan1 / equity1)
        roshe = one_dp(npat / ((equity0 + equity1) / 2) * 100)
        rotce = one_dp((npbt + int_exp) / ((equity0 + loan0 + equity1 + loan1) / 2) * 100)
        eps = one_dp(npat / shares * 100)
        dps_target = eps * Decimal(rng.randrange(30, 81)) / 100      # pay-out of 30% to 80%
        interim_c = max(5, int(dps_target * Decimal("0.4") / 5) * 5)
        final_c = max(5, int((dps_target - interim_c) / 5) * 5)
        dps = Decimal(interim_c + final_c)
        payout = one_dp(dps / eps * 100)
        nav = one_dp(equity1 / shares * 100)
        dcp = one_dp((deb0 + deb1) / 2 / credit_sales * 365)
        str_ = one_dp(cos / ((inv0 + inv1) / 2))

        rate = Decimal(rng.randrange(8, 17))
        while abs(rotce - rate) < 1:
            rate += 2
        fd_rate = Decimal(rng.randrange(6, 13))
        while abs(roshe - fd_rate) < 1:
            fd_rate += 2
        last_payout = one_dp(payout + rng.choice([-1, 1]) * Decimal(rng.randrange(5, 25)))
        price = one_dp(nav * Decimal(rng.choice([60, 75, 85, 115, 130, 160])) / 100)

        specs = [
            FieldSpec("gp_cos", "% gross profit on cost of sales", gp_cos, marks=2, tolerance=PCT),
            FieldSpec("opex_sales", "% operating expenses on sales", opex_sales, marks=2, tolerance=PCT),
            FieldSpec("current", "Current ratio (x in x : 1)", current, marks=2, tolerance=PCT),
            FieldSpec("acid", "Acid-test ratio (x in x : 1)", acid, marks=2, tolerance=PCT),
            FieldSpec("de", "Debt-equity ratio (x in x : 1)", de, marks=2, tolerance=PCT),
            FieldSpec("roshe", "% return on average shareholders' equity", roshe, marks=3, tolerance=PCT),
            FieldSpec("rotce", "% return on average capital employed", rotce, marks=3, tolerance=PCT),
            FieldSpec("eps", "Earnings per share (cents)", eps, marks=2, tolerance=CENTS),
            FieldSpec("dps", "Dividends per share (cents)", dps, marks=2, tolerance=CENTS),
            FieldSpec("payout", "Dividend pay-out rate (%)", payout, marks=2, tolerance=PCT,
                      compute=lambda v: one_dp(val(v, "dps", dps) / val(v, "eps", eps) * 100)),
            FieldSpec("nav", "Net asset value per share (cents)", nav, marks=2, tolerance=CENTS),
            FieldSpec("dcp", "Average debtors' collection period (days)", dcp, marks=3, tolerance=DAYS),
            FieldSpec("str", "Stock turnover rate (times)", str_, marks=2, tolerance=PCT),
        ]
        choices = {
            "gearing": (f"Gearing, if interest on loans is {rate}% p.a.",
                        GEARING[0] if rotce > rate else GEARING[1], 2),
            "roshe_ok": (f"Should shareholders be satisfied with the ROSHE, if a fixed deposit "
                         f"earns {fd_rate}% p.a.?", ROSHE[0] if roshe > fd_rate else ROSHE[1], 2),
            "payout_policy": (f"Last year's dividend pay-out rate was {last_payout}%. The company is now",
                              PAYOUT[0] if payout > last_payout else PAYOUT[1], 2),
            "risk": ("Financial risk shown by the debt-equity ratio",
                     RISK[0] if loan1 < equity1 else RISK[1], 2),
            "price": (f"The share trades on the JSE at {price} cents. It trades",
                      PRICE[0] if price > nav else PRICE[1], 2),
        }
        facts = [
            ("Sales", f"{r(sales)} ({credit_pct}% on credit)"), ("Cost of sales", r(cos)),
            ("Operating expenses", r(opex)), ("Operating profit", r(op_profit)),
            ("Interest expense", r(int_exp)), ("Net profit before tax", r(npbt)),
            ("Net profit after tax", r(npat)),
            ("Dividends per share", f"interim {interim_c} cents, final {final_c} cents"),
            ("Shares in issue (no change during the year)", n(shares)),
            ("Shareholders' equity", f"{r(equity1)} ({prev_end}: {r(equity0)})"),
            ("Non-current liabilities (loan)", f"{r(loan1)} ({prev_end}: {r(loan0)})"),
            ("Current assets", r(ca)), ("Current liabilities", r(cl)),
            ("Inventories", f"{r(inv1)} ({prev_end}: {r(inv0)})"),
            ("Trade debtors", f"{r(deb1)} ({prev_end}: {r(deb0)})"),
        ]
        notes = ("Formulas: GP / cost of sales x 100; operating expenses / sales x 100; current "
                 "assets : current liabilities; (current assets - inventories) : current "
                 "liabilities; loans : equity; net profit after tax / average equity x 100; (net "
                 "profit before tax + interest expense) / average (equity + loans) x 100; net "
                 "profit after tax / shares (in cents); dividends per share = interim + final; "
                 "pay-out = DPS / EPS x 100; NAV = equity / shares; average debtors / credit sales "
                 "x 365; cost of sales / average stock. Positive gearing means borrowed money earns "
                 "more than it costs. A share price above NAV shows investors value the company "
                 "above its book value.")
        q = self.question(
            seed,
            instructions=(f"Extracts from the financial statements of {company} for the year ended "
                          f"{year_end}. Calculate the indicators (one decimal; cents for per-share "
                          "figures), then choose the best comment."),
            facts=facts, specs=specs, choices=choices,
            options={"gearing": GEARING, "roshe_ok": ROSHE, "payout_policy": PAYOUT,
                     "risk": RISK, "price": PRICE},
            notes=notes)
        return Built(q, specs, choices, {})


DRILL = register(FinancialIndicatorsDrill())
placement(DRILL.id, 1, "Analysis and interpretation of financial statements: financial indicators")
