"""Grade 11 inventory systems: cost of sales and gross profit under the periodic system,
and the differences between the periodic and perpetual systems."""
from __future__ import annotations

from decimal import Decimal

from ..marking import FieldSpec
from . import register
from ._g11 import SURNAMES, Choice, FieldsDrill, g11_place, rands, shuffled, val

CONCEPTS = [
    ("Under the periodic system, closing stock is found by",
     ["a physical stock count", "the balance of the Trading stock account",
      "the Cost of sales account"], "a physical stock count"),
    ("Under the periodic system, goods bought for resale are debited to",
     ["Purchases", "Trading stock", "Cost of sales"], "Purchases"),
    ("The system that records cost of sales every time goods are sold is the",
     ["perpetual system", "periodic system"], "perpetual system"),
    ("The system that shows stock losses by comparing the stock account with a count is the",
     ["perpetual system", "periodic system"], "perpetual system"),
    ("Carriage on purchases under the periodic system is",
     ["added to the cost of purchases", "an operating expense", "deducted from sales"],
     "added to the cost of purchases"),
]


class PeriodicInventoryDrill(FieldsDrill):
    id = "g11-periodic-inventory"
    topic = "Inventory systems"
    title = "Periodic inventory system: cost of sales"

    def parts(self, rng):
        business = f"{rng.choice(SURNAMES)} Hardware"
        opening = rng.randrange(60_000, 250_001, 10)
        purchases = rng.randrange(500_000, 1_500_001, 10)
        returns = rng.randrange(5_000, 30_001, 10)
        carriage = rng.randrange(4_000, 25_001, 10)
        customs = rng.randrange(0, 20_001, 10)
        closing = rng.randrange(50_000, 260_001, 10)
        markup = rng.choice([40, 50, 60, 75])
        net_purch = purchases - returns + carriage + customs
        cos = opening + net_purch - closing
        sales_gross = cos * (100 + markup) // 100 + rng.randrange(5_000, 20_001, 10)
        allowances = rng.randrange(3_000, 20_001, 10)
        net_sales = sales_gross - allowances
        gp = net_sales - cos

        def c_cos(v):
            return opening + val(v, "net_purch", net_purch) - closing

        def c_gp(v):
            return val(v, "net_sales", net_sales) - val(v, "cos", cos)

        parts = [
            FieldSpec("net_purch", "Net purchases (including costs to bring goods in)",
                      Decimal(net_purch), 2),
            FieldSpec("cos", "Cost of sales", Decimal(cos), 2, compute=c_cos),
            FieldSpec("net_sales", "Net sales", Decimal(net_sales)),
            FieldSpec("gp", "Gross profit", Decimal(gp), 2, compute=c_gp),
        ] + [Choice(f"q{i + 1}", label, shuffled(rng, opts), answer)
             for i, (label, opts, answer) in enumerate(rng.sample(CONCEPTS, 3))]
        facts = [
            ("Trading stock, 1 March 2026", rands(opening)),
            ("Purchases / Returns to suppliers", f"{rands(purchases)} / {rands(returns)}"),
            ("Carriage on purchases / Customs duties", f"{rands(carriage)} / {rands(customs)}"),
            ("Trading stock per count, 28 February 2027", rands(closing)),
            ("Sales / Debtors' allowances", f"{rands(sales_gross)} / {rands(allowances)}"),
        ]
        notes = (f"With the periodic system there is no running Cost of sales account, so it is "
                 f"worked out at year end: opening stock + net purchases - closing stock. Net "
                 f"purchases = {rands(purchases)} - {rands(returns)} + {rands(carriage)} + "
                 f"{rands(customs)} = {rands(net_purch)}; cost of sales = {rands(cos)}. Gross "
                 f"profit = net sales {rands(net_sales)} - cost of sales = {rands(gp)}. The "
                 f"perpetual system updates trading stock and cost of sales at every sale.")
        instructions = (f"{business} uses the periodic inventory system. Its year ended "
                        "28 February 2027. Calculate the amounts below and answer the questions.")
        return parts, instructions, facts, notes


DRILL = register(PeriodicInventoryDrill())
g11_place(DRILL.id, 3, "Inventory systems: periodic and perpetual stock systems")
