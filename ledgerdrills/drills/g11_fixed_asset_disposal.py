"""Grade 11 fixed assets: depreciation and disposal of a vehicle during the year."""
from __future__ import annotations

from decimal import Decimal

from ..marking import FieldSpec
from ..money import money
from . import register
from ._g11 import SURNAMES, Choice, FieldsDrill, g11_place, rands, shuffled, val

# financial year 1 March 2026 to 28 February 2027: (sale date, months used this year)
SALE_DATES = [("31 May 2026", 3), ("30 June 2026", 4), ("31 August 2026", 6),
              ("30 September 2026", 7), ("30 November 2026", 9), ("31 December 2026", 10)]


class FixedAssetDisposalDrill(FieldsDrill):
    id = "g11-fixed-asset-disposal"
    topic = "Fixed assets"
    title = "Fixed assets: depreciation and disposal"

    def parts(self, rng):
        business = f"{rng.choice(SURNAMES)} Couriers"
        straight = rng.random() < 0.5
        rate = rng.choice([15, 20, 25]) if straight else rng.choice([20, 25, 30])
        years = rng.randint(1, 3 if straight else 4)
        cost = rng.randrange(180_000, 480_001, 1_200)
        cost_rest = rng.randrange(400_000, 1_200_001, 1_000)
        acc, acc_rest = Decimal(0), Decimal(0)
        for _ in range(years):
            acc += money(Decimal(cost) * rate / 100 if straight
                         else (cost - acc) * rate / 100)
        years_rest = rng.randint(1, 3)
        for _ in range(years_rest):
            acc_rest += money(Decimal(cost_rest) * rate / 100 if straight
                              else (cost_rest - acc_rest) * rate / 100)
        when, months = rng.choice(SALE_DATES)
        base = cost if straight else cost - acc
        dep = money(Decimal(base) * rate / 100 * months / 12)
        acc_sale = acc + dep
        cv = cost - acc_sale
        proceeds = int(cv * Decimal(rng.choice(["0.8", "0.9", "1.1", "1.2"])) / 100) * 100
        result = "Profit" if proceeds > cv else "Loss"
        amount = abs(proceeds - cv)
        dep_rest = money(Decimal(cost_rest if straight else cost_rest - acc_rest) * rate / 100)
        total_dep = dep + dep_rest

        def c_acc(v):
            return acc + val(v, "dep_sold", dep)

        def c_cv(v):
            return cost - val(v, "acc_sale", acc_sale)

        def c_amt(v):
            return abs(proceeds - val(v, "cv", cv))

        def c_total(v):
            return val(v, "dep_sold", dep) + val(v, "dep_rest", dep_rest)

        parts = [
            FieldSpec("dep_sold", "Depreciation on the sold vehicle for this year", dep, marks=2),
            FieldSpec("acc_sale", "Accumulated depreciation on the sold vehicle at the date of sale",
                      acc_sale, compute=c_acc),
            FieldSpec("cv", "Carrying value of the sold vehicle at the date of sale", cv,
                      compute=c_cv),
            FieldSpec("amount", "Amount of the profit or loss on disposal", amount, marks=2,
                      compute=c_amt),
            Choice("result", "The disposal gives a", shuffled(rng, ["Profit", "Loss"]), result),
            FieldSpec("dep_rest", "Depreciation on the remaining vehicles for the year", dep_rest,
                      marks=2),
            FieldSpec("total_dep", "Total depreciation on vehicles for the year", total_dep,
                      compute=c_total),
        ]
        method = (f"{rate}% p.a. on cost (straight-line)" if straight
                  else f"{rate}% p.a. on the diminishing balance")
        facts = [
            ("Financial year", "1 March 2026 to 28 February 2027"),
            ("Depreciation on vehicles", method),
            ("Vehicle sold: cost", rands(cost)),
            ("Vehicle sold: accumulated depreciation on 1 March 2026", rands(acc)),
            ("Date of sale and price received (EFT)", f"{when}, {rands(proceeds)}"),
            ("Remaining vehicles: cost", rands(cost_rest)),
            ("Remaining vehicles: accumulated depreciation on 1 March 2026", rands(acc_rest)),
        ]
        base_txt = "cost" if straight else "carrying value at the start of the year"
        notes = (f"Depreciate the sold vehicle only up to the date of sale: {rate}% of its "
                 f"{base_txt} ({rands(base)}) x {months}/12 = {rands(dep)}. Accumulated "
                 f"depreciation then becomes {rands(acc_sale)} and the carrying value "
                 f"{rands(cost)} - {rands(acc_sale)} = {rands(cv)}. Selling it for "
                 f"{rands(proceeds)} gives a {result.lower()} of {rands(amount)}. The remaining "
                 f"vehicles get a full year: {rands(dep_rest)}. In the Asset disposal account the "
                 f"cost is debited and the accumulated depreciation and proceeds are credited.")
        instructions = (f"{business} sold one of its delivery vehicles during the year. Calculate "
                        "the amounts below. Round to the nearest cent.")
        return parts, instructions, facts, notes


DRILL = register(FixedAssetDisposalDrill())
g11_place(DRILL.id, 1, "Tangible/fixed assets: depreciation and disposal")
