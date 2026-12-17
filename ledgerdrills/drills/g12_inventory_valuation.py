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
        closing_units = rng.randrange(10, units[-1] + units[-2] + 1)  # may span two layers
        sold = total_units - closing_units
        price = int(costs[-1] * rng.choice([1.35, 1.4, 1.5, 1.6, 1.75])) // 10 * 10
        sales = Decimal(sold * price)

        closing_wa = money(total_cost * closing_units / total_units)
        closing_fifo = fifo_closing(layers, closing_units)
        cos_wa = total_cost - closing_wa
        gp_wa = sales - cos_wa

        def c_cos(v):
            x = v.get("closing_wa")
            return total_cost - (closing_wa if x is None else x)

        def c_gp(v):
            x = v.get("cost_of_sales_wa")
            return sales - (cos_wa if x is None else x)

        specs = [
            FieldSpec("closing_wa", "Closing stock: weighted average", closing_wa,
                      tolerance=Decimal("1.00")),
            FieldSpec("closing_fifo", "Closing stock: FIFO", closing_fifo),
            FieldSpec("cost_of_sales_wa", "Cost of sales: weighted average", cos_wa,
                      compute=c_cos),
            FieldSpec("gross_profit_wa", "Gross profit: weighted average", gp_wa,
                      compute=c_gp),
        ]
        d1, d2, d3 = rng.choice(PURCHASE_DATES)
        q = Question(
            drill_id=self.id, seed=seed, title=self.title, grade=self.grade,
            paper=self.paper, topic=self.topic,
            instructions=(f"{business} sells one product: {items}. The financial year ended "
                          "28 February 2027. All units not on hand at year end were sold. "
                          "Calculate the amounts below. Round to the nearest cent."),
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
