"""Grade 12 Paper 1: General Journal entries unique to companies.

Shares issued, a share buy-back (split between share capital and retained income),
provisional tax, income tax for the year and dividends.
"""
from __future__ import annotations

from decimal import Decimal

from ..engine import JournalEntry
from ..marking import MarkResult, mark_journal
from ..money import fmt, money
from . import register
from ._g12p1 import COMPANIES, SOURCE, YEARS, n, placement, rng_for
from .base import Question

ACCOUNTS = ["bank", "ordinary_share_capital", "retained_income", "appropriation",
            "income_tax", "sars_income_tax", "dividends_on_os", "shareholders_for_dividends",
            "directors_fees", "creditors_control"]


class CompanyTransactionsDrill:
    id = "g12p1-company-transactions"
    grade = 12
    paper = 1
    topic = "Companies: unique transactions"
    title = "Company transactions: shares, buy-backs, income tax and dividends"

    def build(self, seed: int) -> tuple[Question, list[JournalEntry], dict]:
        rng = rng_for(seed)
        company = rng.choice(COMPANIES)
        year_end, _ = rng.choice(YEARS)
        shares0 = rng.randrange(400, 1201, 50) * 1000
        asp = Decimal(rng.randrange(300, 1501, 10)) / 100          # average price, whole cents
        osc0 = money(shares0 * asp)
        bought = rng.randrange(10, 61, 5) * 1000
        buy_price = asp + Decimal(rng.randrange(50, 401, 10)) / 100
        osc_part = money(bought * asp)
        excess = money(bought * (buy_price - asp))
        issued = rng.randrange(50, 301, 25) * 1000
        issue_price = buy_price + Decimal(rng.randrange(0, 301, 10)) / 100
        issue_amount = money(issued * issue_price)
        shares_after = shares0 - bought + issued
        interim_c = rng.randrange(20, 91, 5)
        interim = money(shares_after * interim_c / Decimal(100))
        prov2 = Decimal(rng.randrange(150, 900, 5) * 1000)
        tax = money(prov2 * 2 + rng.randrange(-80, 121, 5) * 1000)
        final_c = interim_c + rng.randrange(0, 41, 5)
        final = money(shares_after * final_c / Decimal(100))
        fees = Decimal(rng.randrange(40, 151, 5) * 1000)

        model = [
            JournalEntry("1", "ordinary_share_capital", "bank", osc_part, "buy-back: share capital part"),
            JournalEntry("2", "retained_income", "bank", excess, "buy-back: amount above average price"),
            JournalEntry("3", "bank", "ordinary_share_capital", issue_amount, "new shares issued"),
            JournalEntry("4", "dividends_on_os", "bank", interim, "interim dividends paid"),
            JournalEntry("5", "sars_income_tax", "bank", prov2, "second provisional tax payment"),
            JournalEntry("6", "directors_fees", "bank", fees, "directors' fees paid"),
            JournalEntry("7", "income_tax", "sars_income_tax", tax, "income tax for the year"),
            JournalEntry("8", "dividends_on_os", "shareholders_for_dividends", final,
                         "final dividends declared"),
        ]
        texts = [
            f"Bought back {n(bought)} shares from a retiring director at {fmt(buy_price)} each "
            "(record only the part charged against ordinary share capital).",
            "Same buy-back: record the part of the payment above the average share price.",
            f"Issued {n(issued)} new ordinary shares at {fmt(issue_price)} each; cash received.",
            f"Paid an interim dividend of {interim_c} cents per share on all shares in issue "
            f"({n(shares_after)} shares).",
            f"Paid the second provisional tax payment of {fmt(prov2)} to SARS.",
            f"Paid directors' fees of {fmt(fees)}.",
            f"Income tax for the year is assessed at {fmt(tax)}.",
            f"Declared a final dividend of {final_c} cents per share on {n(shares_after)} shares.",
        ]
        q = Question(
            drill_id=self.id, seed=seed, title=self.title, grade=self.grade, paper=self.paper,
            topic=self.topic,
            instructions=(f"Record these transactions of {company} for the financial year ended "
                          f"{year_end} in the General Journal. Use one row per entry."),
            facts=[("Ordinary share capital at beginning", f"{n(shares0)} shares, {fmt(osc0)}"),
                   ("Average share price", fmt(asp))],
            form="journal", transactions=texts, accounts=list(ACCOUNTS),
            model_answer=[(f"Row {i + 1}", f"Dr {e.debit} / Cr {e.credit} {fmt(e.amount)}")
                          for i, e in enumerate(model)],
            notes=(f"Buy-back: only the average price ({fmt(asp)} x {n(bought)} = {fmt(osc_part)}) "
                   "comes off share capital; the rest of the payment "
                   f"({fmt(excess)}) is charged to retained income. Provisional tax payments go "
                   "to SARS: Income tax; the year's tax is then debited to Income tax and credited "
                   "to SARS. A declared but unpaid dividend is owed to Shareholders for dividends."
                   ),
            source=SOURCE)
        return q, model, dict(osc0=osc0, shares0=shares0)

    def generate(self, seed: int) -> Question:
        return self.build(seed)[0]

    def model(self, seed: int) -> list[JournalEntry]:
        return self.build(seed)[1]

    def model_form(self, seed: int) -> dict[str, str]:
        form = {}
        for i, e in enumerate(self.model(seed)):
            form.update({f"debit_{i}": e.debit, f"credit_{i}": e.credit, f"amount_{i}": str(e.amount)})
        return form

    def mark(self, question: Question, form: dict[str, str]) -> MarkResult:
        model = self.model(question.seed)
        rows = [{"debit": form.get(f"debit_{i}", ""), "credit": form.get(f"credit_{i}", ""),
                 "amount": form.get(f"amount_{i}", "")} for i in range(len(model))]
        return mark_journal(model, rows)


DRILL = register(CompanyTransactionsDrill())
placement(DRILL.id, 1, "Bookkeeping of companies: issue of shares, buy-back of shares, "
          "income tax and dividends")
