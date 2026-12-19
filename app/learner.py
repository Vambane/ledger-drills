"""Learner side: saving attempts, the dashboard, joining classes, and flagging a marked item.

The dashboard also shows points, level, streak, badges, topic progress and, where a
teacher has switched it on, a class leaderboard (see app/game.py). None of it changes a mark.
"""
from __future__ import annotations

from collections import defaultdict
from datetime import timedelta

from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from ledgerdrills.drills import DRILLS
from ledgerdrills.marking import CORRECT, MESSAGES, OWN_FIGURE

from . import game
from .auth import login_required
from .db import get_db, now

bp = Blueprint("learner", __name__, url_prefix="/me")

OK_CODES = {CORRECT, OWN_FIGURE}
MAX_COMMENT = 1000


def record_attempt(question, result) -> int | None:
    """Save a marked attempt for a signed-in learner. Anonymous and teacher attempts are not saved."""
    user = g.get("user")
    if user is None or user["role"] != "learner":
        return None
    db = get_db()
    cur = db.execute(
        "INSERT INTO attempts (user_id, drill_id, seed, awarded, available, created_at) VALUES (?, ?, ?, ?, ?, ?)",
        (user["id"], question.drill_id, question.seed, result.awarded, result.available, now()),
    )
    attempt_id = cur.lastrowid
    seen: set[str] = set()
    for item in result.items:
        if item.key in seen:  # keys should be unique; keep the first if a drill repeats one
            continue
        seen.add(item.key)
        db.execute(
            "INSERT INTO attempt_items (attempt_id, item_key, label, awarded, available, codes)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            (attempt_id, item.key, item.label, item.awarded, item.available, ",".join(item.codes)),
        )
    db.commit()
    return attempt_id


def user_attempts(user_id: int) -> list:
    return get_db().execute(
        "SELECT drill_id, awarded, available, created_at FROM attempts WHERE user_id = ? ORDER BY created_at, id",
        (user_id,),
    ).fetchall()


def game_state(user_id: int) -> game.GameState:
    return game.compute(user_attempts(user_id))


def leaderboards(user_id: int) -> list[dict]:
    """This week's points for each of the learner's classes whose teacher switched the leaderboard on."""
    db = get_db()
    since = game.today() - timedelta(days=6)
    boards = []
    for c in db.execute(
        "SELECT c.id, c.name FROM classes c JOIN memberships m ON m.class_id = c.id"
        " WHERE m.user_id = ? AND c.leaderboard = 1 ORDER BY c.name",
        (user_id,),
    ):
        rows = []
        for member in db.execute(
            "SELECT u.id, u.name FROM users u JOIN memberships m ON m.user_id = u.id WHERE m.class_id = ?", (c["id"],)
        ):
            xp = game_state(member["id"]).xp_since(since)
            rows.append({"name": game.first_name(member["name"]), "xp": xp, "me": member["id"] == user_id})
        rows.sort(key=lambda r: (-r["xp"], r["name"]))
        for i, r in enumerate(rows, 1):
            r["rank"] = i
        top = rows[:10]
        mine = next((r for r in rows if r["me"]), None)
        if mine and mine not in top:
            top.append(mine)
        boards.append({"name": c["name"], "rows": top})
    return boards


def class_scope(class_id: int) -> dict[str, set[str]]:
    scope: dict[str, set[str]] = {"grade": set(), "paper": set(), "topic": set()}
    for row in get_db().execute("SELECT kind, value FROM class_scope WHERE class_id = ?", (class_id,)):
        scope[row["kind"]].add(row["value"])
    return scope


def in_scope(drill, scope: dict[str, set[str]]) -> bool:
    """An empty dimension means no restriction on it. A class with no scope at all scopes nothing."""
    if not any(scope.values()):
        return False
    return (
        (not scope["grade"] or str(drill.grade) in scope["grade"])
        and (not scope["paper"] or str(drill.paper) in scope["paper"])
        and (not scope["topic"] or drill.topic in scope["topic"])
    )


def scoped_drills(user_id: int) -> list:
    rows = get_db().execute("SELECT class_id FROM memberships WHERE user_id = ?", (user_id,)).fetchall()
    scopes = [class_scope(r["class_id"]) for r in rows]
    found = [d for d in DRILLS.values() if any(in_scope(d, s) for s in scopes)]
    return sorted(found, key=lambda d: (d.grade, d.paper, d.topic, d.title))


@bp.app_context_processor
def _platform_context():
    user = g.get("user")
    is_learner = user is not None and user["role"] == "learner"
    scoped = scoped_drills(user["id"]) if is_learner else []
    new_cheers = get_db().execute(
        "SELECT COUNT(*) FROM cheers WHERE learner_id = ? AND seen_at IS NULL", (user["id"],)
    ).fetchone()[0] if is_learner else 0
    return {"current_user": user, "scoped_drills": scoped, "game": game_state(user["id"]) if is_learner else None,
            "new_cheers": new_cheers}


def _title(drill_id: str) -> str:
    d = DRILLS.get(drill_id)
    return d.title if d else drill_id


@bp.get("/")
@login_required("learner")
def dashboard():
    db = get_db()
    uid = g.user["id"]
    attempts = db.execute(
        "SELECT id, drill_id, seed, awarded, available, created_at FROM attempts WHERE user_id = ?"
        " ORDER BY created_at DESC, id DESC",
        (uid,),
    ).fetchall()

    progress: dict[tuple, dict] = {}
    for a in attempts:
        d = DRILLS.get(a["drill_id"])
        key = (d.grade, d.topic) if d else (0, "Retired drills")
        p = progress.setdefault(key, {"grade": key[0], "topic": key[1], "attempts": 0, "awarded": 0, "available": 0})
        p["attempts"] += 1
        p["awarded"] += a["awarded"]
        p["available"] += a["available"]
    for p in progress.values():
        p["percent"] = round(100 * p["awarded"] / p["available"]) if p["available"] else 0

    mistakes: dict[str, list] = defaultdict(list)
    rows = db.execute(
        "SELECT i.label, i.codes, i.awarded, i.available, a.drill_id, a.created_at FROM attempt_items i"
        " JOIN attempts a ON a.id = i.attempt_id WHERE a.user_id = ? AND i.awarded < i.available"
        " ORDER BY a.created_at DESC, i.id LIMIT 200",
        (uid,),
    ).fetchall()
    for r in rows:
        for code in filter(None, r["codes"].split(",")):
            if code not in OK_CODES:
                mistakes[code].append({**dict(r), "title": _title(r["drill_id"]), "retry": r["drill_id"] in DRILLS})

    classes = db.execute(
        "SELECT c.id, c.name FROM classes c JOIN memberships m ON m.class_id = c.id WHERE m.user_id = ? ORDER BY c.name",
        (uid,),
    ).fetchall()
    assignments = db.execute(
        "SELECT s.drill_id, s.due_date, c.name AS class_name,"
        " (SELECT MAX(awarded * 1.0 / NULLIF(available, 0)) FROM attempts a"
        "   WHERE a.user_id = ? AND a.drill_id = s.drill_id AND a.created_at >= s.created_at) AS best"
        " FROM assignments s JOIN memberships m ON m.class_id = s.class_id JOIN classes c ON c.id = s.class_id"
        " WHERE m.user_id = ? ORDER BY s.due_date, s.id",
        (uid, uid),
    ).fetchall()
    my_disputes = db.execute(
        "SELECT d.status, d.teacher_note, i.label, a.drill_id FROM disputes d"
        " JOIN attempt_items i ON i.id = d.attempt_item_id JOIN attempts a ON a.id = i.attempt_id"
        " WHERE d.user_id = ? ORDER BY d.created_at DESC, d.id DESC LIMIT 20",
        (uid,),
    ).fetchall()
    return render_template(
        "platform/learner_dashboard.html",
        my_disputes=[{**dict(d), "title": _title(d["drill_id"])} for d in my_disputes],
        progress=sorted(progress.values(), key=lambda p: (p["grade"], p["topic"])),
        recent=[{**dict(a), "title": _title(a["drill_id"])} for a in attempts[:10]],
        mistakes=sorted(mistakes.items(), key=lambda kv: -len(kv[1])),
        messages=MESSAGES,
        classes=classes,
        assignments=[{**dict(s), "title": _title(s["drill_id"]), "live": s["drill_id"] in DRILLS} for s in assignments],
        today=now()[:10],
        state=game_state(uid),
        all_badges=game.BADGES,
        topics=game.topic_progress(user_attempts(uid)),
        boards=leaderboards(uid),
        **_family_context(uid),
    )


def _family_context(uid: int) -> dict:
    """Goals and cheers from a linked parent, and the family code for linking one."""
    from . import family, family_game
    db = get_db()
    goals = [x for x in family.goals_for_learner(uid) if x["status"] != "cancelled"]
    cheers = db.execute(
        "SELECT c.id, c.message, c.created_at, c.seen_at, u.name AS parent_name FROM cheers c"
        " JOIN users u ON u.id = c.parent_id WHERE c.learner_id = ?"
        " ORDER BY c.seen_at IS NOT NULL, c.created_at DESC, c.id DESC LIMIT 8", (uid,)).fetchall()
    received = db.execute("SELECT COUNT(*) FROM cheers WHERE learner_id = ?", (uid,)).fetchone()[0]
    parents = family.parents_of(uid)
    return {
        "family_goals": [x for x in goals if x["status"] == "active"]
                        + [x for x in goals if x["status"] == "reached"][:3],
        "cheers": cheers,
        "parents": parents,
        "family_code": family.live_family_code(uid),
        "family_badges": family_game.LEARNER_FAMILY_BADGES,
        "family_badge_keys": family_game.learner_family_badges(received, goals),
        "first_name": game.first_name,
    }


@bp.post("/family-code")
@login_required("learner")
def family_code():
    from . import family
    code = family.new_family_code(g.user["id"])
    flash(f"Your family code is {code}. Give it to your parent to enter on their page. It works once, for a day.")
    return redirect(url_for("learner.dashboard", _anchor="family")), 303


@bp.post("/cheers/<int:cheer_id>/seen")
@login_required("learner")
def cheer_seen(cheer_id: int):
    db = get_db()
    cur = db.execute("UPDATE cheers SET seen_at = ? WHERE id = ? AND learner_id = ? AND seen_at IS NULL",
                     (now(), cheer_id, g.user["id"]))
    db.commit()
    if cur.rowcount:
        flash("Your parent will see that you read it.")
    return redirect(url_for("learner.dashboard", _anchor="family")), 303


@bp.post("/join")
@login_required("learner")
def join():
    code = request.form.get("code", "").strip().upper()
    db = get_db()
    row = db.execute("SELECT id, name FROM classes WHERE join_code = ?", (code,)).fetchone()
    if row is None:
        flash("No class has that join code. Check it with your teacher.")
        return redirect(url_for("learner.dashboard")), 303
    db.execute(
        "INSERT OR IGNORE INTO memberships (class_id, user_id, joined_at) VALUES (?, ?, ?)",
        (row["id"], g.user["id"], now()),
    )
    db.commit()
    flash(f"You joined {row['name']}.")
    return redirect(url_for("learner.dashboard")), 303


@bp.post("/attempts/<int:attempt_id>/dispute")
@login_required("learner")
def dispute(attempt_id: int):
    db = get_db()
    item = db.execute(
        "SELECT i.id FROM attempt_items i JOIN attempts a ON a.id = i.attempt_id"
        " WHERE a.id = ? AND a.user_id = ? AND i.item_key = ?",
        (attempt_id, g.user["id"], request.form.get("item_key", "")),
    ).fetchone()
    if item is None:
        abort(404)
    comment = request.form.get("comment", "").strip()[:MAX_COMMENT]
    if not comment:
        flash("Say why you think the mark is wrong.")
        return redirect(url_for("learner.dashboard")), 303
    db.execute(
        "INSERT INTO disputes (attempt_item_id, user_id, comment, created_at) VALUES (?, ?, ?, ?)",
        (item["id"], g.user["id"], comment, now()),
    )
    db.commit()
    flash("Thanks. Your teacher will look at this mark.")
    return redirect(url_for("learner.dashboard")), 303
