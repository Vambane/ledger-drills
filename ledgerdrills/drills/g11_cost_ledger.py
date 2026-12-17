"""Grade 11 cost accounting: ledger entries of a manufacturing business, recorded in the
General Journal (cost accounts transferred to work-in-progress and finished goods)."""
from __future__ import annotations

from decimal import Decimal

from ..accounts import Account, Kind, add_accounts
from ..engine import JournalEntry
from . import register
from ._g11 import SURNAMES, JournalDrill, g11_place, rands

add_accounts(
    Account("g11_raw_materials", "Raw materials stock", Kind.ASSET),
    Account("g11_work_in_progress", "Work-in-progress stock", Kind.ASSET),
    Account("g11_finished_goods", "Finished goods stock", Kind.ASSET),
    Account("g11_direct_materials", "Direct materials cost", Kind.EXPENSE),
    Account("g11_direct_labour", "Direct labour cost", Kind.EXPENSE),
    Account("g11_factory_overheads", "Factory overhead cost", Kind.EXPENSE),
    Account("g11_rent_expense", "Rent expense", Kind.EXPENSE),
)
OFFERED = ["bank", "g11_raw_materials", "g11_work_in_progress", "g11_finished_goods",
           "g11_direct_materials", "g11_direct_labour", "g11_factory_overheads",
           "g11_rent_expense", "cost_of_sales", "salaries", "trading_stock"]
DATE = "28 Feb 2027"


class CostLedgerDrill(JournalDrill):
    id = "g11-cost-ledger"
    topic = "Cost accounting"
    title = "Cost accounting: manufacturing ledger entries"

    def entries(self, rng):
        business = f"{rng.choice(SURNAMES)} Furniture Makers"
        rm0, rm1 = rng.randrange(20_000, 80_001, 10), rng.randrange(15_000, 70_001, 10)
        rm_buy = rng.randrange(300_000, 900_001, 10)
        wages = rng.randrange(150_000, 500_001, 100)
        uif = wages // 100
        rent = rng.randrange(8, 25) * 12_000
        share = rng.choice([(3, 4), (2, 3), (4, 5)])
        other_foh = rng.randrange(60_000, 240_001, 10)
        wip0, wip1 = rng.randrange(10_000, 60_001, 10), rng.randrange(10_000, 60_001, 10)
        fg0, fg1 = rng.randrange(30_000, 120_001, 10), rng.randrange(30_000, 120_001, 10)

        issued = rm0 + rm_buy - rm1
        labour = wages + uif
        factory_rent = rent * share[0] // share[1]
        foh = other_foh + factory_rent
        completed = wip0 + issued + labour + foh - wip1
        sold = fg0 + completed - fg1
        e = JournalEntry
        model = [
            e(DATE, "g11_direct_materials", "g11_raw_materials", Decimal(issued),
              "Raw materials issued to the factory for the year (calculate)."),
            e(DATE, "g11_direct_labour", "bank", Decimal(labour),
              f"Paid production workers' wages of {rands(wages)} plus the employer's UIF "
              f"contribution of 1% by EFT."),
            e(DATE, "g11_factory_overheads", "g11_rent_expense", Decimal(factory_rent),
              f"Transfer the factory's share ({share[0]}/{share[1]}) of the year's rent of "
              f"{rands(rent)}."),
            e(DATE, "g11_work_in_progress", "g11_direct_materials", Decimal(issued),
              "Close off direct materials cost."),
            e(DATE, "g11_work_in_progress", "g11_direct_labour", Decimal(labour),
              "Close off direct labour cost."),
            e(DATE, "g11_work_in_progress", "g11_factory_overheads", Decimal(foh),
              "Close off factory overhead cost (including the rent above)."),
            e(DATE, "g11_finished_goods", "g11_work_in_progress", Decimal(completed),
              "Cost of production of goods completed (calculate)."),
            e(DATE, "cost_of_sales", "g11_finished_goods", Decimal(sold),
              "Cost of the finished goods sold (calculate)."),
        ]
        facts = [
            ("Raw materials stock", f"1 March 2026 {rands(rm0)}; 28 February 2027 {rands(rm1)}"),
            ("Raw materials purchased", rands(rm_buy)),
            ("Factory overhead cost before the rent", rands(other_foh)),
            ("Work-in-progress stock", f"1 March 2026 {rands(wip0)}; 28 February 2027 "
                                       f"{rands(wip1)}"),
            ("Finished goods stock", f"1 March 2026 {rands(fg0)}; 28 February 2027 {rands(fg1)}"),
        ]
        notes = (f"Raw materials issued = opening + purchases - closing = {rands(issued)}. Direct "
                 f"labour includes the employer's contribution: {rands(labour)}. The factory's "
                 f"rent ({rands(factory_rent)}) is a factory overhead; overheads total "
                 f"{rands(foh)}. The three cost accounts are closed off to Work-in-progress. "
                 f"Completed production = opening WIP + all production costs - closing WIP = "
                 f"{rands(completed)}, which moves to Finished goods. Cost of sales = opening "
                 f"finished goods + completed - closing finished goods = {rands(sold)}.")
        instructions = (f"Record the year-end entries of {business} in the General Journal. "
                        "Choose the account debited, the account credited and the amount.")
        return model, instructions, facts, notes, OFFERED


DRILL = register(CostLedgerDrill())
g11_place(DRILL.id, 3, "Cost accounting: ledger accounts of a manufacturing business")
