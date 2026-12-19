"""Sign-up, sign-in and sign-out, plus the access-control helpers other blueprints use."""
from __future__ import annotations

import functools
import re
import sqlite3

from flask import Blueprint, abort, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from .db import get_db, now

bp = Blueprint("auth", __name__, url_prefix="/account")

ROLES = ("learner", "parent", "teacher")
MIN_PASSWORD = 8
USERNAME = re.compile(r"^[a-z0-9][a-z0-9._-]{2,29}$")


def clean_login(value: str) -> str:
    """Sign-in name: an email address or a username, stored lower-case."""
    return (value or "").strip().lower()


def login_problem(login: str) -> str | None:
    """Learners often have no email, so a username works too. Nothing is ever emailed."""
    if "@" in login:
        if len(login) > 254 or login.startswith("@") or login.endswith("@"):
            return "Enter a valid email address, or a username."
        return None
    if not USERNAME.match(login):
        return ("Choose a username of 3 to 30 letters or numbers (dots, dashes and underscores are fine),"
                " or use an email address.")
    return None


@bp.before_app_request
def load_user() -> None:
    g.user = None
    uid = session.get("user_id")
    if uid is not None:
        g.user = get_db().execute(
            "SELECT id, email, name, role, is_admin, approved FROM users WHERE id = ?", (uid,)
        ).fetchone()
        if g.user is None or not g.user["approved"]:
            g.user = None
            session.clear()


def login_required(role: str | None = None):
    """Redirect anonymous users to sign in; return 403 if the role does not match."""
    def decorator(view):
        @functools.wraps(view)
        def wrapped(*args, **kwargs):
            if g.user is None:
                return redirect(url_for("auth.signin", next=request.full_path))
            if role and g.user["role"] != role:
                abort(403)
            return view(*args, **kwargs)
        return wrapped
    return decorator


def _safe_next(target: str | None) -> str:
    # Only allow local paths, never another host.
    if target and target.startswith("/") and not target.startswith("//") and "\\" not in target:
        return target
    return url_for("main.index")


def _home_for(role: str) -> str:
    if role == "teacher":
        return url_for("teacher.dashboard")
    if role == "parent":
        return url_for("family.dashboard")
    return url_for("learner.dashboard")


@bp.route("/signup", methods=["GET", "POST"])
def signup():
    errors: list[str] = []
    form = request.form
    if request.method == "POST":
        name = form.get("name", "").strip()
        email = clean_login(form.get("email", ""))
        password = form.get("password", "")
        role = form.get("role", "learner")
        if not name or len(name) > 100:
            errors.append("Enter your name (up to 100 characters).")
        problem = login_problem(email)
        if problem:
            errors.append(problem)
        if len(password) < MIN_PASSWORD:
            errors.append(f"Password must be at least {MIN_PASSWORD} characters.")
        if role not in ROLES:
            errors.append("Choose learner, parent or teacher.")
        if not errors:
            db = get_db()
            # The first teacher or parent runs this copy of the app (its admin); later teachers
            # wait for the admin's approval. Parents see only learners who link to them, so
            # they need no approval.
            first_teacher = role in ("teacher", "parent") and not db.execute(
                "SELECT 1 FROM users WHERE is_admin = 1").fetchone()
            approved = role != "teacher" or first_teacher
            try:
                cur = db.execute(
                    "INSERT INTO users (email, name, password_hash, role, created_at, is_admin, approved)"
                    " VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (email, name, generate_password_hash(password), role, now(),
                     int(first_teacher), int(approved)),
                )
                db.commit()
            except sqlite3.IntegrityError:
                errors.append("An account with that email or username already exists. Sign in instead.")
            else:
                if not approved:
                    flash("Your teacher account is waiting for the admin to approve it.")
                    return redirect(url_for("auth.signin"))
                if first_teacher:
                    flash("You are the admin of this copy: you approve teachers and can reset passwords.")
                session.clear()
                session["user_id"] = cur.lastrowid
                return redirect(_home_for(role))
    return render_template("platform/signup.html", errors=errors, form=form), (400 if errors else 200)


@bp.route("/signin", methods=["GET", "POST"])
def signin():
    error = None
    if request.method == "POST":
        email = clean_login(request.form.get("email", ""))
        row = get_db().execute(
            "SELECT id, password_hash, role, approved FROM users WHERE email = ?", (email,)
        ).fetchone()
        if row is None or not check_password_hash(row["password_hash"], request.form.get("password", "")):
            error = "Email, username or password is incorrect."
        elif not row["approved"]:
            error = "Your teacher account is waiting for the admin to approve it."
        else:
            session.clear()
            session["user_id"] = row["id"]
            nxt = request.args.get("next")
            return redirect(_safe_next(nxt) if nxt else _home_for(row["role"]))
    return render_template("platform/signin.html", error=error, email=request.form.get("email", "")), (
        401 if error else 200
    )


@bp.post("/signout")
def signout():
    session.clear()
    flash("You have signed out.")
    return redirect(url_for("main.index"))
