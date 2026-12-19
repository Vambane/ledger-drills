"""Routes: drill index, question page and marked results."""
from __future__ import annotations

import re
import secrets

from flask import Blueprint, abort, g, jsonify, redirect, render_template, request, url_for

from ledgerdrills.accounts import CHART, Kind
from ledgerdrills.curriculum import CAPS
from ledgerdrills.drills import DRILLS
from ledgerdrills.marking import CORRECT, MESSAGES, OWN_FIGURE, TRANSPOSITION

from . import game
from .learner import game_state, record_attempt, user_attempts

bp = Blueprint("main", __name__)

GRADES = (10, 11, 12)


def _get_drill(drill_id: str):
    drill = DRILLS.get(drill_id)
    if drill is None:
        abort(404)
    return drill


def _seed_arg() -> int | None:
    raw = request.args.get("seed")
    if raw is None:
        return None
    try:
        seed = int(raw)
    except ValueError:
        abort(404)
    if seed < 0:
        abort(404)
    return seed


def _account_options(question) -> list[tuple[str, str]]:
    return [(a, CHART[a].name if a in CHART else a) for a in question.accounts]


# Up to this many accounts show as big tap-to-pick cards; a longer list stays a drop-down.
CARD_LIMIT = 18

KIND_LABEL = {Kind.ASSET: "Asset", Kind.LIABILITY: "Liability", Kind.EQUITY: "Owner's equity",
              Kind.INCOME: "Income", Kind.EXPENSE: "Expense"}


def _account_cards(question) -> list[dict]:
    """The account choices as cards: id, name and a short kind label ("Asset", "Expense"...)."""
    cards = []
    for a in question.accounts:
        acc = CHART.get(a)
        kind = ""
        if acc is not None:
            kind = "Negative asset" if _is_contra_asset(acc) else KIND_LABEL.get(acc.kind, "")
        cards.append({"id": a, "name": acc.name if acc else a, "kind": kind})
    return cards


def _learner_attempts() -> list:
    """The signed-in learner's saved attempts, oldest first; empty for anyone else."""
    user = g.get("user")
    if user is None or user["role"] != "learner":
        return []
    return user_attempts(user["id"])


def _anchor(grade: int, term, topic: str) -> str:
    """A unique id for one topic in one term: a topic such as Partnerships can span two terms."""
    slug = re.sub(r"[^a-z0-9]+", "-", topic.lower()).strip("-")
    return f"g{grade}-t{term or 0}-{slug}"


def course_map(levels: dict[str, dict]) -> list[dict]:
    """Every grade's drills, grouped by CAPS term and then topic, with mastery levels.

    Drills not yet placed in a CAPS term are listed last under term None."""
    grades = []
    for grade in GRADES:
        drills = [d for d in DRILLS.values() if d.grade == grade]
        terms: dict = {}
        for d in sorted(drills, key=lambda d: (d.paper, d.topic, d.title)):
            term = CAPS[d.id].term if d.id in CAPS else None
            topics = terms.setdefault(term, {})
            topics.setdefault(d.topic, []).append(
                {"drill": d, "mastery": levels.get(d.id, game.MASTERY_INFO["not_started"])})
        term_list = []
        for term in sorted(terms, key=lambda t: (t is None, t or 0)):
            topic_list = [
                {"topic": topic, "rows": rows, "mastery": game.mastery_of([r["drill"].id for r in rows], levels),
                 "anchor": _anchor(grade, term, topic)}
                for topic, rows in terms[term].items()
            ]
            term_list.append({"term": term, "topics": topic_list})
        mastered = sum(1 for d in drills if levels.get(d.id, {}).get("key") == "mastered")
        grades.append({
            "grade": grade, "terms": term_list, "total": len(drills),
            "percent_mastered": round(100 * mastered / len(drills)) if drills else 0,
        })
    return grades


@bp.get("/")
def index():
    """Home: the sign-in page for visitors who are not signed in, the course for everyone else."""
    if g.get("user") is None:
        return render_template("platform/signin.html", error=None, email="", home=True)
    return _course_page()


@bp.get("/learn")
def learn():
    """The course: every drill by grade, CAPS term and topic. Open to everyone, signed in or not."""
    return _course_page()


def _course_page():
    by_grade = {
        g: sorted((d for d in DRILLS.values() if d.grade == g), key=lambda d: (d.paper, d.topic, d.title))
        for g in GRADES
    }
    attempts = _learner_attempts()
    levels = game.drill_mastery(attempts)
    return render_template(
        "index.html",
        by_grade=by_grade,
        course=course_map(levels),
        todays=game.todays_set(attempts) if DRILLS else [],
        levels=levels,
        home_goals=_home_goals(),
    )


def _home_goals() -> list[dict]:
    """A signed-in learner's running goals from a parent, shown under today's set."""
    user = g.get("user")
    if user is None or user["role"] != "learner":
        return []
    from .family import goals_for_learner
    return [x for x in goals_for_learner(user["id"]) if x["status"] == "active"][:2]


@bp.get("/drill/<drill_id>")
def question(drill_id: str):
    drill = _get_drill(drill_id)
    seed = _seed_arg()
    if seed is None:
        return redirect(url_for("main.question", drill_id=drill_id, seed=secrets.randbelow(10**6)))
    q = drill.generate(seed)
    levels = game.drill_mastery(_learner_attempts())
    return render_template(
        "question.html", q=q, accounts=_account_options(q), form=request.form,
        account_cards=_account_cards(q), use_cards=len(q.accounts) <= CARD_LIMIT,
        skill=levels.get(drill_id, game.MASTERY_INFO["not_started"]) if g.get("user") else None,
    )


@bp.post("/drill/<drill_id>")
def mark(drill_id: str):
    drill = _get_drill(drill_id)
    seed = _seed_arg()
    if seed is None:
        abort(404)
    q = drill.generate(seed)
    result = drill.mark(q, request.form)
    user = g.get("user")
    before = game_state(user["id"]) if user is not None and user["role"] == "learner" else None
    attempt_id = record_attempt(q, result)
    reward = None
    if before is not None and attempt_id is not None:
        after = game_state(user["id"])
        reward = {
            "xp": after.xp - before.xp,
            "level_up": after.level > before.level,
            "new_badges": [b for b in after.badges if b["key"] not in before.badge_keys],
            "state": after,
        }
    return render_template(
        "result.html",
        q=q,
        result=result,
        messages=MESSAGES,
        ok_codes={CORRECT, OWN_FIGURE},
        attempt_id=attempt_id,
        reward=reward,
        cheer=game.encouragement(result.awarded, result.available),
        skill=game.drill_mastery(_learner_attempts()).get(drill_id) if reward else None,
    )


# ---------------------------------------------------------------------------------------
# Instant checks: one step of a drill at a time, without saving anything.
#
# The drill page asks here after each answer (debit account, credit account, amount, or one
# field) so the learner gets feedback straight away. Nothing is recorded: the score that
# counts still comes from marking the whole form at the end, with the learner's answers
# as they stand. The page keeps a wrong answer as given, so a check cannot be used to
# fish for full marks.
# ---------------------------------------------------------------------------------------

_ARTICLE = {Kind.ASSET: "an asset", Kind.LIABILITY: "a liability", Kind.EQUITY: "part of owner's equity",
            Kind.INCOME: "income", Kind.EXPENSE: "an expense"}
_AMOUNT_RE = re.compile(r"(R-?[\d\s\u00a0]+(?:,\d{2})?)\s*$")


def _is_contra_asset(acc) -> bool:
    return acc.kind == Kind.ASSET and acc.name.lower().startswith("accumulated depreciation")


def _side_reason(account_id: str, side: str) -> str:
    """Why an account goes on this side, in one plain sentence (side: 'debit' or 'credit')."""
    acc = CHART.get(account_id)
    if acc is None:
        return ""
    if _is_contra_asset(acc):
        grows = "credit"
        what = "a negative asset account"
    elif acc.debit_normal and acc.kind in (Kind.EQUITY, Kind.INCOME):
        grows = "debit"
        what = "a negative " + ("owner's equity" if acc.kind == Kind.EQUITY else "income") + " account"
    else:
        grows = acc.normal_side
        what = _ARTICLE.get(acc.kind, "an account")
    change = "increases" if side == grows else "decreases"
    return f"{acc.name} is {what}. It {change} on the {side} side."


def _journal_row(drill, q, i: int, debit: str = "", credit: str = "", amount: str = ""):
    """Mark one transaction row on its own and return its ItemResult."""
    form = {f"debit_{i}": debit, f"credit_{i}": credit, f"amount_{i}": amount}
    return drill.mark(q, form).items[i]


def _model_account(drill, q, i: int, side: str) -> str | None:
    """The correct account id for one side of transaction i, found by marking each option."""
    for a in q.accounts:
        if _journal_row(drill, q, i, **{side: a}).awarded >= 1:
            return a
    return None


def _check_journal(drill, q, form) -> dict:
    try:
        i = int(form.get("step", ""))
    except ValueError:
        abort(400)
    part = form.get("part", "")
    if not 0 <= i < len(q.transactions) or part not in {"debit", "credit", "amount"}:
        abort(400)
    value = str(form.get("value") or "").strip()

    if part == "amount":
        item = _journal_row(drill, q, i, amount=value)
        found = _AMOUNT_RE.search(item.expected)
        expected = found.group(1).strip() if found else ""
        ok = item.awarded >= 1
        if ok:
            why = f"Debits equal credits: {expected} goes on each side."
        elif TRANSPOSITION in item.codes:
            why = f"{MESSAGES[TRANSPOSITION]} The amount is {expected}."
        else:
            why = f"Look at the transaction again. The amount is {expected}."
        return {"ok": ok, "expected": expected, "why": why}

    model = _model_account(drill, q, i, part)
    other = _model_account(drill, q, i, "credit" if part == "debit" else "debit")
    ok = model is not None and value == model
    expected = CHART[model].name if model in CHART else (model or "")
    reason = _side_reason(model, part) if model else ""
    if ok:
        why = reason
    elif value and value == other:
        why = f"That account is {'credited' if part == 'debit' else 'debited'} here. {reason}"
    else:
        why = f"The account {part}ed is {expected}. {reason}"
    return {"ok": ok, "expected": expected, "why": why.strip()}


def _check_field(drill, q, form) -> dict:
    key = form.get("field", "")
    if key not in {k for k, _ in q.fields}:
        abort(400)
    answers = {k: form.get(k, "") for k, _ in q.fields}
    item = next((it for it in drill.mark(q, answers).items if it.key == key), None)
    if item is None:
        return {"ok": None, "expected": "", "why": ""}
    ok = bool(set(item.codes) & {CORRECT, OWN_FIGURE})
    if OWN_FIGURE in item.codes:
        why = MESSAGES[OWN_FIGURE]
    elif ok:
        why = ""
    else:
        extra = " ".join(MESSAGES[c] for c in item.codes if c in (TRANSPOSITION,))
        why = f"{extra} The answer is {item.expected}.".strip()
    return {"ok": ok, "expected": item.expected, "why": why}


@bp.post("/drill/<drill_id>/check")
def check(drill_id: str):
    drill = _get_drill(drill_id)
    seed = _seed_arg()
    if seed is None:
        abort(404)
    q = drill.generate(seed)
    form = request.form
    result = _check_journal(drill, q, form) if q.form == "journal" else _check_field(drill, q, form)
    return jsonify(result)
