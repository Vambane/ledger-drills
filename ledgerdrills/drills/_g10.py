"""Shared helpers for the Grade 10 drills.

The leading underscore keeps this module out of drill auto-discovery; each g10_*.py
module imports what it needs from here. Nothing here is copied from DBE documents:
scenarios, names and notes are written fresh, and every answer is computed in code.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Callable

from ..accounts import CHART, Account, Kind, add_accounts
from ..engine import JournalEntry
from ..marking import FieldSpec, MarkResult, mark_choices, mark_fields, mark_journal
from ..money import fmt, money, parse_money
from .base import Question

# Every Grade 10 drill is placed against CAPS and the DBE 2023/24 Grade 10 Annual Teaching Plan
# (kept for 2026 by DBE Circular S19 of 2025).
CAPS_SRC = ("caps-accounting-fet", "atp-accounting-gr10-2023")
MTG_SRC = CAPS_SRC + ("mtg-accounting-gr12",)
SOURCE_CAPS = ("Method follows the DBE CAPS Accounting curriculum (FET Phase, Grade 10) and the "
               "DBE Grade 10 Annual Teaching Plan.")
SOURCE_MTG = (SOURCE_CAPS + " Formats and terms informed by Mind the Gap Grade 12 Accounting "
              "(DBE, CC BY-NC-SA).")

# Accounts the Grade 10 drills use beyond the base chart (CAPS names).
add_accounts(
    Account("petty_cash", "Petty cash", Kind.ASSET),
    Account("consumable_stores_on_hand", "Consumable stores on hand", Kind.ASSET),
    Account("accrued_income", "Accrued income (income receivable)", Kind.ASSET),
    Account("expenses_prepaid", "Expenses prepaid", Kind.ASSET),
    Account("acc_dep_vehicles", "Accumulated depreciation on vehicles", Kind.ASSET),
    Account("accrued_expenses", "Accrued expenses (expenses payable)", Kind.LIABILITY),
    Account("income_received_in_advance", "Income received in advance", Kind.LIABILITY),
    Account("trading_account", "Trading account", Kind.EQUITY),
    Account("profit_and_loss", "Profit and loss", Kind.EQUITY),
    Account("debtors_allowances", "Debtors allowances", Kind.INCOME, debit_normal=True),
    Account("commission_income", "Commission income", Kind.INCOME),
    Account("trading_stock_deficit", "Trading stock deficit", Kind.EXPENSE),
    Account("stationery", "Stationery", Kind.EXPENSE),
    Account("insurance", "Insurance", Kind.EXPENSE),
    Account("telephone", "Telephone", Kind.EXPENSE),
    Account("water_and_electricity", "Water and electricity", Kind.EXPENSE),
    Account("advertising", "Advertising", Kind.EXPENSE),
    Account("bank_charges", "Bank charges", Kind.EXPENSE),
    Account("rent_expense", "Rent expense", Kind.EXPENSE),
)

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
    ("Nomsa Khoza", "Khoza Beauty Supplies", "Mthatha"),
    ("Farouk Adams", "Adams Auto Spares", "Athlone"),
]
DEBTORS = ["N. Booysen", "T. Khumalo", "R. Naidoo", "M. Fortuin", "B. Sithole", "J. Botha"]
CREDITORS = ["Cape Wholesalers", "Mzansi Distributors", "Highveld Traders", "Karoo Suppliers"]


def rands(n) -> str:
    """'R12 500' for whole rands, 'R12 500,50' otherwise."""
    return fmt(money(n)).removesuffix(",00")


def month_year(month: str) -> str:
    return f"{month} {2027 if month in ('January', 'February') else 2026}"


def pct(part: Decimal, whole: Decimal, places: str = "0.1") -> Decimal:
    return (Decimal(part) * 100 / Decimal(whole)).quantize(Decimal(places))


def ratio(a: Decimal, b: Decimal, places: str = "0.1") -> Decimal:
    return (Decimal(a) / Decimal(b)).quantize(Decimal(places))


def val(v: dict, key: str, model: Decimal) -> Decimal:
    """Learner's earlier figure, or the model figure when it is missing."""
    x = v.get(key)
    return model if x is None else x


@dataclass(frozen=True)
class Num:
    """An amount the learner types. kind: money, pct (per cent), ratio (x : 1) or count."""
    key: str
    label: str
    model: Decimal
    marks: int = 1
    compute: Callable[[dict], Decimal] | None = None
    tol: Decimal = Decimal("0.00")
    kind: str = "money"

    def spec(self) -> FieldSpec:
        return FieldSpec(self.key, self.label, money(self.model), self.marks, self.compute, self.tol)


@dataclass(frozen=True)
class Pick:
    """A drop-down answer."""
    key: str
    label: str
    options: tuple[str, ...]
    correct: str
    marks: int = 1


def show(kind: str, value: Decimal | None) -> str:
    if value is None:
        return ""
    if kind == "money":
        return fmt(value)
    text = f"{money(value):.2f}".rstrip("0").rstrip(".").replace(".", ",")
    return {"pct": f"{text}%", "ratio": f"{text} : 1"}.get(kind, text)


def _clean(raw, kind: str) -> str:
    text = str(raw or "").strip()
    if kind == "pct":
        text = text.replace("%", "")
    elif kind == "ratio" and ":" in text:
        text = text.split(":")[0]
    if kind in ("pct", "ratio"):   # no thousands here, so a comma is a decimal comma: 1,8
        text = text.replace(",", ".")
    return text


class FieldsDrill:
    """A drill answered in named boxes (amounts and drop-downs). Subclasses define build()."""
    grade = 10
    paper = 1

    def build(self, seed: int) -> tuple[Question, list]:
        raise NotImplementedError

    def generate(self, seed: int) -> Question:
        return self.build(seed)[0]

    def items(self, seed: int) -> list:
        return self.build(seed)[1]

    def model_form(self, seed: int) -> dict[str, str]:
        return {i.key: i.correct if isinstance(i, Pick) else str(money(i.model))
                for i in self.items(seed)}

    def question(self, seed, instructions, facts, items, notes, source) -> Question:
        return Question(
            drill_id=self.id, seed=seed, title=self.title, grade=self.grade, paper=self.paper,
            topic=self.topic, instructions=instructions, facts=facts, form="fields",
            fields=[(i.key, i.label) for i in items],
            choices={i.key: list(i.options) for i in items if isinstance(i, Pick)},
            model_answer=[(i.label, i.correct if isinstance(i, Pick) else show(i.kind, i.model))
                          for i in items],
            notes=notes, source=source)

    def mark(self, question: Question, form: dict[str, str]) -> MarkResult:
        form = form or {}
        items = self.items(question.seed)
        nums = [i for i in items if isinstance(i, Num)]
        picks = {i.key: (i.label, i.correct, i.marks) for i in items if isinstance(i, Pick)}
        results = {}
        if nums:
            answers = {n.key: _clean(form.get(n.key), n.kind) for n in nums}
            for r in mark_fields([n.spec() for n in nums], answers).items:
                results[r.key] = r
            for n in nums:
                if n.kind != "money":
                    r = results[n.key]
                    r.expected = show(n.kind, n.model)
                    parsed = parse_money(answers[n.key])
                    r.given = show(n.kind, parsed) if parsed is not None else answers[n.key]
        if picks:
            results.update({r.key: r for r in mark_choices(picks, form).items})
        return MarkResult([results[i.key] for i in items])


class JournalDrill:
    """A drill answered as one debit/credit/amount row per transaction line."""
    grade = 10
    paper = 1

    def build(self, seed: int) -> tuple[Question, list[JournalEntry]]:
        raise NotImplementedError

    def generate(self, seed: int) -> Question:
        return self.build(seed)[0]

    def model(self, seed: int) -> list[JournalEntry]:
        return self.build(seed)[1]

    def model_form(self, seed: int) -> dict[str, str]:
        form = {}
        for i, e in enumerate(self.model(seed)):
            form.update({f"debit_{i}": e.debit, f"credit_{i}": e.credit,
                         f"amount_{i}": str(money(e.amount))})
        return form

    def question(self, seed, instructions, facts, texts, model, distractors, notes, source):
        offered = {a for e in model for a in (e.debit, e.credit)} | set(distractors)
        return Question(
            drill_id=self.id, seed=seed, title=self.title, grade=self.grade, paper=self.paper,
            topic=self.topic, instructions=instructions, facts=facts, form="journal",
            transactions=texts, accounts=sorted(offered, key=lambda a: CHART[a].name),
            model_answer=[(f"Line {i + 1}", f"Dr {CHART[e.debit].name} / "
                           f"Cr {CHART[e.credit].name} {fmt(e.amount)}")
                          for i, e in enumerate(model)],
            notes=notes, source=source)

    def mark(self, question: Question, form: dict[str, str]) -> MarkResult:
        form = form or {}
        model = self.model(question.seed)
        rows = [{"debit": form.get(f"debit_{i}", ""), "credit": form.get(f"credit_{i}", ""),
                 "amount": form.get(f"amount_{i}", "")} for i in range(len(model))]
        return mark_journal(model, rows)
