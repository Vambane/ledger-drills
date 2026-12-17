"""Grade 11 partnerships: Balance Sheet totals and notes figures."""
from __future__ import annotations

from decimal import Decimal

from ..marking import FieldSpec
from . import register
from ._g11 import FIRST_NAMES, SRC_MTG, FieldsDrill, g11_place, rands, val


class PartnershipBalanceSheetDrill(FieldsDrill):
    id = "g11-partnership-balance-sheet"
    topic = "Partnerships"
    title = "Partnership: Balance Sheet"
    source = SRC_MTG

    def parts(self, rng):
        a, b = rng.sample(FIRST_NAMES, 2)
        land = rng.randrange(600_000, 1_500_001, 10_000)
        equip = rng.randrange(150_000, 400_001, 1_000)
        acc = rng.randrange(30_000, equip // 2, 10)
        fd = rng.randrange(50_000, 200_001, 5_000)
        stock, stores = rng.randrange(60_000, 220_001, 10), rng.randrange(800, 4_001, 10)
        debtors = rng.randrange(40_000, 150_001, 10)
        pbd = debtors * rng.choice([3, 4, 5]) // 100
        prepaid, accrued_inc = rng.randrange(1_000, 9_001, 10), rng.randrange(500, 4_001, 10)
        bank, petty = rng.randrange(5_000, 80_001, 10), rng.choice([500, 1_000, 1_500, 2_000])
        loan = rng.randrange(200_000, 600_001, 1_000)
        loan_now = rng.randrange(20_000, 80_001, 1_000)
        creditors = rng.randrange(30_000, 140_001, 10)
        accrued_exp, in_advance = rng.randrange(1_000, 12_001, 10), rng.randrange(1_000, 9_001, 10)
        cur_a = rng.randrange(-15_000, 60_001, 10) or 500
        cur_b = rng.randrange(-15_000, 60_001, 10) or 500

        tangible = land + equip - acc
        nca = tangible + fd
        inv = stock + stores
        rec = debtors - pbd + prepaid + accrued_inc
        cash = bank + petty
        ca = inv + rec + cash
        ta = nca + ca
        loan = min(loan, ta * 35 // 100 // 1_000 * 1_000)
        loan_now = min(loan_now, loan // 4 // 1_000 * 1_000)
        ncl = loan - loan_now
        pay = creditors + accrued_exp + in_advance
        cl = pay + loan_now
        equity = ta - ncl - cl
        cap_a = (equity * rng.choice([40, 45, 50, 55]) // 100) // 1_000 * 1_000
        cap_b = equity - cap_a - cur_a - cur_b

        def c_nca(v):
            return val(v, "tangible", tangible) + fd

        def c_ca(v):
            return val(v, "inv", inv) + val(v, "rec", rec) + val(v, "cash", cash)

        def c_ta(v):
            return val(v, "nca", nca) + val(v, "ca", ca)

        def c_cl(v):
            return val(v, "pay", pay) + val(v, "loan_now", loan_now)

        def c_tel(v):
            return val(v, "equity", equity) + val(v, "ncl", ncl) + val(v, "cl", cl)

        parts = [
            FieldSpec("tangible", "Fixed/tangible assets", Decimal(tangible)),
            FieldSpec("nca", "Total non-current assets", Decimal(nca), compute=c_nca),
            FieldSpec("inv", "Inventories", Decimal(inv)),
            FieldSpec("rec", "Trade and other receivables", Decimal(rec), marks=2),
            FieldSpec("cash", "Cash and cash equivalents", Decimal(cash)),
            FieldSpec("ca", "Total current assets", Decimal(ca), compute=c_ca),
            FieldSpec("ta", "Total assets", Decimal(ta), compute=c_ta),
            FieldSpec("equity", "Partners' equity", Decimal(equity), marks=2),
            FieldSpec("ncl", "Non-current liabilities (loan)", Decimal(ncl)),
            FieldSpec("pay", "Trade and other payables", Decimal(pay), marks=2),
            FieldSpec("loan_now", "Current portion of loan", Decimal(loan_now)),
            FieldSpec("cl", "Total current liabilities", Decimal(cl), compute=c_cl),
            FieldSpec("tel", "Total equity and liabilities", Decimal(ta), compute=c_tel),
        ]

        def cur(x):
            return f"{rands(abs(x))} {'credit' if x >= 0 else 'debit'}"

        facts = [
            ("Land and buildings", rands(land)),
            ("Equipment / Accumulated depreciation", f"{rands(equip)} / {rands(acc)}"),
            ("Fixed deposit (matures in 2030)", rands(fd)),
            ("Trading stock / Consumable stores on hand", f"{rands(stock)} / {rands(stores)}"),
            ("Debtors control / Provision for bad debts", f"{rands(debtors)} / {rands(pbd)}"),
            ("Expenses prepaid / Income receivable", f"{rands(prepaid)} / {rands(accrued_inc)}"),
            ("Bank (favourable) / Petty cash", f"{rands(bank)} / {rands(petty)}"),
            ("Loan from bank", f"{rands(loan)}; {rands(loan_now)} will be repaid in the next "
                               "12 months"),
            ("Creditors control", rands(creditors)),
            ("Accrued expenses / Income received in advance",
             f"{rands(accrued_exp)} / {rands(in_advance)}"),
            ("Capital", f"{a}: {rands(cap_a)}; {b}: {rands(cap_b)}"),
            ("Current accounts", f"{a}: {cur(cur_a)}; {b}: {cur(cur_b)}"),
        ]
        notes = (f"Carrying value of fixed assets {rands(land)} + {rands(equip)} - {rands(acc)} = "
                 f"{rands(tangible)}; the fixed deposit is a financial (non-current) asset. "
                 f"Receivables: debtors less provision plus prepaid expenses and income "
                 f"receivable = {rands(rec)}. Payables: creditors plus accrued expenses plus "
                 f"income received in advance = {rands(pay)}. The part of the loan due within 12 "
                 f"months is a current liability. Equity is both capital accounts plus both "
                 f"current accounts (a debit current balance is subtracted) = {rands(equity)}, "
                 f"and the Balance Sheet balances at {rands(ta)}.")
        instructions = (f"Use the post-adjustment balances of {a} & {b} on 28 February 2027 to "
                        "calculate the Balance Sheet figures below.")
        return parts, instructions, facts, notes


DRILL = register(PartnershipBalanceSheetDrill())
g11_place(DRILL.id, 1, "Financial accounting of partnerships: Balance Sheet and notes",
          mtg=True)
