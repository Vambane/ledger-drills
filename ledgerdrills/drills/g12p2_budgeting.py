"""Grade 12 Paper 2: budgeting (debtors' collection schedule, creditors' payment schedule,
Cash Budget, Projected Income Statement)."""
from __future__ import annotations

import random

from ..curriculum import CapsPlacement, place
from ..marking import FieldSpec
from ..money import fmt, money
from . import register
from ._g12p2_common import BASE_SOURCES, BUSINESSES, D, P2Drill, Pick, val

CAPS_TOPIC = ("Budgeting: Cash Budget and Projected Income Statement, including debtors' "
              "collection and creditors' payment schedules")
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]
_SRC = BASE_SOURCES + ("nsc-2021-nov-p2-mg", "nsc-2024-mj-p2-mg", "nsc-2024-nov-p2-mg")


def _months(rng, n=4):
    start = rng.randrange(0, 12 - n + 1)
    return MONTHS[start:start + n]


class DebtorsCollectionDrill(P2Drill):
    id = "g12p2-debtors-collection-schedule"
    topic = "Budgeting"
    title = "Debtors' collection schedule"

    def build(self, seed):
        rng = random.Random(seed)
        m = _months(rng)
        sales = [D(rng.randrange(500, 1250) * 400) for _ in m]
        p0, p1, bad = rng.choice([20, 25, 30]), rng.choice([40, 45, 50]), rng.choice([3, 4, 5])
        p2 = 100 - p0 - p1 - bad
        disc = 5

        def part(i, lag):
            share = {0: D(p0) * (100 - disc) / 100, 1: D(p1), 2: D(p2)}[lag]
            return money(sales[i] * share / 100)
        items = []
        totals = {}
        for j in (2, 3):
            keys = []
            for lag in (2, 1, 0):
                key = f"{m[j][:3].lower()}_from_{m[j - lag][:3].lower()}"
                keys.append((key, part(j - lag, lag)))
                items.append(FieldSpec(key, f"{m[j]}: collected from {m[j - lag]} credit sales",
                                       part(j - lag, lag), marks=2 if lag == 0 else 1))
            total = sum((x for _, x in keys), D(0))
            totals[m[j]] = total
            items.append(FieldSpec(f"{m[j][:3].lower()}_total", f"{m[j]}: total collections",
                                   total, compute=lambda v, ks=tuple(keys):
                                   sum((val(v, k, x) for k, x in ks), D(0))))
        items.append(Pick("bad", "Why do bad debts not appear in the Cash Budget?",
                          "No cash is received or paid when a debt is written off",
                          ["No cash is received or paid when a debt is written off",
                           "Bad debts are shown only in the Balance Sheet",
                           "Bad debts are included in the discount allowed",
                           "SARS does not allow bad debts"]))
        facts = [(f"Credit sales: {mo}", fmt(s)) for mo, s in zip(m, sales)]
        facts += [("Collection policy", f"{p0}% in the month of sale (these debtors receive "
                   f"{disc}% discount); {p1}% in the month after the sale; {p2}% in the second "
                   f"month after the sale; {bad}% is written off as bad debts")]
        notes = ("Work column by column: each budget month collects the second-month share of "
                 "sales two months back, the first-month share of last month's sales and the "
                 "month-of-sale share of this month's sales, less the discount on that last part "
                 f"only ({p0}% x {100 - disc}%). Bad debts are never collected, so they are left "
                 "out.")
        return self.fields_question(
            seed, f"{rng.choice(BUSINESSES)} Fashions is preparing its debtors' collection "
            f"schedule for {m[2]} and {m[3]}.", facts, items, notes, rng,
            check=dict(totals=totals))


class CreditorsPaymentDrill(P2Drill):
    id = "g12p2-creditors-payment-schedule"
    topic = "Budgeting"
    title = "Creditors' payment schedule"

    def build(self, seed):
        rng = random.Random(seed)
        m = _months(rng)
        markup = rng.choice([25, 50, 60, 75, 100])
        credit = rng.choice([60, 70, 80])
        q1, disc = rng.choice([60, 70, 80]), D("2.5")
        cost = [D(rng.randrange(150, 600) * 1000) for _ in m]
        purchases = [c * credit / 100 for c in cost]
        sales3 = cost[2] * (100 + markup) / 100

        def first(x):
            return money(x * q1 / 100 * (100 - disc) / 100)

        def second(x):
            return money(x * (100 - q1) / 100)
        m3_old, m3_new = second(purchases[0]), first(purchases[1])
        m4_old, m4_new = second(purchases[1]), first(purchases[2])
        t3, t4 = m3_old + m3_new, m4_old + m4_new
        a, b = m[2], m[3]
        items = [
            FieldSpec("cp3", f"Credit purchases for {a}", purchases[2], marks=3),
            FieldSpec("p3_old", f"{a}: paid for {m[0]} purchases", m3_old),
            FieldSpec("p3_new", f"{a}: paid for {m[1]} purchases", m3_new, marks=2),
            FieldSpec("p3_total", f"{a}: total paid to creditors", t3,
                      compute=lambda v: val(v, "p3_old", m3_old) + val(v, "p3_new", m3_new)),
            FieldSpec("p4_old", f"{b}: paid for {m[1]} purchases", m4_old),
            FieldSpec("p4_new", f"{b}: paid for {a} purchases", m4_new, marks=2,
                      compute=lambda v: first(val(v, "cp3", purchases[2]))),
            FieldSpec("p4_total", f"{b}: total paid to creditors", t4,
                      compute=lambda v: val(v, "p4_old", m4_old) + val(v, "p4_new", m4_new)),
            Pick("why", "Why does the business pay most creditors in the month after purchase?",
                 "To earn the discount for early payment",
                 ["To earn the discount for early payment",
                  "To avoid paying VAT",
                  "Because suppliers do not allow credit",
                  "To increase the stock turnover rate"]),
        ]
        facts = [(f"Credit purchases: {m[0]}", fmt(purchases[0])),
                 (f"Credit purchases: {m[1]}", fmt(purchases[1])),
                 (f"Total sales: {a}", fmt(sales3)),
                 ("Mark-up", f"{markup}% on cost; stock sold is replaced in the same month"),
                 ("Purchases on credit", f"{credit}% of purchases"),
                 ("Payment policy", f"{q1}% in the month after purchase, less 2,5% discount; "
                  "the rest in the second month after purchase")]
        notes = ("Purchases equal cost of sales, which is sales x 100 / (100 + mark-up); take "
                 f"the credit portion ({credit}%). Then each month pays {q1}% of last month's "
                 f"credit purchases less the discount, plus the remaining {100 - q1}% of the "
                 "purchases two months back.")
        return self.fields_question(
            seed, f"{rng.choice(BUSINESSES)} Wholesalers is preparing its creditors' payment "
            f"schedule for {a} and {b}.", facts, items, notes, rng)


class CashBudgetDrill(P2Drill):
    id = "g12p2-cash-budget"
    topic = "Budgeting"
    title = "Cash Budget for one month"

    def build(self, seed):
        rng = random.Random(seed)
        mo = rng.choice(MONTHS)
        opening = D(rng.randrange(5, 80) * 1000)
        cash_sales, collections = D(rng.randrange(80, 400) * 1000), D(rng.randrange(100, 500) * 1000)
        rent, rent_up = D(rng.randrange(60, 200) * 100), rng.choice([5, 6, 8, 10])
        creditors = D(rng.randrange(120, 600) * 1000)
        staff, salary, sal_up = rng.randrange(3, 9), D(rng.randrange(80, 260) * 100), rng.choice([5, 6, 7, 8])
        loan, rate = D(rng.randrange(10, 80) * 12000), rng.choice([9, 10, 11, 12])
        repay = D(rng.randrange(2, 12) * 1000)
        advert, ad_up = D(rng.randrange(20, 90) * 100), rng.choice([10, 15, 20])
        drawings = D(rng.randrange(5, 30) * 1000)
        depreciation, bad = D(rng.randrange(20, 90) * 100), D(rng.randrange(10, 60) * 100)

        rent_in = money(rent * (100 + rent_up) / 100)
        receipts = cash_sales + collections + rent_in
        salaries = money(staff * salary * (100 + sal_up) / 100)
        interest = money(loan * rate / 100 / 12)
        ad = money(advert * (100 + ad_up) / 100)
        payments = creditors + salaries + interest + repay + ad + drawings
        surplus = receipts - payments
        closing = opening + surplus

        def c_rec(v):
            return cash_sales + collections + val(v, "rent", rent_in)

        def c_pay(v):
            return (creditors + val(v, "salaries", salaries) + val(v, "interest", interest)
                    + repay + val(v, "advert", ad) + drawings)

        def c_surplus(v):
            return val(v, "receipts", receipts) - val(v, "payments", payments)

        def c_close(v):
            return opening + val(v, "surplus", surplus)
        items = [
            FieldSpec("rent", "Rent income", rent_in, marks=2),
            FieldSpec("receipts", "Total receipts", receipts, compute=c_rec),
            FieldSpec("salaries", "Salaries", salaries, marks=2),
            FieldSpec("interest", "Interest on loan", interest, marks=2),
            FieldSpec("advert", "Advertising", ad),
            FieldSpec("payments", "Total payments", payments, compute=c_pay),
            FieldSpec("surplus", "Surplus or deficit (deficit negative)", surplus,
                      compute=c_surplus),
            FieldSpec("closing", "Bank balance at the end of the month (overdraft negative)",
                      closing, compute=c_close),
            Pick("excluded", "Which item from the list is left out of the Cash Budget?",
                 "Depreciation", ["Depreciation", "Loan repayment", "Drawings",
                                  "Interest on loan"], marks=1),
            Pick("only_cb", "Which item appears in the Cash Budget but not in the Projected "
                 "Income Statement?", "Loan repayment",
                 ["Loan repayment", "Salaries", "Rent income", "Advertising"], marks=1),
        ]
        facts = [
            (f"Bank balance on 1 {mo} (favourable)", fmt(opening)),
            ("Cash sales", fmt(cash_sales)),
            ("Collections from debtors (from the collection schedule)", fmt(collections)),
            ("Rent income", f"{fmt(rent)} a month until now; increases by {rent_up}% from "
             f"1 {mo}"),
            ("Payments to creditors (from the payment schedule)", fmt(creditors)),
            ("Salaries", f"{staff} employees earn {fmt(salary)} a month each; increase of "
             f"{sal_up}% from 1 {mo}"),
            ("Loan", f"{fmt(loan)} at {rate}% p.a.; interest is paid monthly"),
            ("Loan repayment for the month", fmt(repay)),
            ("Advertising", f"{fmt(advert)} last month; increases by {ad_up}%"),
            ("Drawings by the owner", fmt(drawings)),
            ("Depreciation for the month", fmt(depreciation)),
            ("Bad debts written off", fmt(bad)),
        ]
        notes = ("A Cash Budget lists only money expected in and out. Apply each increase from "
                 "the month it starts; monthly interest is loan x rate / 12. Depreciation and bad "
                 "debts move no cash and are left out, while capital items such as loan "
                 "repayments and drawings are cash but not expenses, so they belong in the Cash "
                 "Budget and not in the Projected Income Statement. Receipts less payments is the "
                 "surplus or deficit, added to the opening bank balance.")
        return self.fields_question(
            seed, f"Prepare the totals of the Cash Budget of {rng.choice(BUSINESSES)} Traders "
            f"for {mo}.", facts, items, notes, rng, check=dict(closing=closing))


class ProjectedIncomeDrill(P2Drill):
    id = "g12p2-projected-income-statement"
    topic = "Budgeting"
    title = "Projected Income Statement for a quarter"

    def build(self, seed):
        rng = random.Random(seed)
        start = rng.randrange(0, 10)
        mths = MONTHS[start:start + 3]
        markup = rng.choice([25, 40, 50, 60, 75, 100])
        costs = [D(rng.randrange(100, 500) * 1000) for _ in mths]
        sales = [c * (100 + markup) / 100 for c in costs]
        credit_pct, bad_pct = rng.choice([40, 50, 60, 70]), rng.choice([2, 3, 4])
        rent, rent_up = D(rng.randrange(60, 200) * 100), rng.choice([5, 8, 10])
        fd, fd_rate = D(rng.randrange(5, 40) * 10000), rng.choice([6, 7, 8, 9])
        sal, sal_up = D(rng.randrange(40, 160) * 1000), rng.choice([5, 6, 8])
        dep_year = D(rng.randrange(20, 120) * 1200)
        other = D(rng.randrange(10, 60) * 1000)

        total_sales = sum(sales, D(0))
        cos = sum(costs, D(0))
        gp = total_sales - cos
        rent_in = money(rent + 2 * rent * (100 + rent_up) / 100)
        interest = money(fd * fd_rate / 100 * 3 / 12)
        salaries = money(2 * sal + sal * (100 + sal_up) / 100)
        dep = dep_year / 4
        bad = money(total_sales * credit_pct / 100 * bad_pct / 100)
        net = gp + rent_in + interest - salaries - dep - bad - other

        def c_net(v):
            return (val(v, "gp", gp) + val(v, "rent", rent_in) + val(v, "interest", interest)
                    - val(v, "salaries", salaries) - val(v, "dep", dep) - val(v, "bad", bad)
                    - other)
        items = [
            FieldSpec("sales", "Sales", total_sales),
            FieldSpec("cos", "Cost of sales", cos, marks=2,
                      compute=lambda v: money(val(v, "sales", total_sales) * 100
                                              / (100 + markup))),
            FieldSpec("gp", "Gross profit", gp,
                      compute=lambda v: val(v, "sales", total_sales) - val(v, "cos", cos)),
            FieldSpec("rent", "Rent income", rent_in, marks=2),
            FieldSpec("interest", "Interest on fixed deposit", interest, marks=2),
            FieldSpec("salaries", "Salaries", salaries, marks=2),
            FieldSpec("dep", "Depreciation", dep),
            FieldSpec("bad", "Bad debts", bad, marks=2,
                      compute=lambda v: money(val(v, "sales", total_sales) * credit_pct / 100
                                              * bad_pct / 100)),
            FieldSpec("net", "Net profit for the quarter", net, marks=2, compute=c_net),
            Pick("left_out", "Which item is left out of the Projected Income Statement?",
                 "Loan repayment", ["Loan repayment", "Depreciation", "Bad debts",
                                    "Interest on fixed deposit"], marks=1),
        ]
        facts = [(f"Projected sales: {mo}", fmt(s)) for mo, s in zip(mths, sales)]
        facts += [
            ("Mark-up", f"{markup}% on cost"),
            ("Credit sales", f"{credit_pct}% of sales; {bad_pct}% of credit sales are expected "
             "to become bad debts"),
            ("Rent income", f"{fmt(rent)} a month; increases by {rent_up}% from 1 {mths[1]}"),
            ("Fixed deposit", f"{fmt(fd)} at {fd_rate}% p.a.; interest is received monthly"),
            ("Salaries", f"{fmt(sal)} a month; increase of {sal_up}% from 1 {mths[2]}"),
            ("Depreciation for the year", fmt(dep_year)),
            ("Other operating expenses for the quarter", fmt(other)),
            ("Loan repayment each month", fmt(D(rng.randrange(2, 9) * 1000))),
        ]
        notes = ("Cost of sales is sales x 100 / (100 + mark-up). Income and expenses are "
                 "accrued for the whole quarter, so apply each increase only to the months it "
                 "covers. Depreciation is a quarter of the annual figure and bad debts are a "
                 "percentage of credit sales: both are expenses even though no cash moves. Loan "
                 "repayments are not expenses and stay out.")
        return self.fields_question(
            seed, f"Prepare the figures for the Projected Income Statement of "
            f"{rng.choice(BUSINESSES)} Distributors for the quarter {mths[0]} to {mths[2]}.",
            facts, items, notes, rng, check=dict(net=net))


DRILLS_HERE = [register(DebtorsCollectionDrill()), register(CreditorsPaymentDrill()),
               register(CashBudgetDrill()), register(ProjectedIncomeDrill())]
for _d in DRILLS_HERE:
    place(_d.id, CapsPlacement(12, 3, 2, CAPS_TOPIC, _SRC))
