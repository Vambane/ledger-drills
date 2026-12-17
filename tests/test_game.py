"""Points, levels, streaks, badges, topic progress and the class leaderboard.

The key promise: none of this changes a mark.
"""
from __future__ import annotations

from datetime import date

import pytest

from app import game
from ledgerdrills import drills as drills_pkg
from tests.test_platform import FakeDrill, OtherDrill, query, signout, signup


def att(drill_id, awarded, available, when):
    return {"drill_id": drill_id, "awarded": awarded, "available": available, "created_at": when}


@pytest.fixture
def app(monkeypatch, tmp_path):
    monkeypatch.setitem(drills_pkg.DRILLS, FakeDrill.id, FakeDrill())
    monkeypatch.setitem(drills_pkg.DRILLS, OtherDrill.id, OtherDrill())
    from app import create_app
    return create_app({
        "TESTING": True, "WTF_CSRF_ENABLED": False, "SECRET_KEY": "test",
        "DATABASE_PATH": str(tmp_path / "test.db"),
    })


# --- rules ---------------------------------------------------------------------

def test_points_reward_practice_marks_full_marks_and_improvement():
    s = game.compute([
        att("d1", 2, 5, "2026-12-01T08:00:00+00:00"),   # 5 practice + 2 marks
        att("d1", 4, 5, "2026-12-01T09:00:00+00:00"),   # 5 + 4 + 5 improved
        att("d1", 5, 5, "2026-12-01T10:00:00+00:00"),   # 5 + 5 + 10 full + 5 improved
        att("d1", 5, 5, "2026-12-01T11:00:00+00:00"),   # 5 + 5 + 10 full, no improvement past 100%
    ], now=date(2026, 12, 1))
    assert [x.xp for x in s.scored] == [7, 14, 25, 20]
    assert s.xp == 66


def test_daily_cap_stops_point_farming():
    rows = [att("d1", 1, 1, f"2026-12-01T08:{i:02d}:00+00:00") for i in range(game.DAILY_CAP + 5)]
    s = game.compute(rows, now=date(2026, 12, 1))
    assert sum(1 for x in s.scored if x.xp) == game.DAILY_CAP
    assert s.attempts == game.DAILY_CAP + 5


def test_levels():
    assert game.level_for(0) == 1
    assert game.level_for(49) == 1
    assert game.level_for(50) == 2
    assert game.level_for(150) == 3
    assert game.level_floor(3) == 150 and game.level_floor(4) == 300
    assert game.level_title(1) == "Trainee bookkeeper"
    assert game.level_title(99) == game.LEVEL_TITLES[-1]


def test_streak_counts_local_days_and_survives_until_tomorrow():
    rows = [
        att("d1", 1, 2, "2026-12-03T21:30:00+00:00"),  # 23:30 on 3 Dec in South Africa
        att("d1", 1, 2, "2026-12-04T22:30:00+00:00"),  # 00:30 on 5 Dec in South Africa
        att("d1", 1, 2, "2026-12-06T07:00:00+00:00"),
    ]
    s = game.compute(rows, now=date(2026, 12, 6))
    assert s.streak == 2 and s.best_streak == 2 and s.practised_today
    s = game.compute(rows, now=date(2026, 12, 7))
    assert s.streak == 2 and not s.practised_today
    assert game.compute(rows, now=date(2026, 12, 8)).streak == 0


def test_badges():
    rows = [att("d1", 1, 4, "2026-12-01T08:00:00+00:00"), att("d1", 4, 4, "2026-12-02T08:00:00+00:00"),
            att("d1", 2, 4, "2026-12-03T08:00:00+00:00")]
    keys = game.compute(rows, now=date(2026, 12, 3)).badge_keys
    assert {"first_drill", "full_marks", "comeback", "streak_3"} <= keys
    assert "ten_drills" not in keys and "streak_7" not in keys


def test_topic_and_term_badges_and_topic_progress(app):
    with app.app_context():
        ids = [d.id for d in drills_pkg.DRILLS.values() if (d.grade, d.topic) == (FakeDrill.grade, FakeDrill.topic)]
        rows = [att(i, 1, 2, "2026-12-01T08:00:00+00:00") for i in ids]
        assert "topic_done" in game.compute(rows, now=date(2026, 12, 1)).badge_keys
        grade11 = next(g for g in game.topic_progress(rows) if g["grade"] == 11)
        fake = next(t for t in grade11["topics"] if t["topic"] == FakeDrill.topic)
        assert fake["tried"] == fake["total"] and fake["percent"] == 100 and fake["best"] == 50 and fake["next"] is None


def test_encouragement_never_scolds():
    assert game.encouragement(5, 5).startswith("Full marks")
    for a in range(0, 5):
        line = game.encouragement(a, 5).lower()
        assert "wrong" not in line and "bad" not in line and "fail" not in line


def test_first_name_only():
    assert game.first_name("Lerato Mokoena") == "Lerato"
    assert game.first_name("  ") == "Learner"


# --- in the app ----------------------------------------------------------------

def test_points_do_not_change_marks(app):
    c = app.test_client()
    signup(c, "lerato@example.com", name="Lerato Mokoena")
    r = c.post(f"/drill/{FakeDrill.id}?seed=1", data={})
    page = r.get_data(as_text=True)
    assert "2 / 5" in page                      # the marking engine's score, untouched
    assert "+7 points" in page                 # 5 practice + 2 marks
    a = query(app, "SELECT awarded, available FROM attempts")[0]
    assert (a["awarded"], a["available"]) == (2, 5)
    assert "New badge: First steps" in page


def test_anonymous_gets_a_nudge_not_points(app):
    page = app.test_client().post(f"/drill/{FakeDrill.id}?seed=1", data={}).get_data(as_text=True)
    assert "+7 points" not in page and "to earn points" in page


def test_dashboard_shows_level_streak_badges_and_topic_map(app):
    c = app.test_client()
    signup(c, "lerato@example.com", name="Lerato")
    c.post(f"/drill/{FakeDrill.id}?seed=1", data={})
    page = c.get("/me/").get_data(as_text=True)
    for text in ("Level 1", "Trainee bookkeeper", "Daily streak", "First steps", "Topic map", FakeDrill.topic, "Lv 1 · 7 pts"):
        assert text in page


def test_leaderboard_off_by_default_and_first_names_only(app):
    teacher, a, b = app.test_client(), app.test_client(), app.test_client()
    signup(teacher, "teach@example.com", "teacher", name="Ms Teacher")
    r = teacher.post("/teach/classes", data={"name": "10A"})
    class_id = int(r.headers["Location"].rstrip("/").split("/")[-1])
    code = query(app, "SELECT join_code FROM classes WHERE id = ?", (class_id,))[0]["join_code"]
    for client, email, name in ((a, "a@example.com", "Lerato Mokoena"), (b, "b@example.com", "Sipho Dlamini")):
        signup(client, email, name=name)
        client.post("/me/join", data={"code": code})
    a.post(f"/drill/{FakeDrill.id}?seed=1", data={})

    assert "this week's points" not in a.get("/me/").get_data(as_text=True)
    assert query(app, "SELECT leaderboard FROM classes")[0]["leaderboard"] == 0

    teacher.post(f"/teach/classes/{class_id}/leaderboard", data={"leaderboard": "on"})
    page = b.get("/me/").get_data(as_text=True)
    assert "10A: this week" in page and "Lerato" in page and "Sipho (you)" in page
    assert "Mokoena" not in page  # the other learner's surname never shows

    teacher.post(f"/teach/classes/{class_id}/leaderboard", data={})
    assert "this week's points" not in b.get("/me/").get_data(as_text=True)


def test_only_the_class_teacher_can_switch_the_leaderboard(app):
    t1, t2 = app.test_client(), app.test_client()
    signup(t1, "t1@example.com", "teacher")
    signup(t2, "t2@example.com", "teacher")
    r = t1.post("/teach/classes", data={"name": "10B"})
    class_id = int(r.headers["Location"].rstrip("/").split("/")[-1])
    assert t2.post(f"/teach/classes/{class_id}/leaderboard", data={"leaderboard": "on"}).status_code == 404
    signout(t2)
    assert query(app, "SELECT leaderboard FROM classes")[0]["leaderboard"] == 0


def test_old_database_gets_leaderboard_column(tmp_path):
    import sqlite3
    from app import create_app
    path = tmp_path / "old.db"
    conn = sqlite3.connect(path)
    conn.executescript(
        "CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT NOT NULL UNIQUE, name TEXT NOT NULL,"
        " password_hash TEXT NOT NULL, role TEXT NOT NULL, created_at TEXT NOT NULL);"
        "CREATE TABLE classes (id INTEGER PRIMARY KEY, name TEXT NOT NULL, teacher_id INTEGER NOT NULL,"
        " join_code TEXT NOT NULL UNIQUE, created_at TEXT NOT NULL);"
        "INSERT INTO classes VALUES (1, 'Old', 1, 'CODE1234', '2026-01-01');"
    )
    conn.commit()
    conn.close()
    create_app({"TESTING": True, "SECRET_KEY": "x", "DATABASE_PATH": str(path)})
    row = sqlite3.connect(path).execute("SELECT leaderboard FROM classes").fetchone()
    assert row == (0,)
