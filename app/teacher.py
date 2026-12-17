"""Teacher side: classes, join codes, assignments, results, CSV export, exam scope, disputes."""
from __future__ import annotations

import csv
import io
import secrets
from datetime import date

from flask import Blueprint, Response, abort, flash, g, redirect, render_template, request, url_for

from ledgerdrills.drills import DRILLS

from .auth import login_required
from .db import get_db, now
from .learner import class_scope

bp = Blueprint("teacher", __name__, url_prefix="/teach")

CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # no 0/O or 1/I
CODE_LENGTH = 8


def _new_code() -> str:
    db = get_db()
    while True:
        code = "".join(secrets.choice(CODE_ALPHABET) for _ in range(CODE_LENGTH))
        if db.execute("SELECT 1 FROM classes WHERE join_code = ?", (code,)).fetchone() is None:
            return code


def _own_class(class_id: int):
    row = get_db().execute(
        "SELECT id, name, join_code, leaderboard FROM classes WHERE id = ? AND teacher_id = ?", (class_id, g.user["id"])
    ).fetchone()
    if row is None:
        abort(404)
    return row


def _title(drill_id: str) -> str:
    d = DRILLS.get(drill_id)
    return d.title if d else drill_id


def _results(class_id: int) -> list[dict]:
    """One row per learner and drill (assigned or attempted)."""
    db = get_db()
    learners = db.execute(
        "SELECT u.id, u.name, u.email FROM users u JOIN memberships m ON m.user_id = u.id"
        " WHERE m.class_id = ? ORDER BY u.name, u.email",
        (class_id,),
    ).fetchall()
    assigned = {
        r["drill_id"]: r["due_date"]
        for r in db.execute(
            "SELECT drill_id, MAX(due_date) AS due_date FROM assignments WHERE class_id = ? GROUP BY drill_id",
            (class_id,),
        )
    }
    rows = []
    for learner in learners:
        stats = {
            r["drill_id"]: r
            for r in db.execute(
                "SELECT drill_id, COUNT(*) AS n, MAX(created_at) AS last_at,"
                " MAX(awarded * 1.0 / NULLIF(available, 0)) AS best FROM attempts WHERE user_id = ? GROUP BY drill_id",
                (learner["id"],),
            )
        }
        for drill_id in sorted(set(assigned) | set(stats), key=_title):
            s = stats.get(drill_id)
            rows.append({
                "learner": learner["name"], "email": learner["email"], "drill_id": drill_id,
                "drill": _title(drill_id), "due": assigned.get(drill_id, ""),
                "attempts": s["n"] if s else 0,
                "best_percent": round(100 * s["best"]) if s and s["best"] is not None else None,
                "last_at": s["last_at"] if s else "",
            })
    return rows


@bp.get("/")
@login_required("teacher")
def dashboard():
    db = get_db()
    classes = db.execute(
        "SELECT c.id, c.name, c.join_code, (SELECT COUNT(*) FROM memberships m WHERE m.class_id = c.id) AS size"
        " FROM classes c WHERE c.teacher_id = ? ORDER BY c.name",
        (g.user["id"],),
    ).fetchall()
    open_disputes = db.execute(
        "SELECT COUNT(DISTINCT d.id) FROM disputes d JOIN memberships m ON m.user_id = d.user_id"
        " JOIN classes c ON c.id = m.class_id WHERE c.teacher_id = ? AND d.status = 'open'",
        (g.user["id"],),
    ).fetchone()[0]
    return render_template("platform/teacher_dashboard.html", classes=classes, open_disputes=open_disputes)


@bp.post("/classes")
@login_required("teacher")
def create_class():
    name = request.form.get("name", "").strip()
    if not name or len(name) > 100:
        flash("Give the class a name (up to 100 characters).")
        return redirect(url_for("teacher.dashboard")), 303
    db = get_db()
    cur = db.execute(
        "INSERT INTO classes (name, teacher_id, join_code, created_at) VALUES (?, ?, ?, ?)",
        (name, g.user["id"], _new_code(), now()),
    )
    db.commit()
    return redirect(url_for("teacher.class_detail", class_id=cur.lastrowid)), 303


@bp.get("/classes/<int:class_id>")
@login_required("teacher")
def class_detail(class_id: int):
    cls = _own_class(class_id)
    db = get_db()
    assignments = db.execute(
        "SELECT id, drill_id, due_date FROM assignments WHERE class_id = ? ORDER BY due_date, id", (class_id,)
    ).fetchall()
    drills = sorted(DRILLS.values(), key=lambda d: (d.grade, d.paper, d.topic, d.title))
    return render_template(
        "platform/class_detail.html",
        cls=cls,
        size=db.execute("SELECT COUNT(*) FROM memberships WHERE class_id = ?", (class_id,)).fetchone()[0],
        assignments=[{**dict(a), "title": _title(a["drill_id"])} for a in assignments],
        results=_results(class_id),
        drills=drills,
        topics=sorted({d.topic for d in drills}),
        scope=class_scope(class_id),
        today=date.today().isoformat(),
    )


@bp.post("/classes/<int:class_id>/assignments")
@login_required("teacher")
def assign(class_id: int):
    _own_class(class_id)
    drill_id = request.form.get("drill_id", "")
    due = request.form.get("due_date", "")
    try:
        date.fromisoformat(due)
    except ValueError:
        due = ""
    if drill_id not in DRILLS or not due:
        flash("Pick a drill and a valid due date.")
    else:
        db = get_db()
        db.execute(
            "INSERT INTO assignments (class_id, drill_id, due_date, created_at) VALUES (?, ?, ?, ?)",
            (class_id, drill_id, due, now()),
        )
        db.commit()
        flash(f"Assigned {_title(drill_id)}, due {due}.")
    return redirect(url_for("teacher.class_detail", class_id=class_id)), 303


@bp.post("/classes/<int:class_id>/scope")
@login_required("teacher")
def set_scope(class_id: int):
    _own_class(class_id)
    allowed = {
        "grade": {"10", "11", "12"},
        "paper": {"1", "2"},
        "topic": {d.topic for d in DRILLS.values()},
    }
    db = get_db()
    db.execute("DELETE FROM class_scope WHERE class_id = ?", (class_id,))
    for kind, ok in allowed.items():
        for value in set(request.form.getlist(kind)) & ok:
            db.execute("INSERT INTO class_scope (class_id, kind, value) VALUES (?, ?, ?)", (class_id, kind, value))
    db.commit()
    flash("Exam scope saved.")
    return redirect(url_for("teacher.class_detail", class_id=class_id)), 303


@bp.post("/classes/<int:class_id>/leaderboard")
@login_required("teacher")
def set_leaderboard(class_id: int):
    """Switch the class leaderboard on or off. It is off until a teacher turns it on."""
    _own_class(class_id)
    on = 1 if request.form.get("leaderboard") == "on" else 0
    db = get_db()
    db.execute("UPDATE classes SET leaderboard = ? WHERE id = ?", (on, class_id))
    db.commit()
    flash("Class leaderboard switched on. Learners see first names and this week's points."
          if on else "Class leaderboard switched off.")
    return redirect(url_for("teacher.class_detail", class_id=class_id)), 303


def _csv_cell(value) -> str:
    # Stop spreadsheet apps treating names as formulas.
    text = "" if value is None else str(value)
    return "'" + text if text[:1] in ("=", "+", "-", "@", "\t", "\r") else text


@bp.get("/classes/<int:class_id>/results.csv")
@login_required("teacher")
def results_csv(class_id: int):
    cls = _own_class(class_id)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["learner", "email", "drill_id", "drill", "due_date", "attempts", "best_percent", "last_attempt"])
    for r in _results(class_id):
        writer.writerow([_csv_cell(v) for v in (
            r["learner"], r["email"], r["drill_id"], r["drill"], r["due"], r["attempts"],
            "" if r["best_percent"] is None else r["best_percent"], r["last_at"],
        )])
    safe = "".join(ch if ch.isalnum() else "-" for ch in cls["name"]).strip("-") or "class"
    return Response(
        buf.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{safe}-results.csv"'},
    )


@bp.get("/disputes")
@login_required("teacher")
def disputes():
    status = "resolved" if request.args.get("status") == "resolved" else "open"
    rows = get_db().execute(
        "SELECT DISTINCT d.id, d.comment, d.status, d.teacher_note, d.created_at, d.resolved_at,"
        " u.name AS learner, i.label, i.codes, i.awarded, i.available, a.drill_id, a.seed"
        " FROM disputes d JOIN users u ON u.id = d.user_id"
        " JOIN attempt_items i ON i.id = d.attempt_item_id JOIN attempts a ON a.id = i.attempt_id"
        " JOIN memberships m ON m.user_id = d.user_id JOIN classes c ON c.id = m.class_id"
        " WHERE c.teacher_id = ? AND d.status = ? ORDER BY d.created_at, d.id",
        (g.user["id"], status),
    ).fetchall()
    return render_template(
        "platform/disputes.html", disputes=[{**dict(r), "title": _title(r["drill_id"])} for r in rows], status=status
    )


@bp.post("/disputes/<int:dispute_id>/resolve")
@login_required("teacher")
def resolve(dispute_id: int):
    db = get_db()
    row = db.execute(
        "SELECT d.id FROM disputes d JOIN memberships m ON m.user_id = d.user_id"
        " JOIN classes c ON c.id = m.class_id WHERE d.id = ? AND c.teacher_id = ?",
        (dispute_id, g.user["id"]),
    ).fetchone()
    if row is None:
        abort(404)
    db.execute(
        "UPDATE disputes SET status = 'resolved', teacher_note = ?, resolved_at = ? WHERE id = ?",
        (request.form.get("note", "").strip()[:1000], now(), dispute_id),
    )
    db.commit()
    flash("Marked as resolved.")
    return redirect(url_for("teacher.disputes")), 303
