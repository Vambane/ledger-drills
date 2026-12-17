"""Grade 12 Paper 2: internal control, internal audit, ethics and problem solving."""
from __future__ import annotations

import random

from ..curriculum import CapsPlacement, place
from ..marking import FieldSpec
from ..money import fmt, money
from . import register
from ._g12p2_common import BASE_SOURCES, BUSINESSES, PEOPLE, D, P2Drill, Pick, pct, val

# (area, situation, best response, three weaker responses). Written for this app.
SCENARIOS = [
    ("Cash", "The same clerk receives cash from customers, writes the receipts and banks the "
     "money.", "Divide the duties so that no one person handles a cash transaction from start "
     "to end", ["Ask the clerk to work faster", "Bank the cash once a month",
                "Let customers write their own receipts"]),
    ("Cash", "Cash takings are kept in the office overnight and banked at the end of the week.",
     "Deposit takings daily and keep any cash on hand in a safe",
     ["Keep the cash in the clerk's desk drawer", "Pay suppliers from the takings first",
      "Only count the cash at the end of the month"]),
    ("Fixed assets", "Laptops issued to sales staff go missing and nobody knows who had them.",
     "Keep an asset register and have staff sign for each asset they receive",
     ["Buy cheaper laptops", "Stop depreciating the laptops",
      "Let staff take laptops home without recording it"]),
    ("Fixed assets", "The directors say the buildings are worth far more than their cost and "
     "want the Balance Sheet to show the higher value.",
     "Keep the buildings at cost, as GAAP's historical cost principle requires",
     ["Show the value the directors prefer", "Remove the buildings from the Balance Sheet",
      "Depreciate the land to match the market"]),
    ("Inventory", "A physical stock count shows far fewer units than the stock records.",
     "Investigate the shortfall, restrict access to the storeroom and do regular surprise "
     "counts", ["Change the records to match and do nothing else", "Stop counting stock",
                "Increase the selling price to cover the loss"]),
    ("Inventory", "Large amounts of slow-moving stock are piling up in the warehouse.",
     "Reduce re-orders of slow lines and use specials to sell the excess",
     ["Order more of the same lines for discounts", "Raise the price of the slow lines",
      "Ignore it because stock is an asset"]),
    ("Debtors", "Many customers are buying on credit far above their limits and paying late.",
     "Check credit limits before each sale, send statements and follow up overdue accounts",
     ["Allow unlimited credit to grow sales", "Write off all overdue accounts at once",
      "Stop sending statements to save postage"]),
    ("Creditors", "Supplier invoices are sometimes paid twice.",
     "Compare each invoice with the order and delivery note, and mark it as paid when paid",
     ["Pay suppliers only in cash", "Pay every invoice the day it arrives",
      "Let suppliers draw money by debit order whenever they want"]),
    ("Salaries", "The payroll lists two workers nobody in the factory has ever seen.",
     "Have someone independent check the payroll against staff records and clock cards",
     ["Pay all wages in cash to save bank charges", "Let the payroll clerk approve their own "
      "work", "Ignore it because the amounts are small"]),
    ("Ethics", "The purchasing manager buys from a supplier owned by a relative at prices above "
     "other suppliers'.", "Require the manager to declare the conflict of interest and use "
     "competitive quotes", ["Keep it quiet to protect the manager", "Pay the relative even more "
     "to secure supply", "Let the manager approve all future orders alone"]),
    ("Ethics", "A supplier offers the buyer an expensive holiday if the business signs a "
     "large order.", "Decline the gift and report it, because it is a bribe that affects "
     "judgement", ["Accept it if the order is signed anyway", "Share the holiday with the "
     "team", "Ask for cash instead"]),
    ("Internal audit", "The directors ask what the internal auditor should do.",
     "Test the internal controls regularly and report weaknesses to management",
     ["Prepare the annual tax return", "Sign the financial statements for the shareholders",
      "Decide the selling prices"]),
    ("Budgeting", "Actual advertising costs were far higher than budgeted for three months.",
     "Compare actual with budgeted figures each month and find out why the variance arose",
     ["Increase the budget to match whatever was spent", "Stop preparing budgets",
      "Cut salaries to make up the difference"]),
    ("Manufacturing", "Raw material wasted in the factory has doubled since last year.",
     "Train workers, supervise usage and record the material issued against output",
     ["Buy more raw material to be safe", "Treat the waste as a selling expense",
      "Ignore it because waste is normal"]),
]


class InternalControlDrill(P2Drill):
    id = "g12p2-internal-control"
    topic = "Internal control and ethics"
    title = "Internal control, internal audit and ethics"

    def build(self, seed):
        rng = random.Random(seed)
        chosen = rng.sample(SCENARIOS, 5)
        items = [Pick(f"s{n}", f"({n + 1}) {area}: {text} What should be done?", best,
                      [best] + wrong)
                 for n, (area, text, best, wrong) in enumerate(chosen)]
        notes = ("Good internal control divides duties, keeps records that can be checked, "
                 "limits access to assets and compares actual results with what was expected. "
                 "Ethical behaviour means acting openly and in the business's interest, declaring "
                 "conflicts and refusing gifts that buy favour. The internal auditor tests these "
                 "controls and reports to management.")
        return self.fields_question(
            seed, f"{rng.choice(BUSINESSES)} Group asked you to advise on the problems below. "
            "Choose the best response to each.", [], items, notes, rng)


class AgeAnalysisDrill(P2Drill):
    id = "g12p2-debtors-age-analysis"
    topic = "Internal control and ethics"
    title = "Debtors' age analysis and collection and payment periods"
    plain_keys = frozenset({"pct_current", "pct_60", "dcp", "cpp"})

    def build(self, seed):
        rng = random.Random(seed)
        names = rng.sample(PEOPLE, 5)
        rows, limits = [], []
        for i in range(5):
            row = [D(rng.randrange(2, 30) * 500), D(rng.randrange(0, 16) * 500),
                   D(rng.randrange(0, 10) * 500), D(rng.randrange(0, 6) * 500)]
            rows.append(row)
        old = rng.randrange(5)
        rows[old][3] = max(r[3] for r in rows) + D(rng.randrange(2, 8) * 500)
        over = rng.choice([i for i in range(5) if i != old])
        for i, row in enumerate(rows):
            total = sum(row, D(0))
            whole = (total // 1000) * 1000
            limits.append(whole - 500 if i == over else whole + rng.randrange(2, 10) * 1000)
        totals = [sum(r, D(0)) for r in rows]
        closing = sum(totals, D(0))
        current = sum((r[0] for r in rows), D(0))
        older = sum((r[2] + r[3] for r in rows), D(0))
        opening = (closing * D(rng.randrange(70, 131)) / 10000).quantize(D("1")) * 100
        credit_sales = D(rng.randrange(8, 30)) * closing
        cred_open, cred_close = D(rng.randrange(20, 120) * 1000), D(rng.randrange(20, 120) * 1000)
        credit_purch = D(rng.randrange(6, 20)) * (cred_open + cred_close) / 2
        pct_cur = pct(current / closing * 100)
        pct_60 = pct(older / closing * 100)
        dcp = pct((opening + closing) / 2 / credit_sales * 365, "1")
        cpp = pct((cred_open + cred_close) / 2 / credit_purch * 365, "1")
        if dcp == cpp:
            cred_close += 10000
            cpp = pct((cred_open + cred_close) / 2 / credit_purch * 365, "1")
        good = "Yes: debtors pay before creditors must be paid, which helps cash flow"
        bad = "No: creditors must be paid before debtors pay, which strains cash flow"

        def c_cur(v):
            return pct(current / val(v, "total", closing) * 100)

        def c_60(v):
            return pct(older / val(v, "total", closing) * 100)

        def c_dcp(v):
            return pct((opening + val(v, "total", closing)) / 2 / credit_sales * 365, "1")
        items = [
            FieldSpec("total", "Total of the age analysis", closing),
            FieldSpec("pct_current", "% of debts that are current (one decimal)", pct_cur,
                      marks=2, compute=c_cur, tolerance=D("0.1")),
            FieldSpec("pct_60", "% of debts 60 days and older (one decimal)", pct_60, marks=2,
                      compute=c_60, tolerance=D("0.1")),
            FieldSpec("dcp", "Average debtors' collection period (days)", dcp, marks=2,
                      compute=c_dcp, tolerance=D("1")),
            FieldSpec("cpp", "Average creditors' payment period (days)", cpp, marks=2,
                      tolerance=D("1")),
            Pick("over", "Which debtor has exceeded the credit limit?", names[over], names),
            Pick("old", "Which debtor's account should be handed over for collection first?",
                 names[old], names),
            Pick("cash", "Does the business collect from debtors faster than it pays creditors?",
                 good if dcp < cpp else bad, [good, bad]),
        ]
        facts = [(nm, f"current {fmt(r[0])}; 30 days {fmt(r[1])}; 60 days {fmt(r[2])}; "
                  f"90+ days {fmt(r[3])}; credit limit {fmt(lim)}")
                 for nm, r, lim in zip(names, rows, limits)]
        facts += [("Debtors' Control on 1 March 2026", fmt(opening)),
                  ("Credit sales for the year", fmt(credit_sales)),
                  ("Creditors' Control", f"{fmt(cred_open)} on 1 March 2026; {fmt(cred_close)} "
                   "on 28 February 2027"),
                  ("Credit purchases for the year", fmt(credit_purch)),
                  ("Credit terms", "30 days")]
        notes = ("The age analysis total is the closing debtors figure. Express the current "
                 "column, and the 60-day plus 90-day columns, as a % of that total. Collection "
                 "period = average debtors / credit sales x 365; payment period = average "
                 "creditors / credit purchases x 365. A debtor whose balance exceeds the limit "
                 "should get no more credit; the largest long-overdue amount needs action first. "
                 "Collecting faster than you pay keeps the bank balance healthy.")
        return self.fields_question(
            seed, f"{rng.choice(BUSINESSES)} Traders' debtors' age analysis on 28 February "
            "2027 is shown below.", facts, items, notes, rng)


IC = register(InternalControlDrill())
AGE = register(AgeAnalysisDrill())
place(IC.id, CapsPlacement(
    12, 2, 2, "Internal control and internal audit processes; ethical behaviour",
    BASE_SOURCES + ("nsc-2021-nov-p2-mg", "nsc-2024-mj-p2-mg")))
place(AGE.id, CapsPlacement(
    12, 2, 2, "Reconciliations and internal control: debtors' age analysis and financial "
    "indicators", BASE_SOURCES + ("nsc-2021-nov-p2-mg", "nsc-2024-nov-p2-mg")))
