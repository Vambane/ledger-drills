"""Shared plumbing for the Grade 12 Paper 2 drills (g12p2_*.py).

The leading underscore keeps this module out of drill auto-discovery. A drill
subclasses P2Drill and implements build(seed) -> Built. Built holds the question
plus whatever marks it: amount fields (FieldSpec, with own-figure credit), drop-down
picks (marked with mark_choices) and/or journal rows (marked with mark_journal).
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal

from ..engine import JournalEntry
from ..marking import FieldSpec, MarkResult, mark_choices, mark_fields, mark_journal
from ..money import fmt, money
from .base import Question

D = Decimal
SOURCE = ("Method follows Mind the Gap Grade 12 Accounting (DBE, CC BY-NC-SA) "
          "and the NSC marking guidelines")
BASE_SOURCES = ("caps-accounting-fet", "atp-accounting-gr12-2021", "exam-guidelines-gr12-2021",
                "mtg-accounting-gr12")

BUSINESSES = ["Mokoena", "Van Wyk", "Pillay", "Dlamini", "Abrahams", "Nkosi", "Botha", "Khumalo",
              "Govender", "Jacobs", "Mahlangu", "Petersen", "Sithole", "Naidoo"]
PEOPLE = ["T. Mabuza", "R. Daniels", "L. Ntuli", "F. Essop", "K. Visser", "N. Bhengu", "P. Maree",
          "Z. Cele", "A. Moodley", "S. Fortuin", "B. Radebe", "J. Stander", "M. Ismail"]


def val(v: dict, key: str, model):
    """Learner's parsed value for key, or the model value when blank."""
    x = v.get(key)
    return model if x is None else x


def pct(value, places: str = "0.1") -> Decimal:
    """Round a percentage or rate (half up) to the given places."""
    return D(str(value)).quantize(D(places), rounding=ROUND_HALF_UP)


def ceil_units(value) -> Decimal:
    """Break-even and similar unit counts round up to the next whole unit."""
    return D(math.ceil(D(str(value)) - D("0.0000001")))


def plain(value: Decimal) -> str:
    """Show a count, rate or percentage without the rand sign: 5 518, 48,9."""
    s = f"{D(value):f}"
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    whole, _, dec = s.partition(".")
    sign, whole = ("-", whole[1:]) if whole.startswith("-") else ("", whole)
    groups = []
    while whole:
        groups.insert(0, whole[-3:])
        whole = whole[:-3]
    return sign + " ".join(groups) + ("," + dec if dec else "")


@dataclass
class Pick:
    """A drop-down answer."""
    key: str
    label: str
    correct: str
    options: list[str]
    marks: int = 2


@dataclass
class Built:
    question: Question
    specs: list[FieldSpec] = field(default_factory=list)
    picks: list[Pick] = field(default_factory=list)
    journal: list[JournalEntry] = field(default_factory=list)
    check: dict = field(default_factory=dict)       # extra figures for tests


class P2Drill:
    """Base for Grade 12 Paper 2 drills."""
    id = ""
    grade = 12
    paper = 2
    topic = ""
    title = ""
    plain_keys: frozenset[str] = frozenset()      # fields shown without a rand sign

    def build(self, seed: int) -> Built:  # pragma: no cover - abstract
        raise NotImplementedError

    def generate(self, seed: int) -> Question:
        return self.build(seed).question

    def fields_question(self, seed: int, instructions: str, facts, items, notes: str,
                        rng: random.Random, check: dict | None = None) -> Built:
        """items: FieldSpec and Pick objects in display order. Pick options are shuffled."""
        specs = [i for i in items if isinstance(i, FieldSpec)]
        picks = [i for i in items if isinstance(i, Pick)]
        choices, model_answer = {}, []
        for it in items:
            if isinstance(it, Pick):
                opts = list(it.options)
                assert it.correct in opts and len(set(opts)) == len(opts)
                rng.shuffle(opts)
                choices[it.key] = opts
                model_answer.append((it.label, it.correct))
            else:
                shown = plain(money(it.model)) if it.key in self.plain_keys else fmt(it.model)
                model_answer.append((it.label, shown))
        q = Question(drill_id=self.id, seed=seed, title=self.title, grade=self.grade,
                     paper=self.paper, topic=self.topic, instructions=instructions,
                     facts=list(facts), form="fields",
                     fields=[(i.key, i.label) for i in items], choices=choices,
                     model_answer=model_answer, notes=notes, source=SOURCE)
        return Built(q, specs=specs, picks=picks, check=check or {})

    def mark(self, question: Question, form: dict[str, str]) -> MarkResult:
        b = self.build(question.seed)
        form = form or {}
        items = []
        if b.journal:
            rows = [{"debit": form.get(f"debit_{i}", ""), "credit": form.get(f"credit_{i}", ""),
                     "amount": form.get(f"amount_{i}", "")} for i in range(len(b.journal))]
            items += mark_journal(b.journal, rows).items
        if b.specs:
            items += mark_fields(b.specs, {s.key: form.get(s.key, "") for s in b.specs}).items
        if b.picks:
            model = {p.key: (p.label, p.correct, p.marks) for p in b.picks}
            items += mark_choices(model, {p.key: form.get(p.key, "") for p in b.picks}).items
        return MarkResult(items)

    def model_form(self, seed: int) -> dict[str, str]:
        """A form holding the full model answer (used by tests)."""
        b = self.build(seed)
        form: dict[str, str] = {}
        for i, e in enumerate(b.journal):
            form.update({f"debit_{i}": e.debit, f"credit_{i}": e.credit,
                         f"amount_{i}": fmt(e.amount)})
        for s in b.specs:
            form[s.key] = str(money(s.model))
        for p in b.picks:
            form[p.key] = p.correct
        return form
