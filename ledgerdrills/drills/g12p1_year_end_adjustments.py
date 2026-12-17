"""Grade 12 Paper 1: year-end adjustments and the correct net profit after tax."""
from __future__ import annotations

from decimal import Decimal

from ..marking import FieldSpec
from ..money import money
from . import register
from ._g12p1 import COMPANIES, YEARS, Built, FieldsDrill, placement, r, rng_for, val

TAX_RATE = Decimal("0.27")
MONTHS = 12


def _adjustments(rng):
    """Each maker returns (fact text, signed effect on net profit, working)."""
    def audit():
        x = Decimal(rng.randrange(20, 121) * 1000)
        return f"Audit fees of {r(x)} are owed but were not recorded.", -x, f"owed expense: -{r(x)}"

    def rent_advance():
        rent = Decimal(rng.randrange(4, 31) * 1000)
        months = rng.choice([13, 14])
        extra = months - MONTHS
        return (f"Rent income of {r(rent * months)} was received for {months} months at {r(rent)} "
                "a month; the rent did not change during the year.",
                -rent * extra, f"income received in advance: -{extra} x {r(rent)}")

    def insurance():
        premium = Decimal(rng.randrange(12, 97, 12) * 1000)
        left = rng.randrange(2, 11)
        x = money(premium * left / MONTHS)
        return (f"An annual insurance premium of {r(premium)} was paid and recorded as an expense; "
                f"{left} months of it fall in the next financial year.",
                x, f"prepaid: {r(premium)} x {left}/12 = +{r(x)}")

    def interest_due():
        fd = Decimal(rng.randrange(100, 801, 50) * 1000)
        rate = rng.choice([6, 7, 8, 9, 10])
        months = rng.choice([2, 3, 4, 6])
        x = money(fd * rate / 100 * months / MONTHS)
        return (f"Interest on a fixed deposit of {r(fd)} at {rate}% p.a. is due for the last "
                f"{months} months and has not been recorded.",
                x, f"accrued income: {r(fd)} x {rate}% x {months}/12 = +{r(x)}")

    def bad_debt():
        x = Decimal(rng.randrange(3, 41) * 1000)
        return (f"A debtor's account of {r(x)} must be written off as irrecoverable.", -x,
                f"bad debt: -{r(x)}")

    def provision():
        debtors = Decimal(rng.randrange(200, 1201, 10) * 1000)
        pct = rng.choice([3, 4, 5, 6])
        old = money(debtors * Decimal(pct) / 100 + rng.randrange(-15, 16, 1) * 1000)
        new = money(debtors * Decimal(pct) / 100)
        if old == new:
            old -= 2000
        x = old - new
        return (f"Debtors are {r(debtors)}. The provision for bad debts must be {pct}% of debtors; "
                f"it is currently {r(old)}.", x,
                f"new provision {r(new)} vs old {r(old)}: {'+' if x > 0 else '-'}{r(abs(x))}")

    def stock_deficit():
        x = Decimal(rng.randrange(5, 61) * 1000)
        return (f"A physical count shows trading stock {r(x)} less than the stock records.", -x,
                f"stock deficit: -{r(x)}")

    def consumables():
        x = Decimal(rng.randrange(2, 21) * 1000)
        return f"Consumable stores on hand at year end are {r(x)} (all bought were expensed).", x, \
            f"consumables on hand: +{r(x)}"

    def depreciation():
        cost = Decimal(rng.randrange(200, 1201, 50) * 1000)
        rate = rng.choice([10, 15, 20, 25])
        x = money(cost * rate / 100)
        return (f"Depreciation on equipment (cost {r(cost)}) at {rate}% p.a. on cost has not been "
                "recorded. No equipment was bought or sold.", -x,
                f"depreciation: {r(cost)} x {rate}% = -{r(x)}")

    def directors():
        fee = Decimal(rng.randrange(30, 121, 5) * 1000)
        return (f"Directors' fees of {r(fee)} for the last month of the year are unpaid and "
                "unrecorded.", -fee, f"owed expense: -{r(fee)}")

    makers = [audit, rent_advance, insurance, interest_due, bad_debt, provision, stock_deficit,
              consumables, depreciation, directors]
    rng.shuffle(makers)
    return [m() for m in makers[:5]]


class YearEndAdjustmentsDrill(FieldsDrill):
    id = "g12p1-year-end-adjustments"
    topic = "Companies: year-end adjustments"
    title = "Year-end adjustments: correct net profit after tax"

    def build(self, seed: int) -> Built:
        rng = rng_for(seed)
        company = rng.choice(COMPANIES)
        year_end, _ = rng.choice(YEARS)
        np0 = Decimal(rng.randrange(600, 5001, 10) * 1000)
        adj = _adjustments(rng)
        effects = [e for _, e, _ in adj]
        npbt = np0 + sum(effects)
        tax = money(npbt * TAX_RATE)
        npat = npbt - tax
        keys = [f"adj_{i + 1}" for i in range(len(adj))]

        specs = [FieldSpec(k, f"Adjustment ({i + 1}): effect on net profit (+ or -)", e, marks=2)
                 for i, (k, e) in enumerate(zip(keys, effects))]
        specs += [
            FieldSpec("npbt", "Correct net profit before tax", npbt, marks=2,
                      compute=lambda v: np0 + sum(val(v, k, e) for k, e in zip(keys, effects))),
            FieldSpec("tax", "Income tax (27% of correct net profit before tax)", tax,
                      compute=lambda v: money(val(v, "npbt", npbt) * TAX_RATE),
                      tolerance=Decimal("1.00")),
            FieldSpec("npat", "Correct net profit after tax", npat,
                      compute=lambda v: val(v, "npbt", npbt) - val(v, "tax", tax)),
        ]
        notes = ("Workings: " + "; ".join(f"({i + 1}) {w}" for i, (_, _, w) in enumerate(adj))
                 + f". Net profit before tax = {r(np0)} plus the adjustments = {r(npbt)}; "
                 f"tax at 27% = {r(tax)}; after tax {r(npat)}. Expenses owed and income not yet "
                 "earned reduce profit; prepaid expenses, income due and stores on hand increase it.")
        q = self.question(
            seed,
            instructions=(f"{company} calculated a net profit before tax of {r(np0)} for the year "
                          f"ended {year_end} before the adjustments below. Enter each adjustment's "
                          "effect on net profit (a decrease as a negative amount), then the "
                          "correct profit figures."),
            facts=[(f"({i + 1})", text) for i, (text, _, _) in enumerate(adj)],
            specs=specs, notes=notes)
        return Built(q, specs, {}, dict(np0=np0))


DRILL = register(YearEndAdjustmentsDrill())
placement(DRILL.id, 1, "Financial accounting of companies: year-end adjustments")
