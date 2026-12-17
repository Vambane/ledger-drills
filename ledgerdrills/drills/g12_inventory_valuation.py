"""Grade 12 inventory valuation drill: weighted average and FIFO."""
from __future__ import annotations

import random
from decimal import Decimal

from ..marking import FieldSpec, MarkResult, mark_fields
from ..money import fmt, money
from . import register
from .base import Question

TRADERS = [
    ("Mthembu Cycles", "bicycle", "bicycles"),
    ("Kaap Coffee Supplies", "espresso machine", "espresso machines"),
    ("Ndlovu Solar", "solar panel", "solar panels"),
    ("Hendricks Appliances", "microwave oven", "microwave ovens"),
    ("Moyo Mobile", "smartphone", "smartphones"),
    ("Zulu Office Furniture", "office chair", "office chairs"),
    ("Barnard Braai Co.", "gas braai", "gas braais"),
]
PURCHASE_DATES = [("30 April 2026", "31 August 2026", "31 December 2026"),
                  ("31 May 2026", "30 September 2026", "31 January 2027"),
                  ("30 June 2026", "31 October 2026", "15 February 2027")]


def fifo_closing(layers: list[tuple[int, int]], closing_units: int) -> Decimal:
    """layers oldest first as (units, unit cost); closing stock taken from the newest."""
    left, value = closing_units, Decimal(0)
    for units, cost in reversed(layers):
        take = min(units, left)
        value += take * cost
        left -= take
        if not left:
            break
    return money(value)


class InventoryValuationDrill:
    id = "g12-inventory-valuation"
    grade = 12
    paper = 2
    topic = "Inventory valuation"
    title = "Inventory valuation: weighted average and FIFO"

    def build(self, seed: int):
        rng = random.Random(seed)
        business, item, items = rng.choice(TRADERS)
        base = rng.randrange(400, 6001, 50)
        costs = [base]
        for _ in range(3):
            costs.append(costs[-1] + rng.randrange(0, max(base // 10, 50) + 1, 10))
        units = [rng.randrange(20, 121, 5)] + [rng.randrange(40, 241, 5) for _ in range(3)]
        layers = list(zip(units, costs))
        total_units = sum(units)
        total_cost = Decimal(sum(u * c for u, c in layers))
        # as in NSC P2 Nov 2024 Q2.1.3: FIFO closing stock always spans the last two purchases
        closing_units = rng.randrange(units[-1] + 1, units[-1] + units[-2])
        sold = total_units - closing_units
        d1, d2, d3 = rng.choice(PURCHASE_DATES)
        price = int(costs[-1] * rng.choice([1.35, 1.4, 1.5, 1.6, 1.75])) // 10 * 10
        sales = Decimal(sold * price)

        unit_cost_wa = money(total_cost / total_units)
        # memo and Mind the Gap both multiply the (rounded) unit cost by the units on hand
        closing_wa = money(unit_cost_wa * closing_units)
        closing_fifo = fifo_closing(layers, closing_units)
        newest_units, newest_cost = layers[-1]
        older_units = closing_units - newest_units
        cos_wa = total_cost - closing_wa
        gp_wa = sales - cos_wa
        cos_fifo = total_cost - closing_fifo
        gp_fifo = sales - cos_fifo

        def val(v, key, model):
            x = v.get(key)
            return model if x is None else x

        def c_unit(v):  # one part correct: learner's numerator / denominator
            u = val(v, "units_available", Decimal(total_units))
            return money(val(v, "cost_available", total_cost) / u)

        def c_closing_wa(v):  # two method marks: 2.1.1 x units on hand
            return money(val(v, "unit_cost_wa", unit_cost_wa) * closing_units)

        def c_older_units(v):  # method mark: both quantities must add up to units on hand
            return closing_units - val(v, "fifo_newest_units", Decimal(newest_units))

        def c_fifo(v):  # one part correct: learner's units x costs, both parts added
            return (val(v, "fifo_newest_units", Decimal(newest_units))
                    * val(v, "fifo_newest_cost", Decimal(newest_cost))
                    + val(v, "fifo_older_units", Decimal(older_units))
                    * val(v, "fifo_older_cost", Decimal(layers[-2][1])))

        def c_cos(v):
            return val(v, "cost_available", total_cost) - val(v, "closing_wa", closing_wa)

        def c_gp(v):
            return sales - val(v, "cost_of_sales_wa", cos_wa)

        def c_cos_fifo(v):
            return val(v, "cost_available", total_cost) - val(v, "closing_fifo", closing_fifo)

        def c_gp_fifo(v):
            return sales - val(v, "cost_of_sales_fifo", cos_fifo)

        # Mark split follows the NSC P2 Nov 2024 marking guideline, Q2.1.1 and Q2.1.3:
        # numerator 2, denominator 2, answer 1 (one part correct); FIFO units and unit cost
        # 1 mark each per purchase (earlier units are a method mark: must add up to units
        # on hand), total 1 (learner's own units x costs).
        specs = [
            FieldSpec("cost_available", "Weighted average: total cost of goods available",
                      total_cost, marks=2),
            FieldSpec("units_available", "Weighted average: total units available",
                      Decimal(total_units), marks=2),
            FieldSpec("unit_cost_wa", "Weighted average cost of one unit", unit_cost_wa,
                      compute=c_unit, tolerance=Decimal("0.01")),
            FieldSpec("closing_wa", "Closing stock: weighted average", closing_wa, marks=2,
                      compute=c_closing_wa, tolerance=Decimal("1.00")),
            FieldSpec("fifo_newest_units", f"FIFO: units from the {d3} purchase",
                      Decimal(newest_units)),
            FieldSpec("fifo_newest_cost", f"FIFO: unit cost of the {d3} purchase",
                      Decimal(newest_cost)),
            FieldSpec("fifo_older_units", f"FIFO: remaining units from the {d2} purchase",
                      Decimal(older_units), compute=c_older_units),
            FieldSpec("fifo_older_cost", f"FIFO: unit cost of the {d2} purchase",
                      Decimal(layers[-2][1])),
            FieldSpec("closing_fifo", "Closing stock: FIFO (both parts added)", closing_fifo,
                      compute=c_fifo),
            FieldSpec("cost_of_sales_wa", "Cost of sales: weighted average", cos_wa,
                      compute=c_cos),
            FieldSpec("gross_profit_wa", "Gross profit: weighted average", gp_wa,
                      compute=c_gp),
            # Mind the Gap (DBE 2014), chapter 6 worked example: closing stock, cost of sales
            # and gross profit under both FIFO and weighted average.
            FieldSpec("cost_of_sales_fifo", "Cost of sales: FIFO", cos_fifo,
                      compute=c_cos_fifo),
            FieldSpec("gross_profit_fifo", "Gross profit: FIFO", gp_fifo, compute=c_gp_fifo),
        ]
        q = Question(
            drill_id=self.id, seed=seed, title=self.title, grade=self.grade,
            paper=self.paper, topic=self.topic,
            instructions=(f"{business} sells one product: {items}. The financial year ended "
                          "28 February 2027. All units not on hand at year end were sold. "
                          "Calculate the amounts below, showing the FIFO closing stock in its two parts. "
                          "Round to the nearest cent."),
            facts=[
                ("Opening stock (1 March 2026)", f"{units[0]} units at {fmt(Decimal(costs[0]))} each"),
                (f"Purchases {d1}", f"{units[1]} units at {fmt(Decimal(costs[1]))} each"),
                (f"Purchases {d2}", f"{units[2]} units at {fmt(Decimal(costs[2]))} each"),
                (f"Purchases {d3}", f"{units[3]} units at {fmt(Decimal(costs[3]))} each"),
                ("Units on hand (28 February 2027)", str(closing_units)),
                ("Selling price", f"{fmt(Decimal(price))} per {item}"),
            ],
            form="fields", fields=[(s.key, s.label) for s in specs],
            model_answer=[(s.label, fmt(s.model)) for s in specs],
        )
        facts = dict(layers=layers, closing_units=closing_units, total_cost=total_cost,
                     total_units=total_units, sales=sales)
        return q, specs, facts

    def generate(self, seed: int) -> Question:
        return self.build(seed)[0]

    def specs(self, seed: int) -> list[FieldSpec]:
        return self.build(seed)[1]

    def mark(self, question: Question, form: dict[str, str]) -> MarkResult:
        specs = self.specs(question.seed)
        return mark_fields(specs, {s.key: form.get(s.key, "") for s in specs})


DRILL = register(InventoryValuationDrill())
