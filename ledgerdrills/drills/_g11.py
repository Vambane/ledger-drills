"""Shared helpers for the Grade 11 drill modules (private: not auto-registered).

A Grade 11 "fields" drill builds a list of parts in display order. Each part is either a
FieldSpec (an amount, marked with own-figure credit) or a Choice (a drop-down). The helper
turns the parts into a Question and marks the learner's answers in the same order.
"""
from __future__ import annotations

import random
from dataclasses import dataclass
from decimal import Decimal

from ..curriculum import CapsPlacement, place
from ..engine import JournalEntry
from ..marking import FieldSpec, MarkResult, mark_choices, mark_fields, mark_journal
from ..money import fmt, money
from .base import Question

CAPS_KEY = "caps-accounting-fet"
MTG_KEY = "mtg-accounting-gr12"
SRC_CAPS = "Method follows the DBE CAPS Accounting curriculum (FET, Grade 11)."
SRC_MTG = (SRC_CAPS + " Formats and terms informed by Mind the Gap Grade 12 Accounting "
           "(DBE, CC BY-NC-SA).")

FIRST_NAMES = ["Naledi", "Themba", "Ayesha", "Johan", "Lindiwe", "Fatima", "Mandla", "Kabelo",
               "Chantal", "Nomsa", "Riaan", "Siyabonga", "Priya", "Thandi", "Pieter", "Zanele"]
SURNAMES = ["Mokoena", "Daniels", "Naidoo", "van Wyk", "Dlamini", "Petersen", "Khumalo",
            "Botha", "Mahlangu", "Pillay", "Jacobs", "Ntuli"]
TOWNS = ["Gqeberha", "Polokwane", "Mbombela", "Stellenbosch", "Kimberley", "Durban",
         "Bloemfontein", "Mthatha", "Rustenburg", "George"]


@dataclass(frozen=True)
class Choice:
    key: str
    label: str
    options: tuple[str, ...]
    correct: str
    marks: int = 1


def val(values: dict, key: str, model):
    """Learner's earlier figure, or the model figure when the learner left it blank."""
    v = values.get(key)
    return model if v is None else v


def D(x) -> Decimal:
    return money(x)


def rands(n) -> str:
    return fmt(Decimal(n))


def g11_place(drill_id: str, term: int, caps_topic: str, mtg: bool = False) -> None:
    sources = (CAPS_KEY, MTG_KEY) if mtg else (CAPS_KEY,)
    place(drill_id, CapsPlacement(11, term, 1, caps_topic, sources))


def shuffled(rng: random.Random, options) -> tuple[str, ...]:
    opts = list(options)
    rng.shuffle(opts)
    return tuple(opts)


def model_text(part) -> str:
    return part.correct if isinstance(part, Choice) else fmt(money(part.model))


class FieldsDrill:
    """Base for Grade 11 drills answered in named fields and drop-downs.

    Subclasses set id, topic, title and implement parts(rng) returning
    (parts, instructions, facts, notes).
    """
    grade = 11
    paper = 1
    source = SRC_CAPS

    def parts(self, rng: random.Random):  # pragma: no cover - abstract
        raise NotImplementedError

    def build(self, seed: int):
        parts, instructions, facts, notes = self.parts(random.Random(seed))
        q = Question(
            drill_id=self.id, seed=seed, title=self.title, grade=self.grade,
            paper=self.paper, topic=self.topic, instructions=instructions, facts=facts,
            form="fields", fields=[(p.key, p.label) for p in parts],
            choices={p.key: list(p.options) for p in parts if isinstance(p, Choice)},
            model_answer=[(p.label, model_text(p)) for p in parts],
            notes=notes, source=self.source,
        )
        return q, parts

    def generate(self, seed: int) -> Question:
        return self.build(seed)[0]

    def specs(self, seed: int) -> list[FieldSpec]:
        return [p for p in self.build(seed)[1] if isinstance(p, FieldSpec)]

    def model_form(self, seed: int) -> dict[str, str]:
        """A form filled with the model answer (used by tests and the demo)."""
        return {p.key: (p.correct if isinstance(p, Choice) else str(money(p.model)))
                for p in self.build(seed)[1]}

    def mark(self, question: Question, form: dict[str, str]) -> MarkResult:
        form = form or {}
        parts = self.build(question.seed)[1]
        specs = [p for p in parts if isinstance(p, FieldSpec)]
        chosen = {p.key: (p.label, p.correct, p.marks) for p in parts if isinstance(p, Choice)}
        by_key = {}
        if specs:
            by_key.update({i.key: i for i in mark_fields(
                specs, {s.key: form.get(s.key, "") for s in specs}).items})
        if chosen:
            by_key.update({i.key: i for i in mark_choices(
                chosen, {k: form.get(k, "") for k in chosen}).items})
        return MarkResult([by_key[p.key] for p in parts])


class JournalDrill:
    """Base for Grade 11 drills answered in the General Journal grid.

    Subclasses implement entries(rng) returning (entries, instructions, facts, notes, accounts).
    """
    grade = 11
    paper = 1
    source = SRC_CAPS

    def build(self, seed: int):
        model, instructions, facts, notes, accounts = self.entries(random.Random(seed))
        from ..accounts import CHART
        q = Question(
            drill_id=self.id, seed=seed, title=self.title, grade=self.grade,
            paper=self.paper, topic=self.topic, instructions=instructions, facts=facts,
            form="journal", transactions=[f"{e.date}: {e.narration}" for e in model],
            accounts=accounts,
            model_answer=[(f"Transaction {i + 1}",
                           f"Dr {CHART[e.debit].name} / Cr {CHART[e.credit].name} {fmt(e.amount)}")
                          for i, e in enumerate(model)],
            notes=notes, source=self.source,
        )
        return q, model

    def generate(self, seed: int) -> Question:
        return self.build(seed)[0]

    def model(self, seed: int) -> list[JournalEntry]:
        return self.build(seed)[1]

    def model_form(self, seed: int) -> dict[str, str]:
        form = {}
        for i, e in enumerate(self.model(seed)):
            form.update({f"debit_{i}": e.debit, f"credit_{i}": e.credit,
                         f"amount_{i}": str(e.amount)})
        return form

    def mark(self, question: Question, form: dict[str, str]) -> MarkResult:
        model = self.model(question.seed)
        form = form or {}
        rows = [{"debit": form.get(f"debit_{i}", ""), "credit": form.get(f"credit_{i}", ""),
                 "amount": form.get(f"amount_{i}", "")} for i in range(len(model))]
        return mark_journal(model, rows)
