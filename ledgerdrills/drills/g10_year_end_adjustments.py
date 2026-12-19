"""Grade 10 Year-end adjustments: journalise adjustments for a sole trader.

Each amount is calculated from the facts in the line (depreciation, prepayments, deferrals).
Financial year ends 28 February 2027.
"""
from __future__ import annotations

import random
from decimal import Decimal

from ..curriculum import CapsPlacement, place
from ..engine import JournalEntry
from ..money import money
from . import register
from ._g10 import BUSINESSES, DEBTORS, MTG_SRC, SOURCE_MTG, JournalDrill, rands

DISTRACTORS = ["trading_stock", "trading_stock_deficit", "consumable_stores_on_hand", "stationery",
               "depreciation", "acc_dep_equipment", "acc_dep_vehicles", "bad_debts",
               "debtors_control", "accrued_income", "rent_income", "income_received_in_advance",
               "expenses_prepaid", "insurance", "telephone", "accrued_expenses", "drawings"]
LATER = ["September", "October", "November", "December"]


def _pool(rng, owner):
    r = lambda lo, hi, step: Decimal(rng.randrange(lo, hi, step))  # noqa: E731
    out = []
    ledger, short = r(40000, 120000, 100), r(300, 4000, 10)
    out.append((f"Trading stock per ledger is {rands(ledger)}; the physical count at year end is "
                f"{rands(ledger - short)}", "trading_stock_deficit", "trading_stock", short))
    a = r(150, 1500, 5)
    out.append((f"Stationery on hand at year end is {rands(a)}", "consumable_stores_on_hand",
                "stationery", a))
    cost, acc, rate = r(60000, 150000, 1000), r(10000, 40000, 1000), rng.choice([10, 15, 20, 25])
    out.append((f"Depreciation on equipment at {rate}% p.a. on the diminishing balance: cost "
                f"{rands(cost)}, accumulated depreciation at the start of the year {rands(acc)}",
                "depreciation", "acc_dep_equipment", money((cost - acc) * rate / 100)))
    cost, rate = r(150000, 400000, 1000), rng.choice([10, 15, 20, 25])
    out.append((f"Depreciation on vehicles at {rate}% p.a. on cost (straight line); the vehicles "
                f"cost {rands(cost)} and were owned for the whole year", "depreciation",
                "acc_dep_vehicles", money(cost * rate / 100)))
    a = r(400, 5000, 10)
    out.append((f"Debtor {rng.choice(DEBTORS)} has died with no estate; write off {rands(a)}",
                "bad_debts", "debtors_control", a))
    a = r(2500, 9000, 50)
    out.append((f"The tenant has not paid the rent of {rands(a)} for February 2027",
                "accrued_income", "rent_income", a))
    m, n = r(2500, 9000, 50), rng.choice([1, 2, 3])
    out.append((f"Monthly rent is {rands(m)}; rent income includes rent for {n} month(s) after "
                "28 February 2027", "rent_income", "income_received_in_advance", m * n))
    start = rng.randrange(len(LATER))
    annual = r(6000, 30000, 120)
    ahead = 6 + start   # months of the policy after 28 February 2027
    out.append((f"An annual insurance premium of {rands(annual)} for the year starting 1 "
                f"{LATER[start]} 2026 was paid and debited in full to Insurance", "expenses_prepaid",
                "insurance", money(annual * ahead / 12)))
    a = r(400, 2500, 5)
    out.append((f"The telephone account for February 2027, {rands(a)}, is unpaid", "telephone",
                "accrued_expenses", a))
    a = r(200, 1500, 5)
    out.append((f"{owner}'s private cellphone account of {rands(a)} was paid by the business and "
                "debited to Telephone", "drawings", "telephone", a))
    return out


class YearEndAdjustmentsDrill(JournalDrill):
    id = "g10-year-end-adjustments"
    topic = "Year-end adjustments"
    title = "Year-end adjustments"

    def build(self, seed: int):
        rng = random.Random(seed)
        owner, business, town = rng.choice(BUSINESSES)
        picks = rng.sample(_pool(rng, owner), 5)
        texts = [f"{i + 1}. {t}." for i, (t, *_) in enumerate(picks)]
        model = [JournalEntry("28 February 2027", dr, cr, amt, t) for t, dr, cr, amt in picks]
        notes = ("Deficit = ledger stock minus counted stock. Diminishing balance depreciation = "
                 "(cost - accumulated depreciation) x rate; straight line = cost x rate. A "
                 "prepaid amount is the part of a payment that covers months after year end. "
                 "Income received in advance is taken out of income; income still to be received "
                 "and expenses still to be paid are added in. The owner's private expenses are "
                 "drawings (business entity rule).")
        q = self.question(seed, f"Journalise the year-end adjustments of {business} for the year "
                          "ended 28 February 2027.",
                          [("Business", f"{business}, {town}"), ("Owner", owner),
                           ("Year end", "28 February 2027")],
                          texts, model, DISTRACTORS, notes, SOURCE_MTG)
        return q, model


DRILL = register(YearEndAdjustmentsDrill())
place(DRILL.id, CapsPlacement(10, 3, 1, "Year-end accounting procedures: year-end adjustments "
                              "(stock deficit, consumables, depreciation, bad debts, accrued and "
                              "deferred income and expenses, correction of errors)", MTG_SRC))
