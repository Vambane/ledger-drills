"""Grade 10 Indigenous bookkeeping: informal versus formal traders, and pricing a product."""
from __future__ import annotations

import random
from decimal import Decimal

from ..curriculum import CapsPlacement, place
from ..money import money
from . import register
from ._g10 import CAPS_SRC, SOURCE_CAPS, FieldsDrill, Num, Pick, rands, val

OPTIONS = ("Informal trader", "Formal business")
POOL = [
    ("Usually keeps no journals or ledgers; any records are in a notebook.", "Informal trader"),
    ("The owner often uses the same purse for personal and business money.", "Informal trader"),
    ("Is registered with CIPC or SARS and must keep proper accounting records.",
     "Formal business"),
    ("Prepares financial statements at year end, applying GAAP.", "Formal business"),
    ("Employees receive payslips showing PAYE and UIF deductions.", "Formal business"),
    ("Often buys stock in small amounts with cash and sells from a stall or home.",
     "Informal trader"),
]
TRADERS = [
    ("Mama Zodwa", "vetkoek", "a batch"),
    ("Bra Themba", "packets of chips", "a box"),
    ("Auntie Fatima", "samoosas", "a batch"),
    ("Lindiwe", "hair braiding kits", "a carton"),
    ("Sizwe", "phone chargers", "a box"),
]


class IndigenousBookkeepingDrill(FieldsDrill):
    id = "g10-indigenous-bookkeeping"
    topic = "Indigenous bookkeeping"
    title = "Informal and formal traders"

    def build(self, seed: int):
        rng = random.Random(seed)
        name, product, lot = rng.choice(TRADERS)
        items = [Pick(f"c{i + 1}", f"{i + 1}. {text}", OPTIONS, answer)
                 for i, (text, answer) in enumerate(rng.sample(POOL, 3))]
        units = rng.choice([20, 24, 30, 40, 50, 60])
        unit_cost = Decimal(rng.randrange(150, 2500, 50)) / 100
        lot_cost = unit_cost * units
        markup = rng.choice([25, 40, 50, 60, 80, 100])
        sold = rng.randrange(units // 2, units)
        price = money(unit_cost * (100 + markup) / 100)
        cos = money(unit_cost * sold)
        sales = money(price * sold)
        items += [
            Num("unit_cost", f"Cost price of one of the {product}", unit_cost),
            Num("price", "Selling price of one item", price,
                compute=lambda v: money(val(v, "unit_cost", unit_cost) * (100 + markup) / 100)),
            Num("sales", f"Sales for the {sold} items sold", sales,
                compute=lambda v: money(val(v, "price", price) * sold)),
            Num("cos", "Cost of sales for the items sold", cos,
                compute=lambda v: money(val(v, "unit_cost", unit_cost) * sold)),
            Num("gross_profit", "Gross profit", sales - cos,
                compute=lambda v: val(v, "sales", sales) - val(v, "cos", cos)),
        ]
        notes = (f"Cost of one item = {rands(lot_cost)} / {units} = {rands(unit_cost)}. Selling "
                 f"price = cost + {markup}% mark-up. Sales = price x {sold}; cost of sales = cost "
                 f"x {sold}; gross profit = sales - cost of sales. An informal trader seldom keeps "
                 "these figures, so may not know whether the stall really makes a profit.")
        facts = [("Trader", f"{name}, an informal trader selling {product}"),
                 ("Cost of stock", f"{rands(lot_cost)} for {lot} of {units}"),
                 ("Mark-up on cost", f"{markup}%"), ("Items sold this week", str(sold))]
        q = self.question(seed, "Say whether each statement describes an informal trader or a "
                          f"formal business. Then work out {name}'s figures (to the nearest cent).",
                          facts, items, notes, SOURCE_CAPS)
        return q, items


DRILL = register(IndigenousBookkeepingDrill())
place(DRILL.id, CapsPlacement(10, 1, 1, "Indigenous bookkeeping systems: comparison of the "
                              "bookkeeping of informal and formal traders", CAPS_SRC))
