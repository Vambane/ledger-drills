"""Grade 11 budgeting: debtors' collection, creditors' payments and the cash budget of a
sole trader for two months."""
from __future__ import annotations

from decimal import Decimal

from ..marking import FieldSpec
from . import register
from ._g11 import FIRST_NAMES, SURNAMES, FieldsDrill, g11_place, rands, val

PERIODS = [("July", "August", "September", "October"),
           ("September", "October", "November", "December"),
           ("November", "December", "January", "February")]


class CashBudgetDrill(FieldsDrill):
    id = "g11-cash-budget"
    topic = "Budgeting"
    title = "Cash budget: two months"

    def parts(self, rng):
        owner = f"{rng.choice(FIRST_NAMES)} {rng.choice(SURNAMES)}"
        m0, m1, m2, m3 = rng.choice(PERIODS)
        p_now, p_next, p_later = rng.choice([(30, 60, 8), (40, 50, 7), (20, 70, 6), (50, 40, 8)])
        credit = [rng.randrange(80, 300) * 1_000 for _ in range(4)]      # m0..m3
        cash_sales = [rng.randrange(30, 150) * 1_000 for _ in range(2)]  # m2, m3
        purchases = [rng.randrange(60, 220) * 1_000 for _ in range(2)]   # m1, m2 (paid a month later)
        disc = rng.choice([0, 5])
        salaries = rng.randrange(40, 120) * 1_000
        increase = rng.choice([5, 6, 8, 10])
        rent = rng.randrange(8, 30) * 1_000
        other = [rng.randrange(5_000, 40_001, 100) for _ in range(2)]
        equipment = rng.randrange(20, 90) * 1_000
        opening = rng.randrange(-60_000, 80_001, 100)

        def collect(i):   # collections in budget month i (credit index 2 or 3)
            return (credit[i] * p_now + credit[i - 1] * p_next + credit[i - 2] * p_later) // 100

        col = [collect(2), collect(3)]
        cred = [p * (100 - disc) // 100 for p in purchases]
        sal = [salaries, salaries * (100 + increase) // 100]
        pay = [cred[0] + sal[0] + rent + other[0] + equipment, cred[1] + sal[1] + rent + other[1]]
        rec = [cash_sales[j] + col[j] for j in range(2)]
        sur = [rec[j] - pay[j] for j in range(2)]
        close0 = opening + sur[0]
        close1 = close0 + sur[1]

        def c_rec(j):
            return lambda v: cash_sales[j] + val(v, f"col{j}", col[j])

        def c_pay0(v):
            return val(v, "cred0", cred[0]) + sal[0] + rent + other[0] + equipment

        def c_pay1(v):
            return val(v, "cred1", cred[1]) + val(v, "sal1", sal[1]) + rent + other[1]

        def c_sur(j):
            return lambda v: val(v, f"rec{j}", rec[j]) - val(v, f"pay{j}", pay[j])

        def c_close0(v):
            return opening + val(v, "sur0", sur[0])

        def c_close1(v):
            return val(v, "close0", close0) + val(v, "sur1", sur[1])

        D = Decimal
        parts = [
            FieldSpec("col0", f"{m2}: collections from debtors", D(col[0]), 2),
            FieldSpec("rec0", f"{m2}: total receipts", D(rec[0]), compute=c_rec(0)),
            FieldSpec("cred0", f"{m2}: payments to creditors", D(cred[0])),
            FieldSpec("pay0", f"{m2}: total payments", D(pay[0]), compute=c_pay0),
            FieldSpec("sur0", f"{m2}: cash surplus (deficit)", D(sur[0]), compute=c_sur(0)),
            FieldSpec("close0", f"{m2}: bank balance at the end of the month", D(close0),
                      compute=c_close0),
            FieldSpec("col1", f"{m3}: collections from debtors", D(col[1]), 2),
            FieldSpec("rec1", f"{m3}: total receipts", D(rec[1]), compute=c_rec(1)),
            FieldSpec("cred1", f"{m3}: payments to creditors", D(cred[1])),
            FieldSpec("sal1", f"{m3}: salaries", D(sal[1])),
            FieldSpec("pay1", f"{m3}: total payments", D(pay[1]), compute=c_pay1),
            FieldSpec("sur1", f"{m3}: cash surplus (deficit)", D(sur[1]), compute=c_sur(1)),
            FieldSpec("close1", f"{m3}: bank balance at the end of the month", D(close1),
                      compute=c_close1),
        ]
        bank_txt = f"{rands(abs(opening))} {'favourable' if opening >= 0 else 'overdrawn'}"
        facts = [
            ("Credit sales", "; ".join(f"{m}: {rands(c)}" for m, c in zip((m0, m1, m2, m3), credit))),
            ("Debtors pay", f"{p_now}% in the month of sale, {p_next}% the next month, "
                            f"{p_later}% the month after; the rest is written off"),
            ("Cash sales", f"{m2}: {rands(cash_sales[0])}; {m3}: {rands(cash_sales[1])}"),
            ("Credit purchases", f"{m1}: {rands(purchases[0])}; {m2}: {rands(purchases[1])}"),
            ("Creditors", "paid in full the month after purchase"
             + (f", less {disc}% discount" if disc else "")),
            ("Salaries", f"{rands(salaries)} a month; {increase}% increase from {m3}"),
            ("Rent paid", f"{rands(rent)} a month"),
            ("Other payments", f"{m2}: {rands(other[0])}; {m3}: {rands(other[1])}"),
            ("Equipment bought for cash", f"{m2}: {rands(equipment)}"),
            (f"Bank balance at the start of {m2}", bank_txt),
        ]
        notes = (f"{m2} collections: {p_now}% of {m2} credit sales + {p_next}% of {m1} + "
                 f"{p_later}% of {m0} = {rands(col[0])}; written-off debts never enter a cash "
                 f"budget. Creditors are paid a month later"
                 + (f", net of the {disc}% discount" if disc else "")
                 + f". Surplus = receipts - payments; each month's closing balance is the next "
                 f"month's opening balance: {rands(close0)}, then {rands(close1)}. Enter a "
                 f"deficit or an overdraft as a negative amount.")
        instructions = (f"{owner} is a sole trader. Prepare the figures of the cash budget for "
                        f"{m2} and {m3}. Enter a deficit or an overdraft as a negative amount.")
        return parts, instructions, facts, notes


DRILL = register(CashBudgetDrill())
g11_place(DRILL.id, 3, "Budgeting: cash budget of a sole trader (debtors' collection, "
          "creditors' payments)")
