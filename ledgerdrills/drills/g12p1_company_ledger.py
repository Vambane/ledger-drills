"""Grade 12 Paper 1: company ledger accounts and the Retained income note.

Income tax, SARS: Income tax, Dividends on ordinary shares and Retained income.
"""
from __future__ import annotations

from decimal import Decimal

from ..marking import FieldSpec
from ..money import money
from . import register
from ._g12p1 import COMPANIES, YEARS, Built, FieldsDrill, n, placement, r, rng_for, val

TAX_RATE = Decimal("0.27")
CLOSE_OPTIONS = ["Appropriation account", "Profit and loss account", "Trading account",
                 "Ordinary share capital"]
SIDE_OPTIONS = ["Current liability: owed to SARS", "Current asset: SARS owes the company"]


class CompanyLedgerDrill(FieldsDrill):
    id = "g12p1-company-ledger"
    topic = "Companies: ledger accounts"
    title = "Company ledger accounts: income tax, dividends and retained income"

    def build(self, seed: int) -> Built:
        rng = rng_for(seed)
        company = rng.choice(COMPANIES)
        year_end, prev_end = rng.choice(YEARS)
        npbt = Decimal(rng.randrange(800, 6001, 10) * 1000)
        tax = money(npbt * TAX_RATE)
        p1 = money(tax / 2 + rng.randrange(-60, 41, 5) * 1000)
        p2 = money(tax - p1 + rng.randrange(-90, 91, 5) * 1000)
        if p2 == tax - p1:
            p2 += 10000
        sars0 = Decimal(rng.randrange(10, 121, 5) * 1000)
        shares = rng.randrange(500, 2001, 50) * 1000
        c1 = rng.randrange(15, 61, 5)
        c2 = c1 + rng.randrange(0, 51, 5)
        excess = Decimal(rng.randrange(20, 301, 5) * 1000)
        ri0 = Decimal(rng.randrange(500, 4001, 10) * 1000)

        sars_end = tax - p1 - p2
        npat = npbt - tax
        interim = money(shares * c1 / Decimal(100))
        final = money(shares * c2 / Decimal(100))
        total_div = interim + final
        ri_end = ri0 + npat - excess - total_div

        specs = [
            FieldSpec("income_tax", "Income tax for the year", tax, marks=2),
            FieldSpec("sars_end", "SARS: Income tax balance at year end (negative if SARS owes "
                      "the company)", sars_end, marks=2,
                      compute=lambda v: val(v, "income_tax", tax) - p1 - p2),
            FieldSpec("npat", "Net profit after tax", npat,
                      compute=lambda v: npbt - val(v, "income_tax", tax)),
            FieldSpec("interim_div", "Interim dividends", interim),
            FieldSpec("final_div", "Final dividends", final),
            FieldSpec("total_div", "Retained income note: ordinary share dividends for the year",
                      total_div,
                      compute=lambda v: val(v, "interim_div", interim) + val(v, "final_div", final)),
            FieldSpec("ri_end", "Retained income note: balance at end of the year", ri_end, marks=2,
                      compute=lambda v: ri0 + val(v, "npat", npat) - excess
                      - val(v, "total_div", total_div)),
        ]
        choices = {
            "sars_side": ("Where the SARS: Income tax balance appears on the Balance Sheet",
                          SIDE_OPTIONS[0] if sars_end > 0 else SIDE_OPTIONS[1], 1),
            "close_to": ("Account to which Income tax and Dividends on ordinary shares are closed",
                         "Appropriation account", 1),
        }
        order = ["income_tax", "sars_end", "sars_side", "npat", "interim_div", "final_div",
                 "total_div", "ri_end", "close_to"]
        notes = (f"Income tax = 27% x {r(npbt)} = {r(tax)}. SARS account: the year's tax "
                 f"({r(tax)}) less the two provisional payments ({r(p1)} + {r(p2)}) leaves "
                 f"{r(abs(sars_end))} {'owed to SARS' if sars_end > 0 else 'owed by SARS'}; "
                 "last year's balance was paid in full, so it does not affect the closing balance. "
                 f"Dividends: {n(shares)} shares x ({c1} + {c2}) cents = {r(total_div)}. "
                 "Retained income at the end = opening balance + net profit after tax - amount "
                 "paid above the average price on shares bought back - dividends for the year.")
        q = self.question(
            seed,
            instructions=(f"{company}, financial year ended {year_end}. Use the information to "
                          "complete the amounts for the ledger accounts and the Retained income "
                          "note. Income tax is 27% of net profit before tax."),
            facts=[
                ("Net profit before tax", r(npbt)),
                (f"SARS: Income tax, {prev_end} (owed to SARS, paid in the first month)", r(sars0)),
                ("First provisional tax payment", r(p1)),
                ("Second provisional tax payment", r(p2)),
                ("Shares in issue for the whole year", n(shares)),
                ("Interim dividend paid", f"{c1} cents per share"),
                ("Final dividend declared at year end", f"{c2} cents per share"),
                ("Amount paid above the average share price on shares bought back", r(excess)),
                (f"Retained income, {prev_end}", r(ri0)),
            ],
            specs=specs, choices=choices,
            options={"sars_side": SIDE_OPTIONS, "close_to": CLOSE_OPTIONS},
            notes=notes, order=order)
        return Built(q, specs, choices, dict(ri0=ri0, npbt=npbt))


DRILL = register(CompanyLedgerDrill())
placement(DRILL.id, 1, "Bookkeeping of companies: ledger accounts (income tax, dividends, "
          "retained income)")
