"""Admin page: approve teachers and reset passwords.

The first teacher who signs up on a copy of the app is its admin. The app runs
offline with no email, so a forgotten password is reset here: the admin gets a
temporary password to hand to the person, who can sign in with it.
"""
from __future__ import annotations

import functools
import secrets

from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for
from werkzeug.security import generate_password_hash

from .db import get_db

bp = Blueprint("admin", __name__, url_prefix="/admin")


def admin_required(view):
    @functools.wraps(view)
    def wrapped(*args, **kwargs):
        if g.user is None:
            return redirect(url_for("auth.signin", next=request.full_path))
        if not g.user["is_admin"]:
            abort(403)
        return view(*args, **kwargs)
    return wrapped


def _user(user_id: int):
    row = get_db().execute("SELECT id, name, email, role, is_admin, approved FROM users WHERE id = ?",
                           (user_id,)).fetchone()
    if row is None:
        abort(404)
    return row


@bp.get("/")
@admin_required
def index():
    db = get_db()
    pending = db.execute("SELECT id, name, email, created_at FROM users "
                         "WHERE approved = 0 ORDER BY created_at").fetchall()
    users = db.execute("SELECT id, name, email, role, is_admin FROM users "
                       "WHERE approved = 1 ORDER BY role DESC, name").fetchall()
    return render_template("platform/admin.html", pending=pending, users=users)


@bp.post("/users/<int:user_id>/approve")
@admin_required
def approve(user_id: int):
    user = _user(user_id)
    db = get_db()
    db.execute("UPDATE users SET approved = 1 WHERE id = ?", (user_id,))
    db.commit()
    flash(f"{user['name']} can now sign in as a teacher.")
    return redirect(url_for("admin.index"))


@bp.post("/users/<int:user_id>/reject")
@admin_required
def reject(user_id: int):
    user = _user(user_id)
    if user["approved"]:
        abort(400)  # only waiting sign-ups are removed here
    db = get_db()
    db.execute("DELETE FROM users WHERE id = ?", (user_id,))
    db.commit()
    flash(f"The sign-up for {user['email']} was removed.")
    return redirect(url_for("admin.index"))


@bp.post("/users/<int:user_id>/reset")
@admin_required
def reset(user_id: int):
    user = _user(user_id)
    temp = secrets.token_urlsafe(8)
    db = get_db()
    db.execute("UPDATE users SET password_hash = ? WHERE id = ?", (generate_password_hash(temp), user_id))
    db.commit()
    flash(f"Temporary password for {user['email']}: {temp}  Give it to them privately.")
    return redirect(url_for("admin.index"))
