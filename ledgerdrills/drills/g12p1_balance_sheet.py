"""Grade 12 Paper 1: Balance Sheet (Statement of Financial Position) of a company."""
from __future__ import annotations

from decimal import Decimal

from ..marking import FieldSpec
from . import register
from ._g12p1 import COMPANIES, YEARS, Built, FieldsDrill, placement, r, rng_for, val


def _th(rng, lo, hi, step=5):
    return Decimal(rng.randrange(lo, hi + 1, step) * 1000)


class BalanceSheetDrill(FieldsDrill):
    id = "g12p1-balance-sheet"
    topic = "Companies: Balance Sheet"
    title = "Balance Sheet of a company"

    def build(self, seed: int) -> Built:
        rng = rng_for(seed)
        company = rng.choice(COMPANIES)
        year_end, _ = rng.choice(YEARS)
        for _ in range(100):
            fixed = _th(rng, 3000, 15000, 10)
            fd = _th(rng, 200, 1500, 50)
            fd_current = _th(rng, 50, int(fd // 2000), 25) if fd >= 200000 else Decimal(0)
            stock = _th(rng, 400, 3000)
            stores = _th(rng, 5, 40, 1)
            debtors = _th(rng, 300, 2000)
            provision = (debtors * Decimal(rng.choice([3, 4, 5])) / 100 // 100) * 100
            prepaid = _th(rng, 5, 60, 1)
            accrued_income = _th(rng, 3, 40, 1)
            bank = _th(rng, 50, 900)
            petty = Decimal(rng.randrange(2, 11) * 500)
            loan = _th(rng, 800, 4000, 50)
            loan_current = _th(rng, 100, int(loan // 4000), 20)
            creditors = _th(rng, 300, 1800)
            accrued_exp = _th(rng, 10, 90, 1)
            income_advance = _th(rng, 5, 50, 1)
            sfd = _th(rng, 100, 900)
            sars = _th(rng, 10, 150, 1)
            osc = _th(rng, 2000, 9000, 50)
            fin = fd - fd_current
            inventories = stock + stores
            receivables = debtors - provision + prepaid + accrued_income
            cash = bank + petty + fd_current
            ca = inventories + receivables + cash
            ta = fixed + fin + ca
            ncl = loan - loan_current
            payables = creditors + accrued_exp + income_advance
            cl = payables + sfd + loan_current + sars
            ri = ta - osc - ncl - cl
            if ri > 200000:
                break
        else:  # pragma: no cover - the loop always finds figures in practice
            raise RuntimeError("could not build a balance sheet")
        equity = osc + ri
        tel = equity + ncl + cl
        assert tel == ta

        def g(k, m):
            return lambda v: val(v, k, m)

        specs = [
            FieldSpec("fixed", "Fixed assets (carrying value)", fixed),
            FieldSpec("fin", "Financial assets: fixed deposit", fin),
            FieldSpec("inventories", "Inventories", inventories, marks=2),
            FieldSpec("receivables", "Trade and other receivables", receivables, marks=3),
            FieldSpec("cash", "Cash and cash equivalents", cash, marks=2),
            FieldSpec("ca", "Total current assets", ca,
                      compute=lambda v: g("inventories", inventories)(v)
                      + g("receivables", receivables)(v) + g("cash", cash)(v)),
            FieldSpec("ta", "Total assets", ta,
                      compute=lambda v: g("fixed", fixed)(v) + g("fin", fin)(v) + g("ca", ca)(v)),
            FieldSpec("equity", "Shareholders' equity", equity, marks=2),
            FieldSpec("ncl", "Non-current liabilities: loan", ncl, marks=2),
            FieldSpec("payables", "Trade and other payables", payables, marks=3),
            FieldSpec("cl", "Total current liabilities", cl,
                      compute=lambda v: g("payables", payables)(v) + sfd + loan_current + sars),
            FieldSpec("tel", "Total equity and liabilities", tel,
                      compute=lambda v: g("equity", equity)(v) + g("ncl", ncl)(v) + g("cl", cl)(v)),
        ]
        facts = [
            ("Fixed assets at carrying value", r(fixed)),
            ("Fixed deposit", f"{r(fd)}, of which {r(fd_current)} matures within 12 months"),
            ("Trading stock", r(stock)), ("Consumable stores on hand", r(stores)),
            ("Debtors control", r(debtors)), ("Provision for bad debts", r(provision)),
            ("Prepaid expenses", r(prepaid)), ("Accrued income (income receivable)", r(accrued_income)),
            ("Bank (favourable)", r(bank)), ("Petty cash", r(petty)),
            ("Ordinary share capital", r(osc)), ("Retained income", r(ri)),
            ("Loan from bank", f"{r(loan)}, of which {r(loan_current)} is payable in the next year"),
            ("Creditors control", r(creditors)), ("Accrued expenses (expenses payable)", r(accrued_exp)),
            ("Income received in advance", r(income_advance)),
            ("Shareholders for dividends", r(sfd)), ("SARS: Income tax (owed to SARS)", r(sars)),
        ]
        notes = ("The part of the fixed deposit maturing within 12 months is a cash equivalent; "
                 "the rest is a financial asset. Inventories = trading stock + consumables. "
                 "Receivables = debtors less provision + prepaid expenses + accrued income. The "
                 "current portion of the loan moves to current liabilities. Payables = creditors + "
                 "accrued expenses + income received in advance; shareholders for dividends, the "
                 "current portion of the loan and SARS are shown on their own lines. "
                 f"Both totals are {r(ta)}.")
        q = self.question(
            seed,
            instructions=(f"Use the post-adjustment balances of {company} on {year_end} to "
                          "complete the Balance Sheet totals and the lines asked for."),
            facts=facts, specs=specs, notes=notes)
        return Built(q, specs, {}, dict(ta=ta, tel=tel))


DRILL = register(BalanceSheetDrill())
placement(DRILL.id, 1, "Financial statements and notes: Balance Sheet")
