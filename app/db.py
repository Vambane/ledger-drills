"""SQLite persistence (standard library only).

The database path comes from config or the DATABASE_PATH environment variable,
defaulting to instance/ledger.db. The schema is created on startup.
"""
from __future__ import annotations

import os
import sqlite3
import tempfile
from datetime import datetime, timezone

from flask import Flask, current_app, g

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    email TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('learner', 'teacher', 'parent')),
    created_at TEXT NOT NULL,
    is_admin INTEGER NOT NULL DEFAULT 0,
    approved INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE IF NOT EXISTS classes (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    teacher_id INTEGER NOT NULL REFERENCES users(id),
    join_code TEXT NOT NULL UNIQUE,
    created_at TEXT NOT NULL,
    leaderboard INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS memberships (
    class_id INTEGER NOT NULL REFERENCES classes(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES users(id),
    joined_at TEXT NOT NULL,
    PRIMARY KEY (class_id, user_id)
);
CREATE TABLE IF NOT EXISTS attempts (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    drill_id TEXT NOT NULL,
    seed INTEGER NOT NULL,
    awarded INTEGER NOT NULL,
    available INTEGER NOT NULL,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS ix_attempts_user ON attempts(user_id, created_at);
CREATE TABLE IF NOT EXISTS attempt_items (
    id INTEGER PRIMARY KEY,
    attempt_id INTEGER NOT NULL REFERENCES attempts(id) ON DELETE CASCADE,
    item_key TEXT NOT NULL,
    label TEXT NOT NULL,
    awarded INTEGER NOT NULL,
    available INTEGER NOT NULL,
    codes TEXT NOT NULL,            -- comma-separated marking codes
    UNIQUE (attempt_id, item_key)
);
CREATE TABLE IF NOT EXISTS assignments (
    id INTEGER PRIMARY KEY,
    class_id INTEGER NOT NULL REFERENCES classes(id) ON DELETE CASCADE,
    drill_id TEXT NOT NULL,
    due_date TEXT NOT NULL,         -- YYYY-MM-DD
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS disputes (
    id INTEGER PRIMARY KEY,
    attempt_item_id INTEGER NOT NULL REFERENCES attempt_items(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES users(id),
    comment TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'resolved')),
    teacher_note TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    resolved_at TEXT
);
CREATE TABLE IF NOT EXISTS class_scope (
    class_id INTEGER NOT NULL REFERENCES classes(id) ON DELETE CASCADE,
    kind TEXT NOT NULL CHECK (kind IN ('grade', 'paper', 'topic')),
    value TEXT NOT NULL,
    PRIMARY KEY (class_id, kind, value)
);
CREATE TABLE IF NOT EXISTS family_links (
    parent_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    learner_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at TEXT NOT NULL,
    PRIMARY KEY (parent_id, learner_id)
);
CREATE TABLE IF NOT EXISTS family_codes (
    learner_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    code TEXT NOT NULL UNIQUE,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS family_goals (
    id INTEGER PRIMARY KEY,
    parent_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    learner_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    kind TEXT NOT NULL CHECK (kind IN ('points', 'days', 'drills', 'full_marks')),
    target INTEGER NOT NULL,
    reward TEXT NOT NULL DEFAULT '',
    starts_on TEXT NOT NULL,        -- YYYY-MM-DD, local day
    ends_on TEXT NOT NULL,          -- YYYY-MM-DD, local day, inclusive
    created_at TEXT NOT NULL,
    reward_given_at TEXT,
    cancelled_at TEXT
);
CREATE TABLE IF NOT EXISTS cheers (
    id INTEGER PRIMARY KEY,
    parent_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    learner_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    message TEXT NOT NULL,
    created_at TEXT NOT NULL,
    seen_at TEXT
);
CREATE TABLE IF NOT EXISTS parent_checkins (
    parent_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    day TEXT NOT NULL,              -- YYYY-MM-DD, local day
    PRIMARY KEY (parent_id, day)
);
"""

USERS_TABLE = """
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    email TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('learner', 'teacher', 'parent')),
    created_at TEXT NOT NULL,
    is_admin INTEGER NOT NULL DEFAULT 0,
    approved INTEGER NOT NULL DEFAULT 1
)"""


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _connect(path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        g.db = _connect(current_app.config["DATABASE_PATH"])
    return g.db


def _close_db(_exc=None) -> None:
    db = g.pop("db", None)
    if db is not None:
        db.close()


def _upgrade(conn: sqlite3.Connection) -> None:
    """Add columns to a database made before they existed.

    The admin columns came first. On such a database the earliest teacher becomes
    the admin, so it stays usable. The class leaderboard switch came later and
    starts off.
    """
    cols = {row[1] for row in conn.execute("PRAGMA table_info(users)")}
    if "is_admin" not in cols:
        conn.execute("ALTER TABLE users ADD COLUMN is_admin INTEGER NOT NULL DEFAULT 0")
    if "approved" not in cols:
        conn.execute("ALTER TABLE users ADD COLUMN approved INTEGER NOT NULL DEFAULT 1")
    class_cols = {row[1] for row in conn.execute("PRAGMA table_info(classes)")}
    if "leaderboard" not in class_cols:
        conn.execute("ALTER TABLE classes ADD COLUMN leaderboard INTEGER NOT NULL DEFAULT 0")
    _allow_parent_role(conn)
    if not conn.execute("SELECT 1 FROM users WHERE is_admin = 1").fetchone():
        conn.execute("UPDATE users SET is_admin = 1, approved = 1 WHERE id = "
                     "(SELECT id FROM users WHERE role = 'teacher' ORDER BY id LIMIT 1)")
    conn.commit()


def _allow_parent_role(conn: sqlite3.Connection) -> None:
    """Older databases only allow the learner and teacher roles. SQLite cannot change a
    CHECK in place, so the users table is rebuilt with the same rows and ids."""
    sql = conn.execute("SELECT sql FROM sqlite_master WHERE type = 'table' AND name = 'users'").fetchone()[0]
    if "'parent'" in sql or "CHECK" not in sql.upper():
        return
    conn.commit()
    conn.execute("PRAGMA foreign_keys = OFF")
    try:
        conn.execute("BEGIN")
        conn.execute(USERS_TABLE.replace("CREATE TABLE users", "CREATE TABLE users_new"))
        conn.execute("INSERT INTO users_new (id, email, name, password_hash, role, created_at, is_admin, approved)"
                     " SELECT id, email, name, password_hash, role, created_at, is_admin, approved FROM users")
        conn.execute("DROP TABLE users")
        conn.execute("ALTER TABLE users_new RENAME TO users")
        conn.execute("COMMIT")
    except Exception:
        conn.execute("ROLLBACK")
        raise
    finally:
        conn.execute("PRAGMA foreign_keys = ON")


def init_app(app: Flask) -> None:
    path = app.config.get("DATABASE_PATH") or os.environ.get("DATABASE_PATH")
    if not path and app.config.get("TESTING"):
        fd, path = tempfile.mkstemp(prefix="ledger-test-", suffix=".db")
        os.close(fd)
    path = path or os.path.join(app.instance_path, "ledger.db")
    app.config["DATABASE_PATH"] = path
    folder = os.path.dirname(os.path.abspath(path))
    os.makedirs(folder, exist_ok=True)
    with _connect(path) as conn:
        conn.executescript(SCHEMA)
        _upgrade(conn)
    conn.close()
    app.teardown_appcontext(_close_db)
