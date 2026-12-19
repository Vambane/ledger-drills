"""Grade 10 Salaries and wages: salary scales and notch increases."""
from __future__ import annotations

import random
from decimal import Decimal

from ..curriculum import CapsPlacement, place
from ..money import money
from . import register
from ._g10 import BUSINESSES, CAPS_SRC, SOURCE_CAPS, FieldsDrill, Num, Pick, pct, rands, val

WORKERS = ["L. Mabaso", "S. Daniels", "P. Govender", "K. Mahlangu", "A. Ferreira", "N. Zulu"]
POSTS = ["bookkeeper", "sales assistant", "storeman", "receptionist", "driver"]


class SalaryScalesDrill(FieldsDrill):
    id = "g10-salary-scales"
    topic = "Salaries and wages"
    title = "Salaries and wages: salary scales and notches"

    def build(self, seed: int):
        rng = random.Random(seed)
        _, business, town = rng.choice(BUSINESSES)
        worker, post = rng.choice(WORKERS), rng.choice(POSTS)
        notch = Decimal(rng.randrange(6000, 18000, 600))
        steps = rng.randrange(5, 11)
        low = Decimal(rng.randrange(120000, 300000, 1200))
        high = low + notch * steps
        now = rng.randrange(1, steps - 1)
        current = low + notch * now
        new = current + notch
        monthly = money(new / 12)
        rise = pct(new - current, current, "0.1")
        left = steps - now - 1
        items = [
            Num("current", "Annual salary this year", current),
            Num("new", "Annual salary next year, one notch up", new,
                compute=lambda v: val(v, "current", current) + notch),
            Num("monthly", "Gross monthly salary next year", monthly, tol=Decimal("0.01"),
                compute=lambda v: money(val(v, "new", new) / 12)),
            Num("rise", "Percentage increase of the notch (%)", rise, tol=Decimal("0.1"),
                kind="pct", compute=lambda v: pct(val(v, "new", new) - val(v, "current", current),
                                                  val(v, "current", current) or 1, "0.1")),
            Num("left", "Notch increases still possible after next year", Decimal(left),
                kind="count"),
            Pick("top", "When the top of the scale is reached, can the salary still rise by "
                 "notches on this scale?", ("Yes", "No"), "No"),
        ]
        facts = [("Employer", f"{business}, {town}"), ("Worker", f"{worker}, {post}"),
                 ("Salary scale", f"{rands(low)} - {rands(high)} per year"),
                 ("Notch increase", f"{rands(notch)} per year"),
                 ("This year", f"{now} notch(es) above the minimum of the scale"),
                 ("Next year", "the worker moves up one notch")]
        notes = ("A salary scale runs from a minimum to a maximum in equal steps called notches. "
                 f"Salary = minimum + notches x {rands(notch)}. Moving up one notch adds one "
                 "notch increase; monthly gross = annual salary / 12. Percentage increase = "
                 "increase / old salary x 100. At the maximum the worker can only get more through "
                 "a general increase or promotion to a higher scale.")
        q = self.question(seed, f"Use the salary scale of {worker} at {business} to answer the "
                          "questions.", facts, items, notes, SOURCE_CAPS)
        return q, items


DRILL = register(SalaryScalesDrill())
place(DRILL.id, CapsPlacement(10, 2, 1, "Salaries and wages: calculations using salary and wage "
                              "scales and notch increases", CAPS_SRC))
