"""Grade 10 Cost accounting: indirect costs, work-in-process and cost of finished goods.

The 2023/24 DBE Grade 10 Annual Teaching Plan (term 4) lists direct and indirect materials,
direct and indirect labour, factory overheads, prime cost, fixed and variable costs and
work-in-progress, with emphasis on basic calculations.
"""
from __future__ import annotations

import random
from decimal import Decimal

from ..curriculum import CapsPlacement, place
from ..money import money
from . import register
from ._g10 import CAPS_SRC, SOURCE_CAPS, FieldsDrill, Num, Pick, rands, val

KINDS = ("Direct materials", "Indirect materials", "Direct labour", "Indirect labour",
         "Other factory overhead")
FIRMS = [("Ubuntu Furniture", "chairs", "Wood", "Carpenters' wages", "Glue and sandpaper",
          "Wages of the factory cleaner"),
         ("Kasi Bakery", "cakes", "Flour, sugar and eggs", "Bakers' wages",
          "Baking paper and cleaning materials", "Salary of the bakery supervisor"),
         ("Thuso Uniforms", "school blazers", "Fabric", "Machinists' wages",
          "Thread and machine oil", "Wages of the factory security guard"),
         ("Mzansi Leatherworks", "handbags", "Leather", "Wages of the leather workers",
          "Polish and stitching thread", "Salary of the factory foreman")]
OTHER = ["Factory rent", "Water and electricity of the factory", "Depreciation on factory "
         "machines", "Insurance on the factory building"]


class CostProductionDrill(FieldsDrill):
    id = "g10-cost-production"
    topic = "Cost accounting"
    title = "Cost accounting: work-in-process and cost of finished goods"

    def build(self, seed: int):
        rng = random.Random(seed)
        firm, product, dm_l, dl_l, im_l, il_l = rng.choice(FIRMS)
        other_l = rng.choice(OTHER)
        r = lambda lo, hi, step: Decimal(rng.randrange(lo, hi, step))  # noqa: E731
        raw_open, raw_buy, raw_close = r(5000, 30000, 100), r(60000, 200000, 500), \
            r(5000, 30000, 100)
        dl, im, il, other = r(40000, 150000, 500), r(2000, 12000, 100), r(15000, 60000, 500), \
            r(6000, 30000, 100)
        wip_open, wip_close = r(3000, 25000, 100), r(3000, 25000, 100)
        units = rng.choice([400, 500, 800, 1000, 1200, 1500, 2000])
        dm = raw_open + raw_buy - raw_close
        prime = dm + dl
        foh = im + il + other
        total = prime + foh
        finished = total + wip_open - wip_close
        unit = money(finished / units)
        order = rng.sample([(dm_l, KINDS[0]), (im_l, KINDS[1]), (dl_l, KINDS[2]),
                            (il_l, KINDS[3]), (other_l, KINDS[4])], 5)
        items = [Pick(f"k{i + 1}", f"{label}: type of cost", KINDS, kind)
                 for i, (label, kind) in enumerate(order)]
        items.append(Pick("wip", "Work-in-process at the end of the year is", (
            "Products started but not yet finished", "Finished products not yet sold",
            "Raw materials not yet used"), "Products started but not yet finished"))
        items += [
            Num("dm", "Direct materials used", dm),
            Num("prime", "Prime cost", prime, compute=lambda v: val(v, "dm", dm) + dl),
            Num("foh", "Factory overhead cost", foh),
            Num("total", "Total manufacturing cost", total,
                compute=lambda v: val(v, "prime", prime) + val(v, "foh", foh)),
            Num("finished", "Cost of production of finished goods", finished, marks=2,
                compute=lambda v: val(v, "total", total) + wip_open - wip_close),
            Num("unit", f"Cost to make one of the {product}", unit, tol=Decimal("0.01"),
                compute=lambda v: money(val(v, "finished", finished) / units)),
        ]
        facts = [("Business", f"{firm}, a manufacturer of {product}"),
                 (f"{dm_l}: stock on 1 March 2026", rands(raw_open)),
                 (f"{dm_l}: bought during the year", rands(raw_buy)),
                 (f"{dm_l}: stock on 28 February 2027", rands(raw_close)),
                 (dl_l, rands(dl)), (im_l, rands(im)), (il_l, rands(il)), (other_l, rands(other)),
                 ("Work-in-process on 1 March 2026", rands(wip_open)),
                 ("Work-in-process on 28 February 2027", rands(wip_close)),
                 ("Units finished during the year", str(units))]
        notes = ("Direct materials used = opening stock of raw materials + purchases - closing "
                 "stock. Prime cost = direct materials + direct labour. Indirect materials, "
                 "indirect labour (workers who do not make the product themselves) and other "
                 "factory costs are factory overheads. Cost of production of finished goods = "
                 "total manufacturing cost + opening work-in-process - closing work-in-process. "
                 f"Unit cost = cost of finished goods / {units} units.")
        q = self.question(seed, f"Classify the costs of {firm} for the year ended 28 February "
                          "2027, then calculate the amounts.", facts, items, notes, SOURCE_CAPS)
        return q, items


DRILL = register(CostProductionDrill())
place(DRILL.id, CapsPlacement(10, 4, 1, "Cost accounting: direct and indirect materials and "
                              "labour, factory overheads, prime cost and work-in-process",
                              CAPS_SRC))
