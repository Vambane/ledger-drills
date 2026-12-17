"""Grade 12 Paper 1: share buy-back and the Ordinary share capital note."""
from __future__ import annotations

from decimal import Decimal

from ..marking import FieldSpec
from ..money import fmt, money
from . import register
from ._g12p1 import COMPANIES, YEARS, Built, FieldsDrill, n, placement, r, rng_for, val

EXCESS_OPTIONS = ["Retained income", "Ordinary share capital", "An expense in the Income Statement",
                  "Cash flow from operating activities"]
SECTION_OPTIONS = ["Financing activities", "Investing activities", "Operating activities"]


class ShareBuybackDrill(FieldsDrill):
    id = "g12p1-share-buyback"
    topic = "Companies: share buy-back"
    title = "Share buy-back and the Ordinary share capital note"
    PLAIN = frozenset({"shares_end"})

    def build(self, seed: int) -> Built:
        rng = rng_for(seed)
        company = rng.choice(COMPANIES)
        year_end, prev_end = rng.choice(YEARS)
        # Built so the average price after the issue is whole cents:
        # old shares = ratio x new shares; old price = new average - k cents.
        issued = rng.randrange(50, 201, 25) * 1000
        ratio = rng.randrange(3, 11)
        shares0 = issued * ratio
        k = rng.randrange(5, 61, 5)                       # cents
        issue_price_c = rng.randrange(600, 2501, 10)
        asp_c = issue_price_c - ratio * k                 # average after the issue, cents
        price0_c = asp_c - k
        if price0_c < 100:
            price0_c, asp_c, issue_price_c = price0_c + 300, asp_c + 300, issue_price_c + 300
        osc0 = money(Decimal(shares0 * price0_c) / 100)
        issue_amount = money(Decimal(issued * issue_price_c) / 100)
        asp = money(Decimal(asp_c) / 100)
        total_shares = shares0 + issued
        assert money((osc0 + issue_amount) / total_shares) == asp
        bought = rng.randrange(10, 81, 5) * 1000
        buy_price = asp + Decimal(rng.randrange(40, 501, 10)) / 100
        osc_part = money(bought * asp)
        cash_paid = money(bought * buy_price)
        excess = cash_paid - osc_part
        shares_end = total_shares - bought
        osc_end = osc0 + issue_amount - osc_part

        def c_asp(v):  # one part correct: learner's amount / total shares
            return money((osc0 + val(v, "issue_amount", issue_amount)) / total_shares)

        specs = [
            FieldSpec("issue_amount", "Amount received for new shares issued", issue_amount),
            FieldSpec("asp", "Average share price before the buy-back", asp, marks=2,
                      compute=c_asp, tolerance=Decimal("0.01")),
            FieldSpec("osc_part", "Buy-back: amount debited to Ordinary share capital", osc_part,
                      marks=2, compute=lambda v: money(bought * val(v, "asp", asp))),
            FieldSpec("excess", "Buy-back: amount debited to Retained income", excess, marks=2,
                      compute=lambda v: cash_paid - val(v, "osc_part", osc_part)),
            FieldSpec("cash_paid", "Cash paid for the shares bought back", cash_paid),
            FieldSpec("shares_end", "Number of shares in issue at the end of the year",
                      Decimal(shares_end)),
            FieldSpec("osc_end", "Ordinary share capital at the end of the year", osc_end,
                      marks=2, compute=lambda v: osc0 + val(v, "issue_amount", issue_amount)
                      - val(v, "osc_part", osc_part)),
        ]
        choices = {
            "excess_to": ("Where the amount paid above the average share price is recorded",
                          "Retained income", 1),
            "cfs_section": ("Section of the Cash Flow Statement that shows the buy-back",
                            "Financing activities", 1),
        }
        notes = (f"Average price after the issue = ({r(osc0)} + {r(issue_amount)}) / "
                 f"{n(total_shares)} shares = {fmt(asp)}. Share capital is reduced only by the "
                 f"average price: {n(bought)} x {fmt(asp)} = {r(osc_part)}. The rest of the "
                 f"{r(cash_paid)} paid ({r(excess)}) comes out of retained income. Shares at the "
                 f"end: {n(shares0)} + {n(issued)} - {n(bought)} = {n(shares_end)}.")
        q = self.question(
            seed,
            instructions=(f"{company}, financial year ended {year_end}. The shares were issued "
                          "before the buy-back. Calculate the amounts for the Ordinary share "
                          "capital note and the buy-back. Round the average price to the cent."),
            facts=[
                (f"Ordinary share capital, {prev_end}", f"{n(shares0)} shares, {r(osc0)}"),
                ("New shares issued during the year", f"{n(issued)} shares at {fmt(Decimal(issue_price_c) / 100)}"),
                ("Shares bought back from a shareholder after the issue",
                 f"{n(bought)} shares at {fmt(buy_price)}"),
            ],
            specs=specs, choices=choices,
            options={"excess_to": EXCESS_OPTIONS, "cfs_section": SECTION_OPTIONS}, notes=notes)
        return Built(q, specs, choices, dict(osc0=osc0))


DRILL = register(ShareBuybackDrill())
placement(DRILL.id, 1, "Bookkeeping of companies: buy-back of shares; Ordinary share capital note")
