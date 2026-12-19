"""Grade 10 Analysis and interpretation: comment on financial indicators.

The learner compares two years' indicators (and targets) and chooses the sound comment, as
the 2023/24 DBE Grade 10 Annual Teaching Plan asks: "explanations of comparing percentages and
ratios to provide meaningful comments and analysis".
"""
from __future__ import annotations

import random
from decimal import Decimal

from ..curriculum import CapsPlacement, place
from . import register
from ._g10 import BUSINESSES, MTG_SRC, SOURCE_MTG, FieldsDrill, Num, Pick


def _p(x: Decimal) -> str:
    return f"{x:.1f}".replace(".", ",") + "%"


def _r(x: Decimal) -> str:
    return f"{x:.1f}".replace(".", ",") + " : 1"


def _d(rng, lo, hi) -> Decimal:
    return Decimal(rng.randrange(lo, hi)) / 10


LIQ = ("Too low: the business may struggle to pay its short-term debts",
       "Good: current assets cover current liabilities well",
       "Too high: too much money is tied up in current assets")


class InterpretIndicatorsDrill(FieldsDrill):
    id = "g10-interpret-indicators"
    topic = "Analysis and interpretation"
    title = "Interpreting financial indicators"

    def build(self, seed: int):
        rng = random.Random(seed)
        _, business, town = rng.choice(BUSINESSES)
        target = Decimal(rng.choice([40, 50, 60, 75]))
        mu_last = target + _d(rng, -80, 80)
        mu_now = target + rng.choice([-1, 1]) * _d(rng, 20, 120)
        opex_last = _d(rng, 200, 350)
        opex_now = opex_last + rng.choice([-1, 1]) * _d(rng, 15, 60)
        band = rng.randrange(3)
        current = [_d(rng, 6, 12), _d(rng, 15, 21), _d(rng, 28, 45)][band]
        acid = (current - _d(rng, 4, 8)).max(Decimal("0.2"))
        solvency = rng.choice([_d(rng, 5, 9), _d(rng, 15, 40)])
        roe = _d(rng, 20, 300)
        interest = Decimal(rng.choice([6, 7, 8, 9, 10]))
        if roe == interest:
            roe += Decimal("0.5")
        items = [
            Num("mu_change", "Change in the mark-up achieved since last year (percentage points; "
                "negative for a drop)", mu_now - mu_last, tol=Decimal("0.05"), kind="pct"),
            Pick("mu_target", "Did the business reach its planned mark-up this year?",
                 ("Yes", "No"), "Yes" if mu_now >= target else "No"),
            Pick("opex", "How did control over operating expenses change?",
                 ("Improved", "Worsened"), "Improved" if opex_now < opex_last else "Worsened"),
            Pick("liquidity", "Comment on the current ratio (a ratio of about 1,5 : 1 to 2 : 1 "
                 "is seen as good)", LIQ, LIQ[band], marks=2),
            Pick("solvent", "Is the business solvent?", ("Yes", "No"),
                 "Yes" if solvency > 1 else "No"),
            Pick("roe", "Is the return on owner's equity better than the interest on a fixed "
                 "deposit?", ("Yes", "No"), "Yes" if roe > interest else "No"),
        ]
        facts = [("Business", f"{business}, {town}"),
                 ("Planned mark-up (gross profit on cost of sales)", _p(target)),
                 ("Mark-up achieved last year", _p(mu_last)),
                 ("Mark-up achieved this year", _p(mu_now)),
                 ("Operating expenses on sales last year", _p(opex_last)),
                 ("Operating expenses on sales this year", _p(opex_now)),
                 ("Current ratio this year", _r(current)), ("Acid-test ratio this year", _r(acid)),
                 ("Solvency ratio this year", _r(solvency)),
                 ("Return on average owner's equity this year", _p(roe)),
                 ("Interest rate on a fixed deposit", _p(interest))]
        notes = ("Compare each indicator with last year and with a target, and say what the "
                 "change means. A higher mark-up means a higher profit on each item sold; a lower "
                 "operating expenses percentage means better control of expenses. A current ratio "
                 "below about 1,5 : 1 is risky, and well above 2 : 1 means idle money in stock, "
                 "debtors or cash. Solvency above 1 : 1 means the assets can cover all the "
                 "liabilities. The owner should earn more on equity than a safe investment pays.")
        q = self.question(seed, f"Use the financial indicators of {business} to answer the "
                          "questions. Percentage points are the difference between two "
                          "percentages.", facts, items, notes, SOURCE_MTG)
        return q, items


DRILL = register(InterpretIndicatorsDrill())
place(DRILL.id, CapsPlacement(10, 3, 1, "Analysis and interpretation of financial statements: "
                              "comments on profitability, liquidity, solvency and return",
                              MTG_SRC))
