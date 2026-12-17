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
    role TEXT NOT NULL CHECK (role IN ('learner', 'teacher')),
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS classes (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    teacher_id INTEGER NOT NULL REFERENCES users(id),
    join_code TEXT NOT NULL UNIQUE,
    created_at TEXT NOT NULL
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
"""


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
    conn.close()
    app.teardown_appcontext(_close_db)
