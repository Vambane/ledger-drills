"""Auto-marker. INTERFACE ONLY: implemented by the marking agent.

Two kinds of answer:
- journal: rows of (debit account, credit account, amount), one row per transaction,
  compared row by row with the model JournalEntry list (same order as the transactions).
- fields: named amounts, with own-figure credit (a later field is checked against the
  value it should have, given the learner's own earlier figures).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from typing import Callable

from .accounts import CHART
from .engine import JournalEntry
from .money import fmt, money, parse_money

# Error codes shown to learners (keep in sync with app/templates messages).
CORRECT = "CORRECT"
OWN_FIGURE = "OWN_FIGURE"          # wrong overall, but right given the learner's earlier figures
SIDE_REVERSED = "SIDE_REVERSED"    # debit and credit accounts swapped
WRONG_ACCOUNT = "WRONG_ACCOUNT"
TRANSPOSITION = "TRANSPOSITION"    # digits swapped, e.g. 1 254 vs 1 524 (difference divisible by 9)
WRONG_AMOUNT = "WRONG_AMOUNT"
OMITTED = "OMITTED"                # blank or unreadable

MESSAGES = {
    CORRECT: "Correct.",
    OWN_FIGURE: "Correct using your own earlier figure.",
    SIDE_REVERSED: "Debit and credit are the wrong way round.",
    WRONG_ACCOUNT: "Wrong account.",
    TRANSPOSITION: "Looks like two digits are swapped.",
    WRONG_AMOUNT: "Wrong amount.",
    OMITTED: "Not answered.",
}


@dataclass
class ItemResult:
    """Result for one journal row or one field."""
    key: str                  # e.g. "row1" or "share_a"
    label: str
    awarded: int
    available: int
    codes: list[str] = field(default_factory=list)   # one or more codes above
    expected: str = ""        # human-readable model answer for feedback
    given: str = ""           # human-readable learner answer


@dataclass
class MarkResult:
    items: list[ItemResult]

    @property
    def awarded(self) -> int:
        return sum(i.awarded for i in self.items)

    @property
    def available(self) -> int:
        return sum(i.available for i in self.items)


@dataclass(frozen=True)
class FieldSpec:
    """A numeric answer field.

    compute(values) returns the correct value for this field given the learner's
    parsed earlier values (dict key -> Decimal or None). Use model values when an
    earlier learner value is missing. Fields are marked in list order.
    model is the fully correct value.
    """
    key: str
    label: str
    model: Decimal
    marks: int = 1
    compute: Callable[[dict[str, Decimal | None]], Decimal] | None = None
    tolerance: Decimal = Decimal("0.00")


def mark_journal(model: list[JournalEntry], rows: list[dict[str, str]]) -> MarkResult:
    """Mark a learner's journal rows against the model entries. Implemented in the marking PR."""
    raise NotImplementedError


def mark_fields(specs: list[FieldSpec], answers: dict[str, str]) -> MarkResult:
    """Mark named answer fields against their model figures. Implemented in the marking PR."""
    raise NotImplementedError
