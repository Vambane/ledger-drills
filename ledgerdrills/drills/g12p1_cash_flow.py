"""Grade 12 Paper 1: Cash Flow Statement of a company and its notes."""
from __future__ import annotations

from decimal import Decimal

from ..marking import FieldSpec
from . import register
from ._g12p1 import COMPANIES, YEARS, Built, FieldsDrill, placement, r, rng_for, val


def _th(rng, lo, hi, step=5):
    return Decimal(rng.randrange(lo, hi + 1, step) * 1000)


class CashFlowDrill(FieldsDrill):
    id = "g12p1-cash-flow"
    topic = "Companies: Cash Flow Statement"
    title = "Cash Flow Statement and notes"

    def build(self, seed: int) -> Built:
        rng = rng_for(seed)
        company = rng.choice(COMPANIES)
        year_end, prev_end = rng.choice(YEARS)
        npbt = _th(rng, 800, 5000, 10)
        dep = _th(rng, 100, 900)
        int_exp = _th(rng, 30, 400)
        inv0, inv1 = _th(rng, 500, 3000), _th(rng, 500, 3000)
        rec0, rec1 = _th(rng, 300, 2000), _th(rng, 300, 2000)
        pay0, pay1 = _th(rng, 300, 2000), _th(rng, 300, 2000)
        opbwc = npbt + dep + int_exp
        d_inv, d_rec, d_pay = inv0 - inv1, rec0 - rec1, pay1 - pay0
        cgo = opbwc + d_inv + d_rec + d_pay
        if cgo <= 0:  # keep operations cash-positive, as in exam questions
            inv1, d_inv = inv0, Decimal(0)
            cgo = opbwc + d_rec + d_pay
            if cgo <= 0:
                rec1, d_rec = rec0, Decimal(0)
                cgo = opbwc + d_pay
        tax = (npbt * Decimal("0.27") // 100) * 100
        sars0, sars1 = _th(rng, 10, 150, 1), _th(rng, 10, 150, 1)
        tax_paid = -(sars0 + tax - sars1)
        sfd0 = _th(rng, 100, 800)
        interim, final = _th(rng, 100, 800), _th(rng, 100, 900)
        div_paid = -(sfd0 + interim)
        net_op = cgo - int_exp + tax_paid + div_paid
        cv0 = _th(rng, 4000, 15000, 10)
        bought = _th(rng, 200, 2500, 10)
        disposal = _th(rng, 20, 300)
        cv1 = cv0 + bought - dep - disposal
        fd0 = _th(rng, 100, 900, 50)
        fd1 = fd0 + Decimal(rng.randrange(-4, 7) * 50000)
        if fd1 < 0:
            fd1 = Decimal(0)
        d_fd = -(fd1 - fd0)
        net_inv = -bought + disposal + d_fd
        issued = _th(rng, 300, 3000, 50) if rng.random() < 0.7 else Decimal(0)
        buyback = -_th(rng, 50, 600, 10) if rng.random() < 0.6 else Decimal(0)
        loan0 = _th(rng, 500, 4000, 50)
        loan1 = loan0 + Decimal(rng.randrange(-20, 11) * 50000)
        if loan1 < 0:
            loan1 = Decimal(0)
        d_loan = loan1 - loan0
        net_fin = issued + buyback + d_loan
        net_change = net_op + net_inv + net_fin
        cash0 = _th(rng, -300, 900, 5)
        cash1 = cash0 + net_change

        def s(*pairs):
            return lambda v: sum(val(v, k, m) for k, m in pairs)

        specs = [
            FieldSpec("opbwc", "Note: operating profit before changes in working capital", opbwc,
                      marks=2),
            FieldSpec("d_inv", "Note: (increase)/decrease in inventories", d_inv),
            FieldSpec("d_rec", "Note: (increase)/decrease in trade and other receivables", d_rec),
            FieldSpec("d_pay", "Note: increase/(decrease) in trade and other payables", d_pay),
            FieldSpec("cgo", "Cash generated from operations", cgo,
                      compute=s(("opbwc", opbwc), ("d_inv", d_inv), ("d_rec", d_rec),
                                ("d_pay", d_pay))),
            FieldSpec("int_paid", "Interest paid", -int_exp),
            FieldSpec("tax_paid", "Income tax paid", tax_paid, marks=2),
            FieldSpec("div_paid", "Dividends paid", div_paid, marks=2),
            FieldSpec("net_op", "Net cash from operating activities", net_op,
                      compute=s(("cgo", cgo), ("int_paid", -int_exp), ("tax_paid", tax_paid),
                                ("div_paid", div_paid))),
            FieldSpec("fa_bought", "Fixed assets purchased", -bought, marks=2),
            FieldSpec("fa_sold", "Proceeds from sale of fixed assets", disposal),
            FieldSpec("d_fd", "Change in investments (fixed deposit)", d_fd),
            FieldSpec("net_inv", "Net cash from investing activities", net_inv,
                      compute=s(("fa_bought", -bought), ("fa_sold", disposal), ("d_fd", d_fd))),
            FieldSpec("shares_issued", "Proceeds from shares issued", issued),
            FieldSpec("shares_bought", "Shares repurchased", buyback),
            FieldSpec("d_loan", "Change in loans", d_loan),
            FieldSpec("net_fin", "Net cash from financing activities", net_fin,
                      compute=s(("shares_issued", issued), ("shares_bought", buyback),
                                ("d_loan", d_loan))),
            FieldSpec("net_change", "Net change in cash and cash equivalents", net_change,
                      compute=s(("net_op", net_op), ("net_inv", net_inv), ("net_fin", net_fin))),
            FieldSpec("cash0", "Cash and cash equivalents at beginning", cash0),
            FieldSpec("cash1", "Cash and cash equivalents at end", cash1,
                      compute=s(("cash0", cash0), ("net_change", net_change))),
        ]
        both = lambda a, b: f"{r(a)} ({prev_end}: {r(b)})"  # noqa: E731
        facts = [
            ("Net profit before tax", r(npbt)), ("Depreciation", r(dep)),
            ("Interest expense (none owed at either year end)", r(int_exp)),
            ("Income tax for the year", r(tax)),
            ("Inventories", both(inv1, inv0)),
            ("Trade and other receivables (SARS excluded)", both(rec1, rec0)),
            ("Trade and other payables (SARS and dividends excluded)", both(pay1, pay0)),
            ("SARS: Income tax owed to SARS", both(sars1, sars0)),
            ("Interim dividends paid", r(interim)),
            ("Shareholders for dividends (final dividend declared)", both(final, sfd0)),
            ("Fixed assets at carrying value", both(cv1, cv0)),
            ("Fixed assets sold at carrying value, for cash", r(disposal)),
            ("Fixed deposit", both(fd1, fd0)),
            ("New shares issued for cash", r(issued)),
            ("Cash paid for shares bought back", r(-buyback)),
            ("Loan", both(loan1, loan0)),
            ("Cash and cash equivalents (negative = overdraft)", both(cash1, cash0)),
        ]
        notes = ("Add back depreciation and interest expense to profit before tax. An increase in "
                 "stock or debtors uses cash; an increase in creditors saves cash. Tax paid = "
                 f"opening SARS balance + tax for the year - closing balance = {r(-tax_paid)}. "
                 f"Dividends paid = last year's final dividend + this year's interim = {r(-div_paid)}. "
                 f"Fixed assets bought = closing + depreciation + disposals - opening = {r(bought)}. "
                 "Outflows are shown in brackets (enter them as negative amounts). The net change "
                 "must reconcile the opening and closing cash balances.")
        q = self.question(
            seed,
            instructions=(f"Prepare the Cash Flow Statement of {company} for the year ended "
                          f"{year_end}, with the cash generated from operations note. Enter "
                          "outflows and decreases as negative amounts."),
            facts=facts, specs=specs, notes=notes)
        return Built(q, specs, {}, dict(cash0=cash0, cash1=cash1))


DRILL = register(CashFlowDrill())
placement(DRILL.id, 1, "Financial statements and notes: Cash Flow Statement")
