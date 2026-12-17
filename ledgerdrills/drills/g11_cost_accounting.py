"""Grade 11 cost accounting: production cost, unit costs, contribution and break-even."""
from __future__ import annotations

import math
from decimal import Decimal

from ..marking import FieldSpec
from ..money import money
from . import register
from ._g11 import SURNAMES, Choice, FieldsDrill, g11_place, rands, shuffled, val

PRODUCTS = [("school chairs", "chair"), ("leather belts", "belt"), ("wooden toys", "toy"),
            ("cotton T-shirts", "T-shirt"), ("clay pots", "pot"), ("canvas bags", "bag")]
CLASSIFY = [("Rent of the factory building", "Fixed cost"),
            ("Raw materials used in each unit", "Variable cost"),
            ("Wages paid per unit produced", "Variable cost"),
            ("Insurance on factory equipment", "Fixed cost"),
            ("Commission of 5% on each sale", "Variable cost"),
            ("Salary of the office manager", "Fixed cost")]


class CostAccountingDrill(FieldsDrill):
    id = "g11-cost-accounting"
    topic = "Cost accounting"
    title = "Cost accounting: unit costs and break-even"

    def parts(self, rng):
        business = f"{rng.choice(SURNAMES)} Manufacturers"
        items, item = rng.choice(PRODUCTS)
        units = rng.randrange(4_000, 20_001, 100)
        dm, dl, fov, sdv = (rng.randrange(lo, hi) for lo, hi in
                            ((40, 160), (25, 90), (5, 25), (3, 15)))
        fof = rng.randrange(150_000, 500_001, 1_000)
        adm = rng.randrange(120_000, 400_001, 1_000)
        sdf = rng.randrange(40_000, 150_001, 1_000)
        var_unit = dm + dl + fov + sdv
        fixed = fof + adm + sdf
        price = (var_unit + math.ceil(Decimal(fixed) / units * Decimal(rng.choice(["1.3", "1.6", "2"])))
                 + rng.randrange(5, 30))

        prime = (dm + dl) * units
        production = prime + fov * units + fof
        unit_prod = money(Decimal(production) / units)
        contribution = price - var_unit
        be = math.ceil(Decimal(fixed) / contribution)
        profit = contribution * units - fixed

        def c_prod(v):
            return val(v, "prime", prime) + fov * units + fof

        def c_unit(v):
            return money(val(v, "production", production) / units)

        def c_contr(v):
            return price - val(v, "var_unit", var_unit)

        def c_be(v):
            c = val(v, "contribution", contribution)
            return Decimal(math.ceil(val(v, "fixed", fixed) / c)) if c > 0 else Decimal(-1)

        def c_profit(v):
            return val(v, "contribution", contribution) * units - val(v, "fixed", fixed)

        picks = rng.sample(CLASSIFY, 2)
        parts = [
            FieldSpec("prime", "Prime cost (direct materials + direct labour)", Decimal(prime)),
            FieldSpec("production", "Total cost of production", Decimal(production), 2,
                      compute=c_prod),
            FieldSpec("unit_prod", f"Cost of production per {item}", unit_prod, 2, compute=c_unit,
                      tolerance=Decimal("0.01")),
            FieldSpec("var_unit", f"Total variable cost per {item}", Decimal(var_unit), 2),
            FieldSpec("fixed", "Total fixed costs", Decimal(fixed), 2),
            FieldSpec("contribution", f"Contribution per {item}", Decimal(contribution),
                      compute=c_contr),
            FieldSpec("be", "Break-even point (units)", Decimal(be), 2, compute=c_be,
                      tolerance=Decimal("1.00")),
            FieldSpec("profit", "Net profit for the year", Decimal(profit), 2, compute=c_profit),
        ] + [Choice(f"cls{i + 1}", f"{text} is a", shuffled(rng, ["Fixed cost", "Variable cost"]),
                    answer) for i, (text, answer) in enumerate(picks)]
        facts = [
            ("Units made and sold", f"{units:,} {items}".replace(",", " ")),
            ("Selling price", f"{rands(price)} per {item}"),
            (f"Variable costs per {item}", f"direct materials {rands(dm)}; direct labour "
                                           f"{rands(dl)}; factory overheads {rands(fov)}; "
                                           f"selling and distribution {rands(sdv)}"),
            ("Fixed costs for the year", f"factory overheads {rands(fof)}; administration "
                                         f"{rands(adm)}; selling and distribution {rands(sdf)}"),
        ]
        notes = (f"Prime cost is direct materials plus direct labour for all units: "
                 f"{rands(prime)}. Add all factory overheads for the cost of production: "
                 f"{rands(production)}, or {rands(unit_prod)} per {item}. Variable cost per unit "
                 f"adds every per-unit cost ({rands(var_unit)}); fixed costs add the fixed "
                 f"factory, administration and selling costs ({rands(fixed)}). Contribution "
                 f"{rands(price)} - {rands(var_unit)} = {rands(contribution)}; break-even "
                 f"{rands(fixed)} / {rands(contribution)} = {be} units (rounded up). Profit = "
                 f"contribution x units - fixed costs = {rands(profit)}.")
        instructions = (f"{business} makes {items}. There was no opening or closing stock. "
                        "Calculate the amounts below.")
        return parts, instructions, facts, notes


DRILL = register(CostAccountingDrill())
g11_place(DRILL.id, 3, "Cost accounting: variable and fixed costs, unit costs, contribution "
          "and break-even point")
