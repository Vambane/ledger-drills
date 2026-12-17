"""Teacher-written General Journal drills ("templates").

A template is plain JSON: transactions with amount placeholders and ranges, and the
debit and credit account for each. Example:

    {"slug": "credit-purchases", "title": "Credit purchases", "grade": 10, "paper": 1,
     "placeholders": {"a": {"min": 5000, "max": 20000, "step": 100}},
     "transactions": [{"text": "Bought equipment on credit from Solo Suppliers, R{a}",
                       "debit": "equipment", "credit": "creditors_control", "amount": "a"}]}

Placeholders are written {name}: lower-case letters, digits and underscores, starting
with a letter. Text is filled with a regex, never str.format, so a template cannot
reach Python attributes. Saved templates are files <slug>.json in TEMPLATES_DIR and
register as drills "tpl-<slug>" at run time.
"""
from __future__ import annotations

import json
import os
import random
import re
import tempfile
from decimal import Decimal
from pathlib import Path

from .accounts import CHART
from .curriculum import CAPS, CapsPlacement
from .drills import DRILLS
from .drills.base import Question
from .engine import JournalEntry
from .marking import MarkResult, mark_journal
from .money import fmt

PREFIX = "tpl-"
SLUG = re.compile(r"^[a-z0-9](?:[a-z0-9-]{1,38}[a-z0-9])$")
NAME = re.compile(r"^[a-z][a-z0-9_]{0,19}$")
PLACEHOLDER = re.compile(r"\{([a-z][a-z0-9_]{0,19})\}")
MAX_TRANSACTIONS = 10
MAX_PLACEHOLDERS = 10
MAX_AMOUNT = 10_000_000
SOURCE_KEY = "teacher-template"


class TemplateError(ValueError):
    def __init__(self, errors: list[str]):
        super().__init__("; ".join(errors))
        self.errors = errors


def _int(value, label: str, errors: list[str]) -> int | None:
    try:
        if isinstance(value, bool):
            raise ValueError
        if isinstance(value, str):
            value = value.strip().replace(" ", "")
        return int(value)
    except (TypeError, ValueError):
        errors.append(f"{label} must be a whole number.")
        return None


def _text(data: dict, key: str, label: str, limit: int, errors: list[str], required=True) -> str:
    value = str(data.get(key) or "").strip()
    if required and not value:
        errors.append(f"{label} is required.")
    if len(value) > limit:
        errors.append(f"{label} is longer than {limit} characters.")
    return value


def validate(data: dict) -> dict:
    """Return a clean template dict, or raise TemplateError listing every problem."""
    errors: list[str] = []
    if not isinstance(data, dict):
        raise TemplateError(["Template must be an object."])
    slug = str(data.get("slug") or "").strip()
    if not SLUG.match(slug):
        errors.append("Short name must be 3 to 40 lower-case letters, digits or hyphens.")
    clean = {
        "slug": slug,
        "title": _text(data, "title", "Title", 120, errors),
        "topic": _text(data, "topic", "Topic", 80, errors, required=False) or "General Journal",
        "instructions": _text(data, "instructions", "Instructions", 600, errors, required=False),
        "notes": _text(data, "notes", "Worked-solution notes", 1000, errors, required=False),
    }
    grade = _int(data.get("grade"), "Grade", errors)
    paper = _int(data.get("paper") or 1, "Paper", errors)
    term = _int(data.get("term") or 1, "Term", errors)
    if grade is not None and grade not in (10, 11, 12):
        errors.append("Grade must be 10, 11 or 12.")
    if paper is not None and paper not in (1, 2):
        errors.append("Paper must be 1 or 2.")
    if term is not None and not 1 <= term <= 4:
        errors.append("Term must be 1 to 4.")
    clean.update(grade=grade, paper=paper, term=term)

    raw_ph = data.get("placeholders") or {}
    if not isinstance(raw_ph, dict):
        errors.append("Placeholders must be a mapping of name to range.")
        raw_ph = {}
    if len(raw_ph) > MAX_PLACEHOLDERS:
        errors.append(f"At most {MAX_PLACEHOLDERS} placeholders.")
    placeholders: dict[str, dict[str, int]] = {}
    for name, rng in raw_ph.items():
        name = str(name)
        if not NAME.match(name):
            errors.append(f"Placeholder name '{name[:20]}' must start with a letter and use "
                          "only a-z, 0-9 and _.")
            continue
        rng = rng if isinstance(rng, dict) else {}
        lo = _int(rng.get("min"), f"Minimum of {{{name}}}", errors)
        hi = _int(rng.get("max"), f"Maximum of {{{name}}}", errors)
        step = _int(rng.get("step") or 1, f"Step of {{{name}}}", errors)
        if None in (lo, hi, step):
            continue
        if not (1 <= lo <= hi <= MAX_AMOUNT):
            errors.append(f"Range of {{{name}}} must satisfy 1 <= min <= max <= {MAX_AMOUNT}.")
        if step < 1:
            errors.append(f"Step of {{{name}}} must be at least 1.")
        placeholders[name] = {"min": lo, "max": hi, "step": step}

    raw_tx = data.get("transactions") or []
    if not isinstance(raw_tx, list) or not raw_tx:
        errors.append("Add at least one transaction.")
        raw_tx = raw_tx if isinstance(raw_tx, list) else []
    if len(raw_tx) > MAX_TRANSACTIONS:
        errors.append(f"At most {MAX_TRANSACTIONS} transactions.")
    used: set[str] = set()
    transactions = []
    for n, tx in enumerate(raw_tx, start=1):
        tx = tx if isinstance(tx, dict) else {}
        text = str(tx.get("text") or "").strip()
        if not text:
            errors.append(f"Transaction {n}: text is required.")
        if len(text) > 300:
            errors.append(f"Transaction {n}: text is longer than 300 characters.")
        names = PLACEHOLDER.findall(text)
        leftover = PLACEHOLDER.sub("", text)
        if "{" in leftover or "}" in leftover:
            errors.append(f"Transaction {n}: bad placeholder. Write placeholders as {{a}} with a "
                          "lower-case name.")
        for nm in names:
            if nm not in raw_ph:
                errors.append(f"Transaction {n}: placeholder {{{nm}}} has no range.")
        amount = str(tx.get("amount") or "").strip()
        if not amount and len(set(names)) == 1:
            amount = names[0]
        if not amount:
            errors.append(f"Transaction {n}: choose which placeholder is the amount.")
        elif amount not in raw_ph:
            errors.append(f"Transaction {n}: amount placeholder {{{amount[:20]}}} has no range.")
        debit = str(tx.get("debit") or "").strip()
        credit = str(tx.get("credit") or "").strip()
        for side, acc in (("debit", debit), ("credit", credit)):
            if acc not in CHART:
                errors.append(f"Transaction {n}: unknown {side} account '{acc[:40]}'.")
        if debit and debit == credit:
            errors.append(f"Transaction {n}: debit and credit accounts must differ.")
        used.update(names)
        used.add(amount)
        transactions.append({"text": text, "debit": debit, "credit": credit, "amount": amount})
    for name in placeholders:
        if name not in used:
            errors.append(f"Placeholder {{{name}}} is not used in any transaction.")
    clean.update(placeholders=placeholders, transactions=transactions)
    if errors:
        raise TemplateError(errors)
    return clean


def _rands(n: int) -> str:
    return fmt(Decimal(n)).removeprefix("R").removesuffix(",00")


class TemplateDrill:
    """A registered drill built from a validated template."""

    def __init__(self, template: dict):
        self.template = validate(template)
        t = self.template
        self.id = PREFIX + t["slug"]
        self.grade, self.paper, self.topic, self.title = t["grade"], t["paper"], t["topic"], t["title"]

    def _values(self, seed: int) -> dict[str, int]:
        rng = random.Random(seed)
        return {name: rng.randrange(r["min"], r["max"] + 1, r["step"])
                for name, r in sorted(self.template["placeholders"].items())}

    def build(self, seed: int) -> tuple[Question, list[JournalEntry]]:
        values = self._values(seed)
        texts, model = [], []
        for tx in self.template["transactions"]:
            text = PLACEHOLDER.sub(lambda m: _rands(values[m.group(1)]), tx["text"])
            texts.append(text)
            model.append(JournalEntry("", tx["debit"], tx["credit"],
                                      Decimal(values[tx["amount"]]), text))
        answers = [(f"Transaction {i + 1}",
                    f"Dr {CHART[e.debit].name} / Cr {CHART[e.credit].name} {fmt(e.amount)}")
                   for i, e in enumerate(model)]
        notes = self.template["notes"] or (
            "For each transaction decide which account increases or decreases and on which side: "
            + "; ".join(f"{i + 1}. Dr {CHART[e.debit].name}, Cr {CHART[e.credit].name}"
                        for i, e in enumerate(model)) + ".")
        q = Question(
            drill_id=self.id, seed=seed, title=self.title, grade=self.grade, paper=self.paper,
            topic=self.topic,
            instructions=self.template["instructions"] or (
                "Record the transactions in the General Journal. For each transaction choose the "
                "account debited, the account credited and the amount."),
            facts=[], form="journal", transactions=texts, accounts=list(CHART),
            model_answer=answers, notes=notes, source="Teacher-written template",
        )
        return q, model

    def generate(self, seed: int) -> Question:
        return self.build(seed)[0]

    def mark(self, question: Question, form: dict[str, str]) -> MarkResult:
        model = self.build(question.seed)[1]
        rows = [{"debit": form.get(f"debit_{i}", ""), "credit": form.get(f"credit_{i}", ""),
                 "amount": form.get(f"amount_{i}", "")} for i in range(len(model))]
        return mark_journal(model, rows)


def register_template(template: dict) -> TemplateDrill:
    """Register (or replace) a template drill. Only tpl- ids are ever replaced."""
    drill = TemplateDrill(template)
    existing = DRILLS.get(drill.id)
    if existing is not None and not isinstance(existing, TemplateDrill):
        raise TemplateError([f"Drill id {drill.id} is already used by a built-in drill."])
    DRILLS[drill.id] = drill
    CAPS[drill.id] = CapsPlacement(drill.grade, drill.template["term"], drill.paper,
                                   f"Teacher template: {drill.topic}", (SOURCE_KEY,))
    return drill


def unregister(drill_id: str) -> None:
    if drill_id.startswith(PREFIX) and isinstance(DRILLS.get(drill_id), TemplateDrill):
        DRILLS.pop(drill_id, None)
        CAPS.pop(drill_id, None)


def path_for(folder: str | os.PathLike, slug: str) -> Path:
    if not SLUG.match(slug):
        raise TemplateError(["Bad short name."])
    return Path(folder) / f"{slug}.json"


def load(folder: str | os.PathLike, slug: str) -> dict:
    return json.loads(path_for(folder, slug).read_text(encoding="utf-8"))


def list_templates(folder: str | os.PathLike) -> list[dict]:
    out = []
    base = Path(folder)
    if not base.is_dir():
        return out
    for p in sorted(base.glob("*.json")):
        try:
            out.append(validate(json.loads(p.read_text(encoding="utf-8"))))
        except (OSError, ValueError):
            continue          # a broken file never stops the app; the editor shows valid ones
    return out


def save(folder: str | os.PathLike, data: dict) -> TemplateDrill:
    """Validate, write atomically, and register at once."""
    clean = validate(data)
    target = path_for(folder, clean["slug"])
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=target.parent, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        json.dump(clean, fh, indent=2, ensure_ascii=False)
    os.replace(tmp, target)
    return register_template(clean)


def delete(folder: str | os.PathLike, slug: str) -> bool:
    """Remove a saved template and its drill. Returns False if there was none."""
    target = path_for(folder, slug)
    unregister(PREFIX + slug)
    if not target.exists():
        return False
    target.unlink()
    return True


def load_all(folder: str | os.PathLike) -> list[TemplateDrill]:
    drills = []
    for t in list_templates(folder):
        try:
            drills.append(register_template(t))
        except TemplateError:
            continue
    return drills
