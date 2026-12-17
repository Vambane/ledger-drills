"""Routes: drill index, question page and marked results."""
from __future__ import annotations

import secrets

from flask import Blueprint, abort, g, redirect, render_template, request, url_for

from ledgerdrills.accounts import CHART
from ledgerdrills.drills import DRILLS
from ledgerdrills.marking import CORRECT, MESSAGES, OWN_FIGURE

from . import game
from .learner import game_state, record_attempt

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


@bp.get("/")
def index():
    by_grade = {
        g: sorted((d for d in DRILLS.values() if d.grade == g), key=lambda d: (d.paper, d.topic, d.title))
        for g in GRADES
    }
    return render_template("index.html", by_grade=by_grade)


@bp.get("/drill/<drill_id>")
def question(drill_id: str):
    drill = _get_drill(drill_id)
    seed = _seed_arg()
    if seed is None:
        return redirect(url_for("main.question", drill_id=drill_id, seed=secrets.randbelow(10**6)))
    q = drill.generate(seed)
    return render_template("question.html", q=q, accounts=_account_options(q), form=request.form)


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
    )
