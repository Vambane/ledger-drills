"""Grade 10 Fixed assets: depreciation on cost and on the diminishing balance, part-year."""
from __future__ import annotations

import random
from decimal import Decimal

from ..curriculum import CapsPlacement, place
from ..money import money
from . import register
from ._g10 import BUSINESSES, MTG_SRC, SOURCE_MTG, FieldsDrill, Num, rands, val

BUY_MONTHS = ["1 April", "1 June", "1 August", "1 September", "1 October", "1 December"]
MONTHS_LEFT = {"1 April": 11, "1 June": 9, "1 August": 7, "1 September": 6, "1 October": 5,
               "1 December": 3}


class DepreciationDrill(FieldsDrill):
    id = "g10-depreciation"
    topic = "Fixed assets"
    title = "Fixed assets: depreciation"

    def build(self, seed: int):
        rng = random.Random(seed)
        _, business, town = rng.choice(BUSINESSES)
        r = lambda lo, hi, step: Decimal(rng.randrange(lo, hi, step))  # noqa: E731
        eq_cost, eq_acc = r(80000, 200000, 1000), r(15000, 60000, 1000)
        eq_rate = rng.choice([10, 15, 20, 25])
        v_cost, v_rate = r(200000, 500000, 6000), rng.choice([10, 15, 20, 25])
        v_acc = money(v_cost * v_rate / 100 * rng.randrange(1, 4))
        new_cost, bought = r(120000, 360000, 12000), rng.choice(BUY_MONTHS)
        months = MONTHS_LEFT[bought]
        dep_eq = money((eq_cost - eq_acc) * eq_rate / 100)
        dep_old = money(v_cost * v_rate / 100)
        dep_new = money(new_cost * v_rate / 100 * months / 12)
        dep_v = dep_old + dep_new
        acc_v = v_acc + dep_v
        cv_v = v_cost + new_cost - acc_v
        items = [
            Num("dep_eq", "Depreciation on equipment for the year", dep_eq, marks=2),
            Num("cv_eq", "Carrying value of equipment at year end", eq_cost - eq_acc - dep_eq,
                compute=lambda v: eq_cost - eq_acc - val(v, "dep_eq", dep_eq)),
            Num("dep_old", "Depreciation on the old vehicles", dep_old),
            Num("dep_new", "Depreciation on the new vehicle", dep_new, marks=2),
            Num("dep_v", "Total depreciation on vehicles", dep_v,
                compute=lambda v: val(v, "dep_old", dep_old) + val(v, "dep_new", dep_new)),
            Num("acc_v", "Accumulated depreciation on vehicles at year end", acc_v,
                compute=lambda v: v_acc + val(v, "dep_v", dep_v)),
            Num("cv_v", "Carrying value of vehicles at year end", cv_v,
                compute=lambda v: v_cost + new_cost - val(v, "acc_v", acc_v)),
        ]
        facts = [("Business", f"{business}, {town}"), ("Year end", "28 February 2027"),
                 ("Equipment at cost", rands(eq_cost)),
                 ("Accumulated depreciation on equipment (1 March 2026)", rands(eq_acc)),
                 ("Equipment depreciation", f"{eq_rate}% p.a. on the diminishing balance"),
                 ("Vehicles at cost (1 March 2026)", rands(v_cost)),
                 ("Accumulated depreciation on vehicles (1 March 2026)", rands(v_acc)),
                 ("New vehicle bought", f"{bought} 2026 for {rands(new_cost)}"),
                 ("Vehicle depreciation", f"{v_rate}% p.a. on cost")]
        notes = (f"Equipment: ({rands(eq_cost)} - {rands(eq_acc)}) x {eq_rate}% = {rands(dep_eq)}. "
                 f"Old vehicles: {rands(v_cost)} x {v_rate}% = {rands(dep_old)} for the full year. "
                 f"New vehicle: {rands(new_cost)} x {v_rate}% x {months}/12 = {rands(dep_new)}, "
                 "because it was used for only part of the year. Carrying value = cost - "
                 "accumulated depreciation.")
        q = self.question(seed, f"Calculate depreciation for {business} for the year ended 28 "
                          "February 2027.", facts, items, notes, SOURCE_MTG)
        return q, items


DRILL = register(DepreciationDrill())
place(DRILL.id, CapsPlacement(10, 2, 1, "Fixed assets: calculation and recording of depreciation "
                              "(cost price/straight line and diminishing balance methods)",
                              MTG_SRC))
