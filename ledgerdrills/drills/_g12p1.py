"""Shared helpers for the Grade 12 Paper 1 drills (company financial reporting).

The leading underscore keeps this module out of drill auto-discovery.
"""
from __future__ import annotations

import random
import re
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal

from ..accounts import Account, Kind, add_accounts
from ..curriculum import CapsPlacement, place
from ..marking import FieldSpec, MarkResult, mark_choices, mark_fields
from ..money import fmt, money, parse_money
from .base import Question

SOURCE = ("Method follows Mind the Gap Grade 12 Accounting (DBE, CC BY-NC-SA) "
          "and the NSC marking guidelines")
BASE_SOURCES = ("caps-accounting-fet", "mtg-accounting-gr12", "exam-guidelines-gr12-2021",
                "atp-accounting-gr12-2021")
MEMOS = ("nsc-2021-nov-p1-mg", "nsc-2024-mj-p1-mg", "nsc-2024-nov-p1-qp")

COMPANIES = ["Umoya Outdoor Ltd", "Karoo Kitchenware Ltd", "Siyakha Hardware Ltd",
             "Bayside Pharmacies Ltd", "Ntaba Sportswear Ltd", "Protea Stationers Ltd",
             "Lekker Linen Ltd", "Imbali Florists Ltd", "Tafelberg Tiles Ltd",
             "Ubuntu Electronics Ltd"]
# (year-end label, previous year-end label, months of the year as names, first month first)
YEARS = [("28 February 2027", "29 February 2026"), ("30 June 2026", "30 June 2025"),
         ("31 December 2026", "31 December 2025"), ("31 March 2027", "31 March 2026")]

# Accounts unique to companies (CAPS names).
add_accounts(
    Account("ordinary_share_capital", "Ordinary share capital", Kind.EQUITY),
    Account("retained_income", "Retained income", Kind.EQUITY),
    Account("appropriation", "Appropriation account", Kind.EQUITY),
    Account("income_tax", "Income tax", Kind.EXPENSE),
    Account("sars_income_tax", "SARS: Income tax", Kind.LIABILITY),
    Account("dividends_on_os", "Dividends on ordinary shares", Kind.EQUITY, debit_normal=True),
    Account("shareholders_for_dividends", "Shareholders for dividends", Kind.LIABILITY),
    Account("directors_fees", "Directors' fees", Kind.EXPENSE),
    Account("audit_fees", "Audit fees", Kind.EXPENSE),
)


def r(x) -> str:
    """Format whole or cent amounts for facts."""
    return fmt(money(x))


def n(x: int) -> str:
    """Whole number with SA thousands spaces."""
    return f"{int(x):,}".replace(",", " ")


def plain_input(text) -> str:
    """Tidy a ratio, percentage, cents or count answer: drop units and read a decimal comma.

    '56,3%' -> '56.3', '1,6 : 1' -> '1.6', '74,8c' -> '74.8'. A comma followed by three
    digits is a thousands separator, as in '455,000'.
    """
    t = str(text or "").strip().lower()
    t = re.sub(r"\s*:\s*1\s*$", "", t)
    t = re.sub(r"(%|cents?|c|days?|times|shares)\s*$", "", t).strip()
    if t.count(",") == 1 and "." not in t and re.fullmatch(r"[-(]?[\d ]*,\d{1,2}\)?", t):
        t = t.replace(",", ".")
    return t


def one_dp(x: Decimal) -> Decimal:
    return Decimal(x).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)


def val(values: dict, key: str, model):
    """Learner's earlier figure, or the model figure if they left it blank."""
    x = values.get(key)
    return Decimal(model) if x is None else x


def placement(drill_id: str, term: int, caps_topic: str, extra: tuple[str, ...] = MEMOS):
    return place(drill_id, CapsPlacement(12, term, 1, caps_topic, BASE_SOURCES + extra))


@dataclass
class Built:
    question: Question
    specs: list[FieldSpec] = field(default_factory=list)
    choices: dict[str, tuple[str, str, int]] = field(default_factory=dict)  # key -> (label, correct, marks)
    facts: dict = field(default_factory=dict)


class FieldsDrill:
    """Base for fields drills that may mix amount boxes and drop-downs."""
    id = ""
    grade = 12
    paper = 1
    topic = ""
    title = ""

    def build(self, seed: int) -> Built:  # pragma: no cover - overridden
        raise NotImplementedError

    def generate(self, seed: int) -> Question:
        return self.build(seed).question

    def specs(self, seed: int) -> list[FieldSpec]:
        return self.build(seed).specs

    def model_form(self, seed: int) -> dict[str, str]:
        b = self.build(seed)
        form = {s.key: str(s.model) for s in b.specs}
        form.update({k: c for k, (_, c, _) in b.choices.items()})
        return form

    def mark(self, question: Question, form: dict[str, str]) -> MarkResult:
        b = self.build(question.seed)
        form = form or {}
        items = []
        if b.specs:
            raw = {s.key: (plain_input(form.get(s.key, "")) if s.key in self.PLAIN
                           else form.get(s.key, "")) for s in b.specs}
            items += mark_fields(b.specs, raw).items
            for it in items:  # show ratios and counts without the rand sign
                if it.key in self.PLAIN:
                    spec = next(s for s in b.specs if s.key == it.key)
                    it.expected = self.show(it.key, spec.model)
                    given = parse_money(raw[it.key])
                    it.given = self.show(it.key, given) if given is not None else str(raw[it.key] or "").strip()
        if b.choices:
            items += mark_choices(b.choices, {k: form.get(k, "") for k in b.choices}).items
        order = {k: i for i, (k, _) in enumerate(question.fields)}
        items.sort(key=lambda it: order.get(it.key, len(order)))
        return MarkResult(items)

    # keys of fields that are not rand amounts (ratios, percentages, cents, counts)
    PLAIN: frozenset[str] = frozenset()

    def show(self, key: str, value) -> str:
        if value is None:
            return ""
        if key in self.PLAIN:
            if value == value.to_integral():
                return n(int(value))
            return str(value.normalize()).replace(".", ",")
        return fmt(value)

    def question(self, seed: int, instructions: str, facts, specs, choices=None,
                 options: dict[str, list[str]] | None = None, notes: str = "",
                 order: list[str] | None = None) -> Question:
        """Build the Question; order lists field keys when choices sit between amounts."""
        choices = choices or {}
        labels = {s.key: s.label for s in specs}
        labels.update({k: lab for k, (lab, _, _) in choices.items()})
        models = {s.key: self.show(s.key, s.model) for s in specs}
        models.update({k: c for k, (_, c, _) in choices.items()})
        keys = order or [s.key for s in specs] + list(choices)
        return Question(
            drill_id=self.id, seed=seed, title=self.title, grade=self.grade, paper=self.paper,
            topic=self.topic, instructions=instructions, facts=facts, form="fields",
            fields=[(k, labels[k]) for k in keys], choices=dict(options or {}),
            model_answer=[(labels[k], models[k]) for k in keys], notes=notes, source=SOURCE)


def rng_for(seed: int) -> random.Random:
    return random.Random(seed)


def shuffled_options(rng: random.Random, options: list[str]) -> list[str]:
    out = list(options)
    rng.shuffle(out)
    return out
