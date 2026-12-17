"""Drill interface shared by every drill module and the Flask app."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol

from ..marking import MarkResult


@dataclass
class Question:
    drill_id: str
    seed: int
    title: str
    grade: int                 # 10, 11 or 12
    paper: int                 # 1 or 2
    topic: str
    instructions: str
    facts: list[tuple[str, str]]          # label/value pairs shown above the grid
    form: str                             # "journal" or "fields"
    # form == "journal": one grid row per transaction, account pick-list from `accounts`
    transactions: list[str] = field(default_factory=list)   # text of each transaction
    accounts: list[str] = field(default_factory=list)       # account ids offered
    # form == "fields": named amount inputs in order
    fields: list[tuple[str, str]] = field(default_factory=list)  # (key, label)
    # a field key listed here renders as a drop-down of these options, not an amount box
    choices: dict[str, list[str]] = field(default_factory=dict)
    model_answer: list[tuple[str, str]] = field(default_factory=list)  # shown after marking
    notes: str = ""            # short worked solution or method note shown after marking
    source: str = ""           # e.g. "Method follows Mind the Gap Gr 12 (DBE, CC BY-NC-SA)"


class Drill(Protocol):
    id: str
    grade: int
    paper: int
    topic: str
    title: str

    def generate(self, seed: int) -> Question:
        """Same seed, same question. Figures must be realistic and whole-rand where sensible."""

    def mark(self, question: Question, form: dict[str, str]) -> MarkResult:
        """form is the raw POST data.
        journal: keys 'debit_<i>', 'credit_<i>', 'amount_<i>' for i = 0..n-1.
        fields: keys equal to field keys.
        """
