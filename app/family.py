"""Parent side ("My family"): link to a learner, follow their progress, set goals and send cheers.

A parent sees only learners linked to them. A link is made in one of two ways:
- the parent creates the learner's account here (the learner signs in with a username), or
- the learner makes a one-time family code on their dashboard and the parent enters it.
Nothing is emailed: the app runs offline. See app/family_game.py for the points and badges.
"""
from __future__ import annotations

import secrets
import sqlite3
from datetime import datetime, timedelta, timezone

from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for
from werkzeug.security import generate_password_hash

from ledgerdrills.drills import DRILLS
from ledgerdrills.marking import MESSAGES

from . import family_game as fg
from . import game
from .auth import MIN_PASSWORD, clean_login, login_problem, login_required
from .db import get_db, now
from .learner import OK_CODES, user_attempts

bp = Blueprint("family", __name__, url_prefix="/family")

CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # no 0/O or 1/I
CODE_LENGTH = 8
CODE_HOURS = 24  # a family code works once, within a day of being made
MAX_REWARD = 100


# ----- shared helpers (also used by the learner side) -------------------------------------

def new_family_code(learner_id: int) -> str:
    db = get_db()
    while True:
        code = "".join(secrets.choice(CODE_ALPHABET) for _ in range(CODE_LENGTH))
        if db.execute("SELECT 1 FROM family_codes WHERE code = ?", (code,)).fetchone() is None:
            break
    db.execute("INSERT OR REPLACE INTO family_codes (learner_id, code, created_at) VALUES (?, ?, ?)",
               (learner_id, code, now()))
    db.commit()
    return code


def live_family_code(learner_id: int) -> str | None:
    row = get_db().execute("SELECT code, created_at FROM family_codes WHERE learner_id = ?", (learner_id,)).fetchone()
    if row is None or _expired(row["created_at"]):
        return None
    return row["code"]


def _expired(created_at: str) -> bool:
    made = datetime.fromisoformat(created_at)
    if made.tzinfo is None:
        made = made.replace(tzinfo=timezone.utc)
    return datetime.now(timezone.utc) - made > timedelta(hours=CODE_HOURS)


def goals_for_learner(learner_id: int, parent_id: int | None = None) -> list[dict]:
    """Goals set for a learner (by one parent, or by any), with progress, newest first."""
    db = get_db()
    sql = ("SELECT f.*, u.name AS parent_name FROM family_goals f JOIN users u ON u.id = f.parent_id"
           " WHERE f.learner_id = ?")
    args: list = [learner_id]
    if parent_id is not None:
        sql += " AND f.parent_id = ?"
        args.append(parent_id)
    rows = db.execute(sql + " ORDER BY f.created_at DESC, f.id DESC", args).fetchall()
    attempts = user_attempts(learner_id)
    return [fg.goal_progress(r, attempts) for r in rows]


def parents_of(learner_id: int) -> list:
    return get_db().execute(
        "SELECT u.id, u.name FROM users u JOIN family_links l ON l.parent_id = u.id"
        " WHERE l.learner_id = ? ORDER BY u.name", (learner_id,)).fetchall()


def coach_state_for(parent_id: int) -> fg.CoachState:
    db = get_db()
    days = [r["day"] for r in db.execute("SELECT day FROM parent_checkins WHERE parent_id = ?", (parent_id,))]
    cheers = [r["created_at"] for r in db.execute(
        "SELECT created_at FROM cheers WHERE parent_id = ? ORDER BY created_at", (parent_id,))]
    goals = []
    for (lid,) in db.execute("SELECT DISTINCT learner_id FROM family_goals WHERE parent_id = ?", (parent_id,)):
        goals += goals_for_learner(lid, parent_id)
    return fg.coach_state(days, cheers, goals)


# ----- parent pages ---------------------------------------------------------------------

def _check_in() -> None:
    db = get_db()
    db.execute("INSERT OR IGNORE INTO parent_checkins (parent_id, day) VALUES (?, ?)",
               (g.user["id"], game.today().isoformat()))
    db.commit()


def _my_learner(learner_id: int):
    row = get_db().execute(
        "SELECT u.id, u.name, u.email FROM users u JOIN family_links l ON l.learner_id = u.id"
        " WHERE l.parent_id = ? AND u.id = ? AND u.role = 'learner'", (g.user["id"], learner_id)).fetchone()
    if row is None:
        abort(404)
    return row


def _summary(learner) -> dict:
    attempts = user_attempts(learner["id"])
    state = game.compute(attempts)
    week = state.xp_since(fg.week_start(game.today()))
    goals = [x for x in goals_for_learner(learner["id"], g.user["id"]) if x["status"] in ("active", "reached")]
    unrewarded = [x for x in goals if x["status"] == "reached" and x["reward"] and not x["rewarded"]]
    levels = game.drill_mastery(attempts)
    return {
        "learner": learner, "state": state, "week_xp": week,
        "first_name": game.first_name(learner["name"]),
        "goals": [x for x in goals if x["status"] == "active"][:2],
        "unrewarded": unrewarded,
        "mastered": sum(1 for lv in levels.values() if lv["key"] == "mastered"),
    }


@bp.get("/")
@login_required("parent")
def dashboard():
    _check_in()
    learners = get_db().execute(
        "SELECT u.id, u.name, u.email FROM users u JOIN family_links l ON l.learner_id = u.id"
        " WHERE l.parent_id = ? ORDER BY u.name", (g.user["id"],)).fetchall()
    return render_template(
        "platform/family_dashboard.html",
        kids=[_summary(k) for k in learners],
        coach=coach_state_for(g.user["id"]),
        coach_badges=fg.COACH_BADGES,
        min_password=MIN_PASSWORD,
    )


@bp.post("/learners")
@login_required("parent")
def create_learner():
    """Make a learner account for a child and link it to this parent."""
    name = request.form.get("name", "").strip()
    login = clean_login(request.form.get("username", ""))
    password = request.form.get("password", "")
    problems = []
    if not name or len(name) > 100:
        problems.append("Enter the learner's name (up to 100 characters).")
    problem = login_problem(login)
    if problem:
        problems.append(problem)
    if len(password) < MIN_PASSWORD:
        problems.append(f"The password must be at least {MIN_PASSWORD} characters.")
    if problems:
        for p in problems:
            flash(p)
        return redirect(url_for("family.dashboard")), 303
    db = get_db()
    try:
        cur = db.execute(
            "INSERT INTO users (email, name, password_hash, role, created_at) VALUES (?, ?, ?, 'learner', ?)",
            (login, name, generate_password_hash(password), now()))
    except sqlite3.IntegrityError:
        flash("That username is taken. Try another one.")
        return redirect(url_for("family.dashboard")), 303
    db.execute("INSERT INTO family_links (parent_id, learner_id, created_at) VALUES (?, ?, ?)",
               (g.user["id"], cur.lastrowid, now()))
    db.commit()
    flash(f"Account made for {name}. They sign in with the username {login} and the password you chose.")
    return redirect(url_for("family.learner", learner_id=cur.lastrowid)), 303


@bp.post("/link")
@login_required("parent")
def link():
    code = request.form.get("code", "").strip().upper()
    db = get_db()
    row = db.execute(
        "SELECT c.learner_id, c.created_at, u.name FROM family_codes c JOIN users u ON u.id = c.learner_id"
        " WHERE c.code = ? AND u.role = 'learner'", (code,)).fetchone() if code else None
    if row is None or _expired(row["created_at"]):
        flash("That family code doesn't work. Ask your learner to make a new one on their progress page.")
        return redirect(url_for("family.dashboard")), 303
    db.execute("INSERT OR IGNORE INTO family_links (parent_id, learner_id, created_at) VALUES (?, ?, ?)",
               (g.user["id"], row["learner_id"], now()))
    db.execute("DELETE FROM family_codes WHERE learner_id = ?", (row["learner_id"],))  # one use only
    db.commit()
    flash(f"You're linked to {row['name']}. You can follow their progress now.")
    return redirect(url_for("family.learner", learner_id=row["learner_id"])), 303


@bp.get("/learners/<int:learner_id>")
@login_required("parent")
def learner(learner_id: int):
    kid = _my_learner(learner_id)
    _check_in()
    db = get_db()
    attempts = user_attempts(learner_id)
    summary = _summary(kid)
    recent = db.execute(
        "SELECT drill_id, awarded, available, created_at FROM attempts WHERE user_id = ?"
        " ORDER BY created_at DESC, id DESC LIMIT 10", (learner_id,)).fetchall()
    mistakes: dict[str, int] = {}
    for r in db.execute(
            "SELECT i.codes FROM attempt_items i JOIN attempts a ON a.id = i.attempt_id"
            " WHERE a.user_id = ? AND i.awarded < i.available ORDER BY a.created_at DESC LIMIT 200", (learner_id,)):
        for code in filter(None, r["codes"].split(",")):
            if code not in OK_CODES:
                mistakes[code] = mistakes.get(code, 0) + 1
    week_days = [(game.today() - timedelta(days=i)) for i in range(6, -1, -1)]
    practised = {s.day for s in summary["state"].scored}
    cheers = db.execute(
        "SELECT message, created_at, seen_at FROM cheers WHERE parent_id = ? AND learner_id = ?"
        " ORDER BY created_at DESC, id DESC LIMIT 10", (g.user["id"], learner_id)).fetchall()
    return render_template(
        "platform/family_learner.html",
        kid=kid, s=summary,
        goals=goals_for_learner(learner_id, g.user["id"]),
        topics=game.topic_progress(attempts),
        recent=[{**dict(r), "title": DRILLS[r["drill_id"]].title if r["drill_id"] in DRILLS else r["drill_id"]}
                for r in recent],
        mistakes=sorted(mistakes.items(), key=lambda kv: -kv[1])[:5],
        messages=MESSAGES,
        week=[{"day": d, "on": d in practised} for d in week_days],
        cheers=cheers,
        presets=fg.CHEER_PRESETS,
        goal_kinds=fg.GOAL_KINDS,
        all_badges=game.BADGES,
        min_password=MIN_PASSWORD,
    )


@bp.post("/learners/<int:learner_id>/goals")
@login_required("parent")
def set_goal(learner_id: int):
    _my_learner(learner_id)
    kind = request.form.get("kind", "")
    info = fg.GOAL_INFO.get(kind)
    try:
        target = int(request.form.get("target", ""))
        days = int(request.form.get("days", "7"))
    except ValueError:
        target = days = 0
    reward = " ".join(request.form.get("reward", "").split())[:MAX_REWARD]
    back = redirect(url_for("family.learner", learner_id=learner_id)), 303
    if info is None or not info["min"] <= target <= info["max"]:
        lo, hi = (info["min"], info["max"]) if info else (1, 2000)
        flash(f"Pick a goal and a target from {lo} to {hi}.")
        return back
    if not 1 <= days <= fg.MAX_GOAL_DAYS:
        flash(f"A goal can run for 1 to {fg.MAX_GOAL_DAYS} days.")
        return back
    if kind == "days" and target > days:
        flash("The number of practice days can't be more than the days the goal runs.")
        return back
    active = [x for x in goals_for_learner(learner_id, g.user["id"]) if x["status"] == "active"]
    if len(active) >= fg.MAX_ACTIVE_GOALS:
        flash(f"There are already {fg.MAX_ACTIVE_GOALS} goals running. Let one finish or cancel one first.")
        return back
    start = game.today()
    db = get_db()
    db.execute(
        "INSERT INTO family_goals (parent_id, learner_id, kind, target, reward, starts_on, ends_on, created_at)"
        " VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (g.user["id"], learner_id, kind, target, reward, start.isoformat(),
         (start + timedelta(days=days - 1)).isoformat(), now()))
    db.commit()
    flash("Goal set. It shows on their progress page with a progress bar.")
    return back


def _my_goal(goal_id: int):
    row = get_db().execute("SELECT * FROM family_goals WHERE id = ? AND parent_id = ?",
                           (goal_id, g.user["id"])).fetchone()
    if row is None:
        abort(404)
    return row


@bp.post("/goals/<int:goal_id>/reward")
@login_required("parent")
def reward_given(goal_id: int):
    goal = _my_goal(goal_id)
    progress = fg.goal_progress(goal, user_attempts(goal["learner_id"]))
    if progress["status"] != "reached":
        flash("You can mark the reward once the goal is reached.")
    else:
        db = get_db()
        db.execute("UPDATE family_goals SET reward_given_at = ? WHERE id = ? AND reward_given_at IS NULL",
                   (now(), goal_id))
        db.commit()
        flash("Reward marked as given. Promise kept!")
    return redirect(url_for("family.learner", learner_id=goal["learner_id"])), 303


@bp.post("/goals/<int:goal_id>/cancel")
@login_required("parent")
def cancel_goal(goal_id: int):
    goal = _my_goal(goal_id)
    db = get_db()
    db.execute("UPDATE family_goals SET cancelled_at = ? WHERE id = ? AND cancelled_at IS NULL", (now(), goal_id))
    db.commit()
    flash("Goal cancelled.")
    return redirect(url_for("family.learner", learner_id=goal["learner_id"])), 303


@bp.post("/learners/<int:learner_id>/cheers")
@login_required("parent")
def cheer(learner_id: int):
    kid = _my_learner(learner_id)
    message = " ".join((request.form.get("message") or request.form.get("preset") or "").split())[:fg.MAX_CHEER]
    if not message:
        flash("Pick a cheer or write a short one.")
    else:
        db = get_db()
        db.execute("INSERT INTO cheers (parent_id, learner_id, message, created_at) VALUES (?, ?, ?, ?)",
                   (g.user["id"], learner_id, message, now()))
        db.commit()
        flash(f"Cheer sent. {game.first_name(kid['name'])} will see it next time they open Ledger drills.")
    return redirect(url_for("family.learner", learner_id=learner_id)), 303


@bp.post("/learners/<int:learner_id>/password")
@login_required("parent")
def set_password(learner_id: int):
    """No email here, so a parent resets a forgotten password for a learner linked to them."""
    kid = _my_learner(learner_id)
    password = request.form.get("password", "")
    if len(password) < MIN_PASSWORD:
        flash(f"The new password must be at least {MIN_PASSWORD} characters.")
    else:
        db = get_db()
        db.execute("UPDATE users SET password_hash = ? WHERE id = ?", (generate_password_hash(password), learner_id))
        db.commit()
        flash(f"New password set for {kid['name']}. They sign in as {kid['email']}.")
    return redirect(url_for("family.learner", learner_id=learner_id)), 303


@bp.post("/learners/<int:learner_id>/unlink")
@login_required("parent")
def unlink(learner_id: int):
    kid = _my_learner(learner_id)
    db = get_db()
    db.execute("DELETE FROM family_links WHERE parent_id = ? AND learner_id = ?", (g.user["id"], learner_id))
    db.commit()
    flash(f"You're no longer linked to {kid['name']}. Their account and progress are kept.")
    return redirect(url_for("family.dashboard")), 303

