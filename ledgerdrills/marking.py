"""Auto-marker. INTERFACE ONLY: implemented by the marking agent.

Two kinds of answer:
- journal: rows of (debit account, credit account, amount), one row per transaction,
  compared row by row with the model JournalEntry list (same order as the transactions).
- fields: named amounts, with own-figure credit (a later field is checked against the
  value it should have, given the learner's own earlier figures).
"""
from __future__ import annotations

import re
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
WRONG_OPTION = "WRONG_OPTION"      # drop-down answer not the correct option

MESSAGES = {
    CORRECT: "Correct.",
    OWN_FIGURE: "Correct using your own earlier figure.",
    SIDE_REVERSED: "Debit and credit are the wrong way round.",
    WRONG_ACCOUNT: "Wrong account.",
    TRANSPOSITION: "Looks like two digits are swapped.",
    WRONG_AMOUNT: "Wrong amount.",
    WRONG_OPTION: "Not the correct option.",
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
    unit: str | None = None  # "R", "%", ":1", "times", "days", "units"; None: read from label


def _blank(text) -> bool:
    return text is None or not str(text).strip()


def _dedupe(codes: list[str]) -> list[str]:
    out: list[str] = []
    for c in codes:
        if c not in out:
            out.append(c)
    return out


def _is_transposition(value: Decimal, model: Decimal) -> bool:
    """Same digits in a different order, and the difference divisible by 9."""
    a, b = int(abs(money(value)) * 100), int(abs(money(model)) * 100)
    return a != b and sorted(str(a)) == sorted(str(b)) and (a - b) % 9 == 0


def _amount_code(raw, value: Decimal | None, model: Decimal) -> str:
    if value is None:
        return OMITTED
    return TRANSPOSITION if _is_transposition(value, model) else WRONG_AMOUNT


def _account_name(account_id) -> str:
    text = "" if account_id is None else str(account_id).strip()
    return CHART[text].name if text in CHART else text


def mark_journal(model: list[JournalEntry], rows: list[dict[str, str]]) -> MarkResult:
    """rows[i] has keys 'debit', 'credit' (account ids) and 'amount' (raw text).

    3 marks per row: debit account, credit account, amount.
    """
    items: list[ItemResult] = []
    for i, entry in enumerate(model):
        target = money(entry.amount)
        expected = f"Dr {CHART[entry.debit].name} / Cr {CHART[entry.credit].name} {fmt(target)}"
        row = rows[i] if i < len(rows) and rows[i] else {}
        debit = str(row.get("debit") or "").strip()
        credit = str(row.get("credit") or "").strip()
        raw_amount = row.get("amount")
        item = ItemResult(key=f"row{i + 1}", label=f"Transaction {i + 1}",
                          awarded=0, available=3, expected=expected)
        if not debit and not credit and _blank(raw_amount):
            item.codes = [OMITTED]
            items.append(item)
            continue

        codes: list[str] = []
        awarded = 0
        if debit == entry.credit and credit == entry.debit:
            codes.append(SIDE_REVERSED)
        else:
            for given_id, model_id in ((debit, entry.debit), (credit, entry.credit)):
                if given_id == model_id:
                    awarded += 1
                else:
                    codes.append(WRONG_ACCOUNT if given_id else OMITTED)

        value = parse_money(raw_amount)
        if value is not None and value == target:
            awarded += 1
        else:
            codes.append(_amount_code(raw_amount, value, target))

        item.awarded = awarded
        item.codes = [CORRECT] if awarded == 3 else _dedupe(codes)
        amount_text = fmt(value) if value is not None else str(raw_amount or "").strip()
        item.given = f"Dr {_account_name(debit)} / Cr {_account_name(credit)} {amount_text}".strip()
        items.append(item)
    return MarkResult(items)


_UNIT_RULES = (
    (re.compile(r"^%|\(%|%\)|%,|mark-up %"), "%"),
    (re.compile(r"x : 1|: ?1\b|\bratio\b(?!.*%)", re.I), ":1"),
    (re.compile(r"\(times|\btimes\)", re.I), "times"),
    (re.compile(r"\(days|\bdays\)|period \(days", re.I), "days"),
    (re.compile(r"\(units|\bunits\b", re.I), "units"),
)


def field_unit(spec: "FieldSpec") -> str:
    """The unit a field's answer is shown in: its own unit, else read from its label."""
    if spec.unit:
        return spec.unit
    for pattern, unit in _UNIT_RULES:
        if pattern.search(spec.label):
            return unit
    return "R"


def show_value(value: Decimal | None, unit: str = "R") -> str:
    """Format a marked value for feedback: rands as R12 500,00, other units plainly."""
    if value is None:
        return ""
    if unit == "R":
        return fmt(value)
    text = f"{money(value):.2f}".rstrip("0").rstrip(".").replace(".", ",")
    if unit == "units":
        whole, _, dec = text.partition(",")
        sign = "-" if whole.startswith("-") else ""
        whole = whole.lstrip("-")
        groups = []
        while whole:
            groups.insert(0, whole[-3:])
            whole = whole[:-3]
        text = sign + " ".join(groups) + ("," + dec if dec else "")
    return {"%": f"{text}%", ":1": f"{text} : 1"}.get(unit, f"{text} {unit}")


def mark_fields(specs: list[FieldSpec], answers: dict[str, str]) -> MarkResult:
    """answers maps field key -> raw learner text."""
    answers = answers or {}
    values: dict[str, Decimal | None] = {s.key: parse_money(answers.get(s.key)) for s in specs}
    items: list[ItemResult] = []
    for spec in specs:
        raw = answers.get(spec.key)
        value = values[spec.key]
        unit = field_unit(spec)
        item = ItemResult(key=spec.key, label=spec.label, awarded=0, available=spec.marks,
                          expected=show_value(spec.model, unit),
                          given=show_value(value, unit) if value is not None else str(raw or "").strip())
        if value is not None and abs(value - money(spec.model)) <= spec.tolerance:
            item.awarded, item.codes = spec.marks, [CORRECT]
        else:
            own = None
            if value is not None and spec.compute is not None:
                try:
                    own = money(spec.compute(values))
                except Exception:  # a broken compute never crashes marking
                    own = None
            if own is not None and abs(value - own) <= spec.tolerance:
                item.awarded, item.codes = spec.marks, [OWN_FIGURE]
            else:
                item.codes = [_amount_code(raw, value, money(spec.model))]
        items.append(item)
    return MarkResult(items)


def mark_choices(model: dict[str, tuple[str, str, int]], answers: dict[str, str]) -> MarkResult:
    """Mark drop-down answers. model maps key -> (label, correct option, marks)."""
    answers = answers or {}
    items: list[ItemResult] = []
    for key, (label, correct, marks) in model.items():
        given = str(answers.get(key) or "").strip()
        item = ItemResult(key=key, label=label, awarded=0, available=marks, expected=correct, given=given)
        if given == correct:
            item.awarded, item.codes = marks, [CORRECT]
        else:
            item.codes = [OMITTED if not given else WRONG_OPTION]
        items.append(item)
    return MarkResult(items)
