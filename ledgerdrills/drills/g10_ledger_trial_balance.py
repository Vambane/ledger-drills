"""Grade 10 General Ledger and Trial Balance: post month-end journal totals and balance accounts.

The ledger engine posts the opening balances and the journal totals and gives every balance.
"""
from __future__ import annotations

import random
from decimal import Decimal

from ..curriculum import CapsPlacement, place
from ..engine import JournalEntry, Ledger
from ..money import money
from . import register
from ._g10 import BUSINESSES, CAPS_SRC, MONTHS, SOURCE_CAPS, FieldsDrill, Num, month_year, rands, val


class LedgerTrialBalanceDrill(FieldsDrill):
    id = "g10-ledger-trial-balance"
    topic = "General Ledger and Trial Balance"
    title = "General Ledger and Trial Balance"

    def build(self, seed: int):
        rng = random.Random(seed)
        _, business, town = rng.choice(BUSINESSES)
        month = rng.choice(MONTHS[1:])
        markup = rng.choice([25, 50, 60, 75, 100])
        r = lambda lo, hi, step: Decimal(rng.randrange(lo, hi, step))  # noqa: E731
        up = lambda c: money(c * (100 + markup) / 100)  # noqa: E731
        opening = {"bank": r(40000, 90000, 100), "debtors_control": r(15000, 40000, 10),
                   "trading_stock": r(60000, 150000, 100), "equipment": r(30000, 120000, 500),
                   "creditors_control": r(12000, 30000, 10)}
        cs_c, ds_c, da_c = r(20000, 60000, 100), r(15000, 50000, 100), r(500, 3000, 20)
        journals = [  # (journal, text, debit, credit, amount)
            ("CRJ", "Cash sales: selling price", "bank", "sales", up(cs_c)),
            ("CRJ", "Cash sales: cost of sales", "cost_of_sales", "trading_stock", cs_c),
            ("CRJ", "Received from debtors", "bank", "debtors_control", r(8000, 20000, 10)),
            ("CPJ", "Paid creditors", "creditors_control", "bank", r(6000, 15000, 10)),
            ("CPJ", "Trading stock bought", "trading_stock", "bank", r(5000, 20000, 100)),
            ("CPJ", "Salaries and wages", "salaries", "bank", r(8000, 25000, 100)),
            ("DJ", "Credit sales: selling price", "debtors_control", "sales", up(ds_c)),
            ("DJ", "Credit sales: cost of sales", "cost_of_sales", "trading_stock", ds_c),
            ("DAJ", "Returns by debtors: selling price", "debtors_allowances", "debtors_control",
             up(da_c)),
            ("DAJ", "Returns by debtors: cost of sales", "trading_stock", "cost_of_sales", da_c),
            ("CJ", "Trading stock bought on credit", "trading_stock", "creditors_control",
             r(10000, 40000, 50)),
            ("CAJ", "Trading stock returned to creditors", "creditors_control", "trading_stock",
             r(300, 3000, 10)),
        ]
        ledger = Ledger()
        start = f"1 {month_year(month)}"
        for acc, amt in opening.items():
            ledger.post(JournalEntry(start, "capital", acc, amt) if acc == "creditors_control"
                        else JournalEntry(start, acc, "capital", amt))
        for _, text, dr, cr, amt in journals:
            ledger.post(JournalEntry(f"end of {month}", dr, cr, amt, text))
        assert ledger.is_balanced()
        tb = ledger.trial_balance()
        bal = {k: abs(v) for k, v in tb.items()}
        tb_total = sum(v for v in tb.values() if v > 0)
        own = ("bank", "debtors_control", "trading_stock", "cost_of_sales")

        def c_total(v):
            return tb_total + sum(val(v, k, bal[k]) - bal[k] for k in own)

        items = [Num("bank", "Bank: balance at month end", bal["bank"], marks=2),
                 Num("debtors_control", "Debtors control: balance", bal["debtors_control"], marks=2),
                 Num("creditors_control", "Creditors control: balance",
                     bal["creditors_control"], marks=2),
                 Num("trading_stock", "Trading stock: balance", bal["trading_stock"], marks=2),
                 Num("sales", "Sales: balance", bal["sales"]),
                 Num("cost_of_sales", "Cost of sales: balance", bal["cost_of_sales"]),
                 Num("tb_total", "Trial Balance: total of the debit column", tb_total, marks=2,
                     compute=c_total)]
        facts = [("Business", f"{business}, {town}")] + [
            (f"Balance on {start}: {name}", rands(opening[k])) for k, name in
            (("bank", "Bank (favourable)"), ("debtors_control", "Debtors control"),
             ("trading_stock", "Trading stock"), ("equipment", "Equipment"),
             ("creditors_control", "Creditors control"))] + [
            ("Capital", "the balancing figure")] + [
            (f"{j} total: {text}", rands(amt)) for j, text, _, _, amt in journals]
        notes = ("Post each journal total to both accounts named by the entry, then balance each "
                 "account: debits less credits for assets and expenses, credits less debits for "
                 "liabilities, equity and income. Debtors allowances reduce Debtors control; "
                 "returns to creditors reduce both Creditors control and Trading stock. The Trial "
                 "Balance lists every balance; its two columns must be equal.")
        q = self.question(seed, f"Post the {month_year(month)} journal totals of {business} to "
                          "the General Ledger and answer the questions (all balances as positive "
                          "amounts).", facts, items, notes, SOURCE_CAPS)
        return q, items


DRILL = register(LedgerTrialBalanceDrill())
place(DRILL.id, CapsPlacement(10, 1, 1, "Financial accounting of a sole trader: General Ledger "
                              "and Trial Balance", CAPS_SRC))
