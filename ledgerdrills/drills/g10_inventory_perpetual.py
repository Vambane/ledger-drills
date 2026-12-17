"""Grade 10 Inventory: the perpetual inventory system (cost of sales, stock balance, deficit)."""
from __future__ import annotations

import random
from decimal import Decimal

from ..curriculum import CapsPlacement, place
from ..engine import JournalEntry, Ledger
from ..money import money
from . import register
from ._g10 import BUSINESSES, CAPS_SRC, SOURCE_CAPS, FieldsDrill, Num, Pick, rands, val


class InventoryPerpetualDrill(FieldsDrill):
    id = "g10-inventory-perpetual"
    topic = "Inventory"
    title = "Inventory: perpetual system"

    def build(self, seed: int):
        rng = random.Random(seed)
        owner, business, town = rng.choice(BUSINESSES)
        r = lambda lo, hi, step: Decimal(rng.randrange(lo, hi, step))  # noqa: E731
        markup = rng.choice([25, 40, 50, 60, 75, 100])
        opening, purchases = r(30000, 90000, 100), r(40000, 150000, 100)
        carriage, returns = r(500, 4000, 10), r(500, 5000, 10)
        cost_sold = r(40000, 120000, 100)
        sales = money(cost_sold * (100 + markup) / 100)
        drawings, short = r(200, 2500, 10), r(100, 3000, 10)
        ledger = Ledger().post_all([
            JournalEntry("1 March 2026", "trading_stock", "capital", opening),
            JournalEntry("", "trading_stock", "creditors_control", purchases),
            JournalEntry("", "trading_stock", "bank", carriage),
            JournalEntry("", "creditors_control", "trading_stock", returns),
            JournalEntry("", "cost_of_sales", "trading_stock", cost_sold),
            JournalEntry("", "drawings", "trading_stock", drawings)])
        balance = ledger.balance("trading_stock")
        count = balance - short
        items = [
            Pick("when", "Under the perpetual system, cost of sales is recorded",
                 ("With every sale", "Only at the year-end stock count"), "With every sale"),
            Pick("carriage", "Carriage on purchases is debited to",
                 ("Trading stock", "Cost of sales", "Bank"), "Trading stock"),
            Num("cos", "Cost of sales for the year", cost_sold, marks=2),
            Num("balance", "Trading stock balance per ledger at year end", balance, marks=3,
                compute=lambda v: opening + purchases + carriage - returns
                - val(v, "cos", cost_sold) - drawings),
            Num("deficit", "Trading stock deficit", short, marks=2,
                compute=lambda v: val(v, "balance", balance) - count),
        ]
        facts = [("Business", f"{business}, {town}"), ("Mark-up on cost", f"{markup}%"),
                 ("Trading stock (1 March 2026)", rands(opening)),
                 ("Trading stock bought on credit", rands(purchases)),
                 ("Carriage on purchases paid", rands(carriage)),
                 ("Trading stock returned to suppliers", rands(returns)),
                 ("Sales (all at the normal mark-up)", rands(sales)),
                 (f"Trading stock taken by {owner}", f"{rands(drawings)} at cost"),
                 ("Physical stock count (28 February 2027)", rands(count))]
        notes = (f"Cost of sales = sales x 100/{100 + markup} = {rands(cost_sold)}. Trading stock "
                 "rises with purchases and carriage on purchases, and falls with returns to "
                 "suppliers, cost of sales and stock taken by the owner. The deficit is the "
                 "ledger balance less the physical count.")
        q = self.question(seed, f"{business} uses the perpetual inventory system. Answer the "
                          "questions for the year ended 28 February 2027.", facts, items, notes,
                          SOURCE_CAPS)
        return q, items


DRILL = register(InventoryPerpetualDrill())
place(DRILL.id, CapsPlacement(10, 1, 1, "Inventory: perpetual inventory system, concepts and "
                              "entries in the books", CAPS_SRC))
