"""Routes: drill index, question page and marked results."""
from __future__ import annotations

import re
import secrets

from flask import Blueprint, abort, g, redirect, render_template, request, url_for

from ledgerdrills.accounts import CHART
from ledgerdrills.curriculum import CAPS
from ledgerdrills.drills import DRILLS
from ledgerdrills.marking import CORRECT, MESSAGES, OWN_FIGURE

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
