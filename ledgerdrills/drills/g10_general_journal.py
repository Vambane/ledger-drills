"""Grade 10 General Journal drill: sole trader, four non-cash transactions."""
from __future__ import annotations

import random
from decimal import Decimal

from ..accounts import CHART
from ..engine import JournalEntry
from ..marking import MarkResult, mark_journal
from ..money import fmt
from . import register
from .base import Question

MONTHS = ["March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December", "January", "February"]

BUSINESSES = [
    ("Thandi Mokoena", "Mokoena Hardware", "Soweto"),
    ("Sipho Dlamini", "Dlamini Electrical Supplies", "Pietermaritzburg"),
    ("Lerato Molefe", "Molefe Stationers", "Polokwane"),
    ("Anele Jacobs", "Jacobs Outdoor Gear", "Mitchells Plain"),
    ("Kagiso Nkosi", "Nkosi Cellular", "Mahikeng"),
    ("Zanele Pillay", "Pillay Kitchenware", "Chatsworth"),
    ("Pieter van Wyk", "Van Wyk Farm Supplies", "Worcester"),
]
DEBTORS = ["N. Booysen", "T. Khumalo", "R. Naidoo", "M. Fortuin", "B. Sithole", "J. Botha"]
CREDITORS = ["Cape Wholesalers", "Mzansi Distributors", "Highveld Traders", "Karoo Suppliers"]
SCHOOLS = ["Langa High School", "Zwelihle Primary School", "Ikhwezi Secondary School",
           "Groenvlei Primary School"]

# (debit, credit, amount range in rands, step, text template)
POOL = [
    ("drawings", "trading_stock", (300, 3000), 10,
     "{owner} took trading stock for personal use, R{amt}."),
    ("bad_debts", "debtors_control", (400, 6000), 10,
     "The account of debtor {debtor} was written off as irrecoverable, R{amt}."),
    ("fixed_deposit", "interest_income", (800, 9000), 10,
     "Interest on the fixed deposit was capitalised, R{amt}."),
    ("equipment", "capital", (5000, 40000), 500,
     "{owner} contributed equipment to the business as an increase in capital, R{amt}."),
    ("depreciation", "acc_dep_equipment", (1000, 12000), 50,
     "Provide for depreciation on equipment for the month, R{amt}."),
    ("interest_expense", "creditors_control", (100, 1500), 5,
     "{creditor} charged interest on the overdue account, R{amt}."),
    ("donations", "trading_stock", (500, 5000), 50,
     "Trading stock was donated to {school}, R{amt}."),
    ("equipment", "vehicles", (2000, 20000), 50,
     "Correction of error: a computer bought for R{amt} was debited to Vehicles instead of "
     "Equipment."),
]


def _rands(n: int) -> str:
    return fmt(Decimal(n)).removeprefix("R").removesuffix(",00")


class GeneralJournalDrill:
    id = "g10-general-journal"
    grade = 10
    paper = 1
    topic = "General Journal"
    title = "General Journal: non-cash transactions"

    def build(self, seed: int) -> tuple[Question, list[JournalEntry]]:
        rng = random.Random(seed)
        owner, business, town = rng.choice(BUSINESSES)
        month = rng.choice(MONTHS)
        year = 2027 if month in ("January", "February") else 2026
        picks = sorted(rng.sample(range(len(POOL)), 4), key=lambda _: rng.random())
        days = sorted(rng.sample(range(1, 29), 4))
        texts, model = [], []
        for idx, day in zip(picks, days):
            debit, credit, (lo, hi), step, tpl = POOL[idx]
            amt = rng.randrange(lo, hi + 1, step)
            date = f"{day} {month} {year}"
            text = tpl.format(owner=owner, debtor=rng.choice(DEBTORS),
                              creditor=rng.choice(CREDITORS), school=rng.choice(SCHOOLS),
                              amt=_rands(amt))
            texts.append(f"{date}: {text}")
            model.append(JournalEntry(date, debit, credit, Decimal(amt), text))
        q = Question(
            drill_id=self.id, seed=seed, title=self.title, grade=self.grade,
            paper=self.paper, topic=self.topic,
            instructions=("Record the transactions in the General Journal of "
                          f"{business}. For each transaction choose the account debited, "
                          "the account credited and the amount. Narrations are not required."),
            facts=[("Business", f"{business}, {town}"), ("Owner", owner),
                   ("Month", f"{month} {year}")],
            form="journal", transactions=texts, accounts=list(CHART),
            model_answer=[(f"Transaction {i + 1}",
                           f"Dr {CHART[e.debit].name} / Cr {CHART[e.credit].name} {fmt(e.amount)}")
                          for i, e in enumerate(model)],
        )
        return q, model

    def generate(self, seed: int) -> Question:
        return self.build(seed)[0]

    def model(self, seed: int) -> list[JournalEntry]:
        return self.build(seed)[1]

    def mark(self, question: Question, form: dict[str, str]) -> MarkResult:
        model = self.model(question.seed)
        rows = [{"debit": form.get(f"debit_{i}", ""), "credit": form.get(f"credit_{i}", ""),
                 "amount": form.get(f"amount_{i}", "")} for i in range(len(model))]
        return mark_journal(model, rows)


DRILL = register(GeneralJournalDrill())
