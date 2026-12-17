"""Grade 12 Paper 2: specific identification and stock-holding indicators.

FIFO and weighted average live in g12_inventory_valuation.py and are not repeated here.
"""
from __future__ import annotations

import random

from ..curriculum import CapsPlacement, place
from ..marking import FieldSpec
from ..money import fmt, money
from . import register
from ._g12p2_common import BASE_SOURCES, BUSINESSES, D, P2Drill, Pick, pct, plain, val

PRODUCTS = [("Classic Motors", "restored car", "CAR"), ("Bay Boats", "ski boat", "BT"),
            ("Kloof Pianos", "upright piano", "PN"), ("Ridge Bikes", "motorbike", "MB"),
            ("Heritage Art", "framed artwork", "ART")]


class SpecificIdentificationDrill(P2Drill):
    id = "g12p2-specific-identification"
    topic = "Inventory valuation"
    title = "Inventory valuation: specific identification"
    plain_keys = frozenset({"gp_pct"})

    def build(self, seed):
        rng = random.Random(seed)
        shop, item, code = rng.choice(PRODUCTS)
        n = 6
        prices = [D(rng.randrange(40, 400) * 1000) for _ in range(n)]
        carriage = [D(rng.randrange(5, 60) * 100) for _ in range(n)]
        costs = [p + c for p, c in zip(prices, carriage)]
        sold = sorted(rng.sample(range(n), rng.randrange(3, 5)))
        markups = {i: D(rng.choice([25, 30, 35, 40, 50])) for i in sold}
        sell = {i: pct(costs[i] * (100 + markups[i]) / 100 / 1000, "1") * 1000 for i in sold}
        closing = sum((costs[i] for i in range(n) if i not in sold), D(0))
        cos = sum((costs[i] for i in sold), D(0))
        sales = sum(sell.values(), D(0))
        gp = sales - cos
        gp_pct = pct(gp / cos * 100)
        probe = rng.choice(sold)

        def c_gp(v):
            return val(v, "sales", sales) - val(v, "cos", cos)

        def c_pct(v):
            return pct(val(v, "gp", gp) / val(v, "cos", cos) * 100)
        items = [
            FieldSpec("unit_cost", f"Cost price of {code}{probe + 1}", costs[probe]),
            FieldSpec("closing", "Value of closing stock", closing, marks=3),
            FieldSpec("cos", "Cost of sales", cos, marks=3),
            FieldSpec("sales", "Sales", sales),
            FieldSpec("gp", "Gross profit", gp, compute=c_gp),
            FieldSpec("gp_pct", "Gross profit on cost of sales (%, one decimal)", gp_pct,
                      marks=2, compute=c_pct, tolerance=D("0.1")),
            Pick("why", "Why is specific identification suitable here?",
                 "Each item is unique and of high value, so its own cost can be traced",
                 ["Each item is unique and of high value, so its own cost can be traced",
                  "It always gives the highest gross profit",
                  "Prices of the items never change",
                  "It is the only method SARS allows"]),
        ]
        facts = []
        for i in range(n):
            status = f"sold for {fmt(sell[i])}" if i in sold else "on hand at year end"
            facts.append((f"{code}{i + 1}", f"invoice price {fmt(prices[i])}; transport to the "
                          f"showroom {fmt(carriage[i])}; {status}"))
        notes = ("Under specific identification each item carries its own cost: the purchase "
                 "price plus costs to get it to the showroom, such as transport. Closing stock is "
                 "the cost of the items still on hand; cost of sales is the cost of the items "
                 "sold. Gross profit on cost of sales is gross profit / cost of sales x 100.")
        return self.fields_question(
            seed, f"{shop} sells one-of-a-kind items ({item}s). There was no opening stock. "
            "Use the specific identification method.", facts, items, notes, rng,
            check=dict(total=closing + cos, costs=sum(costs, D(0))))


class StockIndicatorsDrill(P2Drill):
    id = "g12p2-stock-indicators"
    topic = "Inventory"
    title = "Stock turnover rate and stockholding period"
    plain_keys = frozenset({"turnover", "holding"})

    def build(self, seed):
        rng = random.Random(seed)
        opening = D(rng.randrange(80, 400) * 1000)
        closing = D(rng.randrange(80, 400) * 1000)
        purchases = D(rng.randrange(600, 2400) * 1000)
        carriage = D(rng.randrange(10, 80) * 500)
        returns = D(rng.randrange(5, 60) * 500)
        cos = opening + purchases + carriage - returns - closing
        avg = (opening + closing) / 2
        turnover = pct(cos / avg)
        holding = pct(avg / cos * 365, "1")
        step = D(rng.choice(["1", "1.5", "2"]))
        last_turn = turnover + step if turnover <= 2 or rng.random() < 0.5 else turnover - step
        faster = "Faster than last year" if turnover > last_turn else "Slower than last year"

        def c_turn(v):
            return pct(val(v, "cos", cos) / val(v, "avg", avg))

        def c_hold(v):
            return pct(val(v, "avg", avg) / val(v, "cos", cos) * 365, "1")
        items = [
            FieldSpec("cos", "Cost of sales", cos, marks=3),
            FieldSpec("avg", "Average stock", money(avg), marks=2),
            FieldSpec("turnover", "Stock turnover rate (times, one decimal)", turnover, marks=2,
                      compute=c_turn, tolerance=D("0.1")),
            FieldSpec("holding", "Stockholding period (days)", holding, marks=2,
                      compute=c_hold, tolerance=D("1")),
            Pick("trend", f"Last year's stock turnover rate was {plain(last_turn)} times. Is stock "
                 "selling faster or slower this year?", faster,
                 ["Faster than last year", "Slower than last year"], marks=1),
        ]
        facts = [("Stock on 1 March 2026", fmt(opening)),
                 ("Purchases of trading stock", fmt(purchases)),
                 ("Carriage on purchases", fmt(carriage)),
                 ("Goods returned to suppliers", fmt(returns)),
                 ("Stock on 28 February 2027 (physical count)", fmt(closing))]
        notes = ("Cost of sales under the periodic system is opening stock + net purchases "
                 "(including carriage, less returns) - closing stock. Average stock is half of "
                 "opening plus closing stock. Stock turnover = cost of sales / average stock; "
                 "stockholding period = average stock / cost of sales x 365 days. A higher "
                 "turnover, or a shorter holding period, means stock is selling faster.")
        return self.fields_question(
            seed, f"{rng.choice(BUSINESSES)} Hardware uses the periodic inventory system. Its "
            "year ended 28 February 2027.", facts, items, notes, rng)


SPECIFIC = register(SpecificIdentificationDrill())
INDICATORS = register(StockIndicatorsDrill())
place(SPECIFIC.id, CapsPlacement(
    12, 2, 2, "Inventory systems: specific identification",
    BASE_SOURCES + ("nsc-2024-mj-p2-mg",)))
place(INDICATORS.id, CapsPlacement(
    12, 2, 2, "Inventory: stock turnover rate and stockholding period",
    BASE_SOURCES + ("nsc-2021-nov-p2-mg",)))
