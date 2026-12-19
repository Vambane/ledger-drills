"""Grade 10 Cost accounting: classify costs and calculate prime cost and unit cost."""
from __future__ import annotations

import random
from decimal import Decimal

from ..curriculum import CapsPlacement, place
from ..money import money
from . import register
from ._g10 import CAPS_SRC, SOURCE_CAPS, FieldsDrill, Num, Pick, rands, val

TYPES = ("Direct materials", "Direct labour", "Factory overhead cost")
FIRMS = [("Ubuntu Furniture", "tables", "Wood used in the tables", "Carpenters' wages"),
         ("Kasi Bakery", "loaves", "Flour and yeast", "Bakers' wages"),
         ("Thuso Uniforms", "school shirts", "Fabric for the shirts", "Machinists' wages")]
# (label, type, behaviour)
OVERHEADS = [("Factory rent", "Fixed"), ("Factory supervisor's salary", "Fixed"),
             ("Depreciation on factory machines", "Fixed"), ("Insurance on the factory", "Fixed"),
             ("Glue, thread and other indirect materials", "Variable")]


class CostAccountingDrill(FieldsDrill):
    id = "g10-cost-accounting"
    topic = "Cost accounting"
    title = "Cost accounting: cost concepts and basic calculations"

    def build(self, seed: int):
        rng = random.Random(seed)
        firm, product, dm_label, dl_label = rng.choice(FIRMS)
        ovh = rng.sample(OVERHEADS, 3)
        cost_items = [(dm_label, "Direct materials", "Variable"),
                      (dl_label, "Direct labour", "Variable")] + [(l, TYPES[2], b) for l, b in ovh]
        order = rng.sample(cost_items, len(cost_items))
        items = [Pick(f"type{i + 1}", f"{label}: type of cost", TYPES, kind)
                 for i, (label, kind, _) in enumerate(order)]
        items += [Pick(f"beh{i + 1}", f"{label}: fixed or variable", ("Fixed", "Variable"), beh)
                  for i, (label, _, beh) in enumerate(order[:2])]
        dm = Decimal(rng.randrange(40000, 150000, 500))
        dl = Decimal(rng.randrange(30000, 120000, 500))
        oh = [Decimal(rng.randrange(3000, 25000, 100)) for _ in ovh]
        units = rng.choice([500, 800, 1000, 1200, 1500, 2000, 2500])
        prime, foh = dm + dl, sum(oh)
        total = prime + foh
        unit = money(total / units)
        items += [
            Num("prime", "Prime cost", prime),
            Num("foh", "Total factory overhead cost", foh),
            Num("total", "Total cost of production", total,
                compute=lambda v: val(v, "prime", prime) + val(v, "foh", foh)),
            Num("unit", f"Cost to make one of the {product}", unit, tol=Decimal("0.01"),
                compute=lambda v: money(val(v, "total", total) / units)),
        ]
        notes = ("Direct materials and direct labour go straight into the product; together they "
                 "are the prime cost. Every other factory cost (indirect materials, indirect "
                 "labour, factory rent, depreciation and insurance) is factory overhead. Total "
                 f"production cost = prime cost + overheads; unit cost = total / {units} units. "
                 "Variable costs rise with output; fixed costs stay the same for the period.")
        facts = [("Business", f"{firm}, a manufacturer of {product}"), (dm_label, rands(dm)),
                 (dl_label, rands(dl))] + [(l, rands(a)) for (l, _), a in zip(ovh, oh)] + [
                 ("Units produced (no work-in-process)", str(units))]
        q = self.question(seed, f"Classify the costs of {firm}, then calculate the amounts.",
                          facts, items, notes, SOURCE_CAPS)
        return q, items


DRILL = register(CostAccountingDrill())
place(DRILL.id, CapsPlacement(10, 4, 1, "Cost accounting: cost concepts (direct and indirect "
                              "materials and labour, factory overheads, prime cost, fixed and "
                              "variable costs) and basic calculations", CAPS_SRC))
