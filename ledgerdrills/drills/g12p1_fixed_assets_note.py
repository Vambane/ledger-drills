"""Grade 12 Paper 1: fixed assets for reporting (depreciation, disposal, Fixed assets note)."""
from __future__ import annotations

from decimal import Decimal

from ..marking import FieldSpec
from ..money import money
from . import register
from ._g12p1 import COMPANIES, Built, FieldsDrill, placement, r, rng_for, val

# (year-end, first day of the year, months by name from the first month)
YEARS = [("28 February 2027", ["March", "April", "May", "June", "July", "August", "September",
                               "October", "November", "December", "January", "February"]),
         ("30 June 2026", ["July", "August", "September", "October", "November", "December",
                           "January", "February", "March", "April", "May", "June"])]


def _th(rng, lo, hi, step=5):
    return Decimal(rng.randrange(lo, hi + 1, step) * 1000)


class FixedAssetsNoteDrill(FieldsDrill):
    id = "g12p1-fixed-assets-note"
    topic = "Companies: fixed assets"
    title = "Fixed assets: depreciation, disposal and the Fixed assets note"

    def build(self, seed: int) -> Built:
        rng = rng_for(seed)
        company = rng.choice(COMPANIES)
        year_end, months = rng.choice(YEARS)
        land0 = _th(rng, 2000, 9000, 50)
        land_add = _th(rng, 100, 1500, 50) if rng.random() < 0.6 else Decimal(0)
        # Vehicles: straight line on cost; one new vehicle bought during the year.
        veh_rate = rng.choice([15, 20, 25])
        veh_cost0 = _th(rng, 600, 2500, 10)
        veh_acc0 = (veh_cost0 * Decimal(rng.randrange(20, 56)) / 100 // 1000) * 1000
        veh_new = _th(rng, 200, 700, 10)
        bought_m = rng.randrange(2, 11)        # month index of purchase (1st of month)
        veh_new_months = 12 - bought_m
        dep_veh = money(veh_cost0 * veh_rate / 100 + veh_new * veh_rate / 100 * veh_new_months / 12)
        veh_cv0 = veh_cost0 - veh_acc0
        veh_cv_end = veh_cv0 + veh_new - dep_veh
        # Equipment: diminishing balance; one item sold during the year.
        eq_rate = rng.choice([10, 15, 20])
        eq_cost0 = _th(rng, 300, 1500, 10)
        eq_acc0 = (eq_cost0 * Decimal(rng.randrange(25, 51)) / 100 // 1000) * 1000
        sold_cost = (eq_cost0 * Decimal(rng.randrange(8, 21)) / 100 // 1000) * 1000
        sold_acc0 = (sold_cost * Decimal(rng.randrange(20, 61)) / 100 // 100) * 100
        sold_m = rng.choice([3, 4, 6, 8, 9])   # months of use before the sale
        dep_sold = money((sold_cost - sold_acc0) * eq_rate / 100 * sold_m / 12)
        cv_sold = sold_cost - sold_acc0 - dep_sold
        proceeds = (cv_sold * Decimal(rng.randrange(70, 131)) / 100 // 100) * 100
        if proceeds == cv_sold:
            proceeds += 500
        result = proceeds - cv_sold
        rem_cv0 = (eq_cost0 - sold_cost) - (eq_acc0 - sold_acc0)
        dep_rem = money(rem_cv0 * eq_rate / 100)
        dep_eq = dep_sold + dep_rem
        eq_cv0 = eq_cost0 - eq_acc0
        eq_cv_end = eq_cv0 - cv_sold - dep_eq
        land_end = land0 + land_add
        total_end = land_end + veh_cv_end + eq_cv_end

        specs = [
            FieldSpec("dep_veh", "Depreciation on vehicles", dep_veh, marks=3),
            FieldSpec("veh_cv_end", "Vehicles: carrying value at end of year", veh_cv_end, marks=2,
                      compute=lambda v: veh_cv0 + veh_new - val(v, "dep_veh", dep_veh)),
            FieldSpec("dep_sold", "Depreciation on the equipment sold, up to the date of sale",
                      dep_sold, marks=2),
            FieldSpec("cv_sold", "Carrying value of the equipment sold", cv_sold, marks=2,
                      compute=lambda v: sold_cost - sold_acc0 - val(v, "dep_sold", dep_sold)),
            FieldSpec("result", "Profit (+) or loss (-) on sale of equipment", result, marks=2,
                      compute=lambda v: proceeds - val(v, "cv_sold", cv_sold)),
            FieldSpec("dep_rem", "Depreciation on the remaining equipment", dep_rem, marks=2),
            FieldSpec("dep_eq", "Total depreciation on equipment", dep_eq,
                      compute=lambda v: val(v, "dep_sold", dep_sold) + val(v, "dep_rem", dep_rem)),
            FieldSpec("eq_cv_end", "Equipment: carrying value at end of year", eq_cv_end, marks=2,
                      compute=lambda v: eq_cv0 - val(v, "cv_sold", cv_sold) - val(v, "dep_eq", dep_eq)),
            FieldSpec("land_end", "Land and buildings: carrying value at end of year", land_end),
            FieldSpec("total_end", "Total fixed assets at carrying value at end of year", total_end,
                      compute=lambda v: val(v, "land_end", land_end) + val(v, "veh_cv_end", veh_cv_end)
                      + val(v, "eq_cv_end", eq_cv_end)),
        ]
        facts = [
            ("Land and buildings at cost (not depreciated)", r(land0)),
            ("Land and buildings: extension built during the year", r(land_add)),
            ("Vehicles at cost, beginning of year", r(veh_cost0)),
            ("Accumulated depreciation on vehicles, beginning of year", r(veh_acc0)),
            ("New vehicle bought", f"{r(veh_new)} on 1 {months[bought_m]}"),
            ("Depreciation on vehicles", f"{veh_rate}% p.a. on cost"),
            ("Equipment at cost, beginning of year", r(eq_cost0)),
            ("Accumulated depreciation on equipment, beginning of year", r(eq_acc0)),
            ("Equipment sold", f"cost {r(sold_cost)}, accumulated depreciation {r(sold_acc0)} at "
             f"the beginning of the year; sold for {r(proceeds)} cash at the end of "
             f"{months[sold_m - 1]}"),
            ("Depreciation on equipment", f"{eq_rate}% p.a. on the diminishing-balance method"),
        ]
        notes = (f"Vehicles: {r(veh_cost0)} x {veh_rate}% for the full year plus {r(veh_new)} x "
                 f"{veh_rate}% x {veh_new_months}/12 for the new vehicle = {r(dep_veh)}. Equipment "
                 f"sold: ({r(sold_cost)} - {r(sold_acc0)}) x {eq_rate}% x {sold_m}/12 = "
                 f"{r(dep_sold)}, so its carrying value is {r(cv_sold)} and the "
                 f"{'profit' if result > 0 else 'loss'} is {r(abs(result))}. The remaining "
                 f"equipment is depreciated on its carrying value of {r(rem_cv0)}. In the note, the "
                 "disposal is shown at carrying value and depreciation includes the part-year "
                 "charge on the asset sold.")
        q = self.question(
            seed,
            instructions=(f"{company}, financial year ended {year_end}. Calculate the amounts "
                          "needed for the Fixed assets note. Round to the cent."),
            facts=facts, specs=specs, notes=notes)
        return Built(q, specs, {}, dict(total_end=total_end))


DRILL = register(FixedAssetsNoteDrill())
placement(DRILL.id, 2, "Fixed assets: valuation for reporting, depreciation and disposal; "
          "Fixed assets note")
