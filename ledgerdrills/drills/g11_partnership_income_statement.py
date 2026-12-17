"""Grade 11 partnerships: year-end adjustments and the Income Statement."""
from __future__ import annotations

from decimal import Decimal

from ..marking import FieldSpec
from ..money import money
from . import register
from ._g11 import FIRST_NAMES, SRC_MTG, FieldsDrill, g11_place, rands, val


class PartnershipIncomeStatementDrill(FieldsDrill):
    id = "g11-partnership-income-statement"
    topic = "Partnerships"
    title = "Partnership: year-end adjustments and Income Statement"
    source = SRC_MTG

    def parts(self, rng):
        a, b = rng.sample(FIRST_NAMES, 2)
        sales = rng.randrange(1_200_000, 3_000_001, 1_000)
        markup = rng.choice([40, 50, 60, 75])
        cos = sales * 100 // (100 + markup)
        gp = sales - cos
        rent_m = rng.randrange(4_000, 12_001, 100)
        rent_tb = rent_m * 13
        fd = rng.randrange(60_000, 240_001, 12_000)
        fd_rate = rng.choice([6, 8, 9, 10])
        int_inc = money(Decimal(fd) * fd_rate / 100)
        int_tb = money(int_inc * 10 / 12)
        premium = rng.randrange(12_000, 36_001, 1_200)
        ins_tb = premium + rng.randrange(6_000, 20_001, 100)
        prepaid = premium * 9 // 12                   # premium paid 1 Dec 2026 for 12 months
        sal_tb = rng.randrange(250_000, 600_001, 500)
        accrued = rng.randrange(6_000, 15_001, 100)
        cons_tb = rng.randrange(6_000, 18_001, 10)
        on_hand = rng.randrange(800, 3_001, 10)
        bd_tb = rng.randrange(2_000, 9_001, 10)
        more_bd = rng.randrange(400, 2_501, 10)
        debtors = rng.randrange(60_000, 180_001, 10)
        pbd_rate = rng.choice([3, 4, 5])
        pbd_new = money(Decimal(debtors - more_bd) * pbd_rate / 100)
        pbd_old = money(pbd_new * Decimal(rng.choice(["0.6", "0.7", "0.8"])))
        equip = rng.randrange(150_000, 400_001, 1_000)
        acc_dep = rng.randrange(40_000, equip // 2, 100)
        dep_rate = rng.choice([15, 20, 25])
        dep = money(Decimal(equip - acc_dep) * dep_rate / 100)
        deficit = rng.randrange(1_000, 6_001, 10)
        sundry = rng.randrange(60_000, 200_001, 10)
        loan_int = rng.randrange(8_000, 30_001, 10)

        rent = rent_tb - rent_m
        ins = ins_tb - prepaid
        sal = sal_tb + accrued
        cons = cons_tb - on_hand
        bd = bd_tb + more_bd
        pbd_adj = pbd_new - pbd_old
        opex = ins + sal + cons + bd + pbd_adj + dep + deficit + sundry
        op = gp + rent - opex
        net = op + int_inc - loan_int
        exp_keys = [("insurance", ins), ("salaries", sal), ("consumables", cons),
                    ("bad_debts", bd), ("pbd_adj", pbd_adj), ("depreciation", dep),
                    ("deficit", deficit)]

        def c_opex(v):
            return sum(val(v, k, m) for k, m in exp_keys) + sundry

        def c_op(v):
            return val(v, "gp", gp) + val(v, "rent", rent) - val(v, "opex", opex)

        def c_net(v):
            return val(v, "op", op) + val(v, "interest", int_inc) - loan_int

        parts = [
            FieldSpec("gp", "Gross profit", Decimal(gp)),
            FieldSpec("rent", "Rent income", Decimal(rent), marks=2),
            FieldSpec("interest", "Interest income", int_inc, marks=2),
            FieldSpec("insurance", "Insurance", Decimal(ins), marks=2),
            FieldSpec("salaries", "Salaries and wages", Decimal(sal)),
            FieldSpec("consumables", "Consumable stores used", Decimal(cons)),
            FieldSpec("bad_debts", "Bad debts", Decimal(bd)),
            FieldSpec("pbd_adj", "Provision for bad debts adjustment (increase)", pbd_adj, marks=2),
            FieldSpec("depreciation", "Depreciation on equipment", dep, marks=2),
            FieldSpec("deficit", "Trading stock deficit", Decimal(deficit)),
            FieldSpec("opex", "Total operating expenses", opex, marks=2, compute=c_opex),
            FieldSpec("op", "Operating profit", op, marks=2, compute=c_op),
            FieldSpec("net", "Net profit for the year", net, marks=2, compute=c_net),
        ]
        stock_ledger = rng.randrange(80_000, 250_001, 10)
        facts = [
            ("Sales / Cost of sales", f"{rands(sales)} / {rands(cos)}"),
            ("Rent income (trial balance)", f"{rands(rent_tb)}; the rent is {rands(rent_m)} a "
                                            "month and March 2027 was received in advance"),
            ("Fixed deposit", f"{rands(fd)} at {fd_rate}% p.a.; the trial balance shows "
                              f"{rands(int_tb)} interest (two months still to be received)"),
            ("Insurance (trial balance)", f"{rands(ins_tb)}, including an annual premium of "
                                          f"{rands(premium)} paid on 1 December 2026"),
            ("Salaries and wages (trial balance)", f"{rands(sal_tb)}; February wages of "
                                                   f"{rands(accrued)} not yet paid"),
            ("Consumable stores (trial balance)", f"{rands(cons_tb)}; on hand {rands(on_hand)}"),
            ("Bad debts (trial balance)", f"{rands(bd_tb)}; write off a further "
                                          f"{rands(more_bd)}"),
            ("Debtors control / Provision for bad debts", f"{rands(debtors)} / {rands(pbd_old)}; "
                                                         f"provision must be {pbd_rate}% of debtors"),
            ("Equipment / Accumulated depreciation", f"{rands(equip)} / {rands(acc_dep)}; "
                                                     f"{dep_rate}% p.a. on the diminishing balance"),
            ("Trading stock", f"ledger {rands(stock_ledger)}; physical count "
                              f"{rands(stock_ledger - deficit)}"),
            ("Other operating expenses (after adjustments)", rands(sundry)),
            ("Interest on loan", rands(loan_int)),
        ]
        notes = (f"Gross profit {rands(sales)} - {rands(cos)} = {rands(gp)}. Remove next year's "
                 f"rent ({rands(rent_tb)} - {rands(rent_m)}) and add accrued interest (a full year "
                 f"is {rands(int_inc)}). Insurance: 9 of the 12 months paid belong to next year, so "
                 f"subtract {rands(prepaid)}. Add the unpaid wages, subtract stores on hand, add the "
                 f"extra bad debt. New provision {pbd_rate}% x ({rands(debtors)} - {rands(more_bd)}) "
                 f"= {rands(pbd_new)}, an increase of {rands(pbd_adj)}. Depreciation "
                 f"{dep_rate}% x {rands(equip - acc_dep)} = {rands(dep)}. Operating profit "
                 f"{rands(op)}; add interest income, subtract interest on loan: net profit "
                 f"{rands(net)}. Partners' salaries are not expenses: they go to the "
                 f"Appropriation account.")
        instructions = (f"{a} & {b} is a partnership with a year end of 28 February 2027. Use the "
                        "pre-adjustment balances and the adjustments to calculate the Income "
                        "Statement figures below. Round to the nearest cent.")
        return parts, instructions, facts, notes


DRILL = register(PartnershipIncomeStatementDrill())
g11_place(DRILL.id, 1, "Financial accounting of partnerships: year-end adjustments and "
          "Income Statement", mtg=True)
