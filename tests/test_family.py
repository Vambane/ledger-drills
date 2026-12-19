"""Family accounts: parents, username sign-in, linking, goals, cheers and coach points.

Like the learner's points and badges, nothing here can change a mark: goals and coach
points are worked out from saved attempts and the parent's own actions.
"""
from __future__ import annotations

import sqlite3
from datetime import date, timedelta

import pytest

from app import create_app, family_game as fg, game
from ledgerdrills import drills as drills_pkg
from ledgerdrills.drills.base import Question
from ledgerdrills.marking import CORRECT, ItemResult, MarkResult


class FullDrill:
    """Always full marks (3 of 3): 5 practice + 3 marks + 10 full-marks bonus = 18 points."""
    id = "fam_full"
    grade = 10
    paper = 1
    topic = "Family topic"
    title = "Family full-marks drill"

    def generate(self, seed: int) -> Question:
        return Question(drill_id=self.id, seed=seed, title=self.title, grade=self.grade, paper=self.paper,
                        topic=self.topic, instructions="Do it.", facts=[], form="fields", fields=[("a", "A")])

    def mark(self, question, form):
        return MarkResult(items=[ItemResult("a", "A", 3, 3, [CORRECT])])


@pytest.fixture
def app(monkeypatch, tmp_path):
    monkeypatch.setitem(drills_pkg.DRILLS, FullDrill.id, FullDrill())
    return create_app({"TESTING": True, "WTF_CSRF_ENABLED": False, "SECRET_KEY": "test",
                       "DATABASE_PATH": str(tmp_path / "fam.db")})


def signup(client, login, role="learner", name=None, password="password123"):
    return client.post("/account/signup", data={"name": name or login.split("@")[0], "email": login,
                                                "password": password, "role": role})


def signin(client, login, password="password123"):
    return client.post("/account/signin", data={"email": login, "password": password})


def query(app, sql, args=()):
    conn = sqlite3.connect(app.config["DATABASE_PATH"])
    conn.row_factory = sqlite3.Row
    try:
        return conn.execute(sql, args).fetchall()
    finally:
        conn.close()


def run_sql(app, sql, args=()):
    conn = sqlite3.connect(app.config["DATABASE_PATH"])
    conn.execute(sql, args)
    conn.commit()
    conn.close()


@pytest.fixture
def family(app):
    """A parent who made their learner's account. Returns (parent, learner, learner id)."""
    parent, learner = app.test_client(), app.test_client()
    signup(parent, "mom@example.com", "parent", name="Nomsa Dlamini")
    r = parent.post("/family/learners", data={"name": "Thandi Dlamini", "username": "Thandi.D",
                                              "password": "learner123"})
    kid_id = int(r.headers["Location"].rstrip("/").split("/")[-1])
    assert signin(learner, "thandi.d", "learner123").status_code == 302
    return parent, learner, kid_id


# --- accounts -----------------------------------------------------------------

def test_parent_signs_up_without_approval_and_lands_on_family_page(app):
    c = app.test_client()
    r = signup(c, "dad@example.com", "parent", name="Sipho")
    assert r.status_code == 302 and r.headers["Location"].endswith("/family/")
    page = c.get("/family/").get_data(as_text=True)
    assert "My family" in page and "Coach level 1" in page and "Make your learner's account" in page
    assert query(app, "SELECT role, approved FROM users")[0]["role"] == "parent"


def test_first_parent_is_admin_and_later_teacher_waits_for_approval(app):
    signup(app.test_client(), "dad@example.com", "parent")
    r = signup(app.test_client(), "teach@example.com", "teacher")
    assert "/account/signin" in r.headers["Location"]
    rows = {r["email"]: r for r in query(app, "SELECT email, is_admin, approved FROM users")}
    assert rows["dad@example.com"]["is_admin"] == 1
    assert rows["teach@example.com"]["approved"] == 0


def test_second_parent_is_not_admin(app):
    signup(app.test_client(), "dad@example.com", "parent")
    signup(app.test_client(), "mom@example.com", "parent")
    assert query(app, "SELECT is_admin FROM users WHERE email = 'mom@example.com'")[0]["is_admin"] == 0


@pytest.mark.parametrize("login", ["ab", "has space", "bad!name", "x" * 31, "@nope", ".dot"])
def test_bad_usernames_are_refused(app, login):
    assert signup(app.test_client(), login).status_code == 400


def test_learner_can_sign_up_and_in_with_a_username(app):
    c = app.test_client()
    assert signup(c, "Lerato_M").status_code == 302
    assert query(app, "SELECT email FROM users")[0]["email"] == "lerato_m"
    c.post("/account/signout")
    r = signin(c, "  LERATO_M ")
    assert r.status_code == 302 and r.headers["Location"].endswith("/me/")
    assert signin(app.test_client(), "lerato_m", "wrongpass1").status_code == 401


def test_sign_in_page_mentions_username(app):
    page = app.test_client().get("/account/signin").get_data(as_text=True)
    assert "Email or username" in page


def test_signup_page_offers_learner_parent_and_teacher(app):
    page = app.test_client().get("/account/signup").get_data(as_text=True)
    for word in ('value="learner"', 'value="parent"', 'value="teacher"', "Nothing is ever emailed"):
        assert word in page


# --- linking ------------------------------------------------------------------

def test_parent_makes_learner_account_and_is_linked(app, family):
    parent, learner, kid_id = family
    assert query(app, "SELECT role FROM users WHERE id = ?", (kid_id,))[0]["role"] == "learner"
    assert query(app, "SELECT COUNT(*) AS n FROM family_links")[0]["n"] == 1
    page = parent.get(f"/family/learners/{kid_id}").get_data(as_text=True)
    assert "Thandi Dlamini" in page and "thandi.d" in page
    assert "Nomsa Dlamini" in learner.get("/me/").get_data(as_text=True)


def test_parent_cannot_take_a_used_username(app, family):
    parent, _learner, _kid = family
    r = parent.post("/family/learners", data={"name": "Twin", "username": "thandi.d", "password": "learner123"})
    assert r.status_code == 303
    assert "That username is taken" in parent.get("/family/").get_data(as_text=True)
    assert query(app, "SELECT COUNT(*) AS n FROM users WHERE role = 'learner'")[0]["n"] == 1


def test_family_code_links_once(app):
    learner, parent, other = app.test_client(), app.test_client(), app.test_client()
    signup(learner, "lerato@example.com", name="Lerato")
    signup(parent, "mom@example.com", "parent")
    signup(other, "stranger@example.com", "parent")
    learner.post("/me/family-code")
    code = query(app, "SELECT code FROM family_codes")[0]["code"]
    assert code in learner.get("/me/").get_data(as_text=True)
    r = parent.post("/family/link", data={"code": code.lower()})
    assert r.status_code == 303 and "/family/learners/" in r.headers["Location"]
    assert query(app, "SELECT COUNT(*) AS n FROM family_codes")[0]["n"] == 0
    other.post("/family/link", data={"code": code})
    assert "doesn&#39;t work" in other.get("/family/").get_data(as_text=True)
    assert query(app, "SELECT COUNT(*) AS n FROM family_links")[0]["n"] == 1


def test_old_family_code_has_expired(app):
    learner, parent = app.test_client(), app.test_client()
    signup(learner, "lerato@example.com")
    signup(parent, "mom@example.com", "parent")
    learner.post("/me/family-code")
    run_sql(app, "UPDATE family_codes SET created_at = '2020-01-01T00:00:00+00:00'")
    code = query(app, "SELECT code FROM family_codes")[0]["code"]
    parent.post("/family/link", data={"code": code})
    assert query(app, "SELECT COUNT(*) AS n FROM family_links")[0]["n"] == 0
    assert "Your family code:" not in learner.get("/me/").get_data(as_text=True)


def test_parents_see_only_their_own_learners(app, family):
    _parent, learner, kid_id = family
    stranger = app.test_client()
    signup(stranger, "stranger@example.com", "parent")
    assert stranger.get(f"/family/learners/{kid_id}").status_code == 404
    assert stranger.post(f"/family/learners/{kid_id}/cheers", data={"message": "hi"}).status_code == 404
    assert stranger.post(f"/family/learners/{kid_id}/password", data={"password": "takeover1"}).status_code == 404
    assert stranger.post(f"/family/learners/{kid_id}/goals",
                         data={"kind": "drills", "target": "1", "days": "7"}).status_code == 404
    assert learner.get("/family/").status_code == 403


def test_teacher_and_anonymous_cannot_open_family_pages(app):
    teacher = app.test_client()
    signup(teacher, "teach@example.com", "teacher")
    assert teacher.get("/family/").status_code == 403
    r = app.test_client().get("/family/")
    assert r.status_code == 302 and "/account/signin" in r.headers["Location"]


def test_parent_attempts_are_not_saved(app):
    parent = app.test_client()
    signup(parent, "mom@example.com", "parent")
    parent.post("/drill/fam_full?seed=1", data={"a": "1"})
    assert query(app, "SELECT COUNT(*) AS n FROM attempts")[0]["n"] == 0


def test_parent_resets_a_linked_learners_password(app, family):
    parent, _learner, kid_id = family
    assert parent.post(f"/family/learners/{kid_id}/password", data={"password": "short"}).status_code == 303
    assert signin(app.test_client(), "thandi.d", "short").status_code == 401
    parent.post(f"/family/learners/{kid_id}/password", data={"password": "newpass123"})
    assert signin(app.test_client(), "thandi.d", "newpass123").status_code == 302
    assert signin(app.test_client(), "thandi.d", "learner123").status_code == 401


def test_unlink_keeps_the_learners_account(app, family):
    parent, _learner, kid_id = family
    parent.post(f"/family/learners/{kid_id}/unlink")
    assert parent.get(f"/family/learners/{kid_id}").status_code == 404
    assert query(app, "SELECT COUNT(*) AS n FROM users WHERE id = ?", (kid_id,))[0]["n"] == 1


# --- goals --------------------------------------------------------------------

def test_goal_is_reached_rewarded_and_shown_to_both(app, family):
    parent, learner, kid_id = family
    r = parent.post(f"/family/learners/{kid_id}/goals",
                    data={"kind": "points", "target": "30", "days": "7", "reward": "Pizza on Friday"})
    assert r.status_code == 303
    assert "Earn points: 30 points" in learner.get("/me/").get_data(as_text=True)
    assert "Family goal" in learner.get("/").get_data(as_text=True)

    learner.post("/drill/fam_full?seed=1", data={"a": "1"})  # 18 points
    page = parent.get(f"/family/learners/{kid_id}").get_data(as_text=True)
    assert "18 of 30 points" in page and "Mark reward as given" not in page

    learner.post("/drill/fam_full?seed=2", data={"a": "1"})  # 36 points: reached
    page = learner.get("/me/").get_data(as_text=True)
    assert "Goal reached!" in page and "Your reward: Pizza on Friday" in page and "Goal getter" in page
    assert "Reward due: Pizza on Friday" in parent.get("/family/").get_data(as_text=True)

    goal_id = query(app, "SELECT id FROM family_goals")[0]["id"]
    parent.post(f"/family/goals/{goal_id}/reward")
    assert query(app, "SELECT reward_given_at FROM family_goals")[0]["reward_given_at"]
    page = parent.get("/family/").get_data(as_text=True)
    assert "Reward due" not in page and "Goals reached" in page
    coach = parent.get("/family/").get_data(as_text=True)
    assert "Team win" in coach and "Promise kept" in coach


def test_reward_cannot_be_marked_before_the_goal_is_reached(app, family):
    parent, _learner, kid_id = family
    parent.post(f"/family/learners/{kid_id}/goals", data={"kind": "drills", "target": "5", "days": "7",
                                                          "reward": "Movie"})
    goal_id = query(app, "SELECT id FROM family_goals")[0]["id"]
    parent.post(f"/family/goals/{goal_id}/reward")
    assert query(app, "SELECT reward_given_at FROM family_goals")[0]["reward_given_at"] is None


@pytest.mark.parametrize("data", [
    {"kind": "points", "target": "5", "days": "7"},        # below the smallest points target
    {"kind": "drills", "target": "500", "days": "7"},      # above the largest
    {"kind": "nope", "target": "5", "days": "7"},
    {"kind": "drills", "target": "x", "days": "7"},
    {"kind": "drills", "target": "5", "days": "60"},
    {"kind": "days", "target": "5", "days": "3"},          # more practice days than the goal runs
])
def test_bad_goals_are_refused(app, family, data):
    parent, _learner, kid_id = family
    parent.post(f"/family/learners/{kid_id}/goals", data=data)
    assert query(app, "SELECT COUNT(*) AS n FROM family_goals")[0]["n"] == 0


def test_at_most_three_running_goals_and_cancel(app, family):
    parent, _learner, kid_id = family
    for _ in range(4):
        parent.post(f"/family/learners/{kid_id}/goals", data={"kind": "drills", "target": "5", "days": "7"})
    assert query(app, "SELECT COUNT(*) AS n FROM family_goals")[0]["n"] == 3
    goal_id = query(app, "SELECT id FROM family_goals ORDER BY id")[0]["id"]
    parent.post(f"/family/goals/{goal_id}/cancel")
    parent.post(f"/family/learners/{kid_id}/goals", data={"kind": "drills", "target": "5", "days": "7"})
    assert query(app, "SELECT COUNT(*) AS n FROM family_goals WHERE cancelled_at IS NULL")[0]["n"] == 3


def test_other_parent_cannot_touch_a_goal(app, family):
    parent, _learner, kid_id = family
    parent.post(f"/family/learners/{kid_id}/goals", data={"kind": "drills", "target": "5", "days": "7"})
    goal_id = query(app, "SELECT id FROM family_goals")[0]["id"]
    stranger = app.test_client()
    signup(stranger, "stranger@example.com", "parent")
    assert stranger.post(f"/family/goals/{goal_id}/cancel").status_code == 404
    assert stranger.post(f"/family/goals/{goal_id}/reward").status_code == 404


def goal(kind, target, start, end, **extra):
    return {"kind": kind, "target": target, "starts_on": start.isoformat(), "ends_on": end.isoformat(),
            "reward": "", "reward_given_at": None, "cancelled_at": None, **extra}


def att(drill_id, awarded, available, day):
    return {"drill_id": drill_id, "awarded": awarded, "available": available,
            "created_at": f"{day.isoformat()}T08:00:00+00:00"}


def test_goal_progress_kinds_count_only_inside_the_window(app):
    today = game.today()
    start = today - timedelta(days=2)
    rows = [att("fam_full", 3, 3, today - timedelta(days=5)),        # before the goal started
            att("fam_full", 3, 3, start), att("fam_full", 1, 3, start),
            att("fam_full", 3, 3, today)]
    assert fg.goal_progress(goal("drills", 10, start, today), rows)["value"] == 3
    assert fg.goal_progress(goal("days", 10, start, today), rows)["value"] == 2
    assert fg.goal_progress(goal("full_marks", 10, start, today), rows)["value"] == 1  # different drills only
    points = fg.goal_progress(goal("points", 1000, start, today), rows)["value"]
    assert points == 18 + 6 + 18


def test_goal_status(app):
    today = game.today()
    rows = [att("fam_full", 3, 3, today)]
    assert fg.goal_progress(goal("drills", 1, today, today), rows)["status"] == "reached"
    running = fg.goal_progress(goal("drills", 2, today, today + timedelta(days=2)), rows)
    assert running["status"] == "active" and running["days_left"] == 3 and running["percent"] == 50
    old = today - timedelta(days=10)
    assert fg.goal_progress(goal("drills", 2, old, old + timedelta(days=1)), rows)["status"] == "missed"
    stopped = goal("drills", 2, today, today, cancelled_at="2026-12-01T00:00:00+00:00")
    assert fg.goal_progress(stopped, rows)["status"] == "cancelled"


# --- cheers -------------------------------------------------------------------

def test_cheer_reaches_learner_and_parent_sees_it_was_read(app, family):
    parent, learner, kid_id = family
    parent.post(f"/family/learners/{kid_id}/cheers", data={"preset": "Proud of you! Keep it up."})
    nav = learner.get("/").get_data(as_text=True)
    assert "1 new cheer" in nav
    page = learner.get("/me/").get_data(as_text=True)
    assert "Proud of you! Keep it up." in page and "Thanks!" in page and "Cheered on" in page
    assert "Not seen yet" in parent.get(f"/family/learners/{kid_id}").get_data(as_text=True)
    cheer_id = query(app, "SELECT id FROM cheers")[0]["id"]
    learner.post(f"/me/cheers/{cheer_id}/seen")
    assert "new cheer" not in learner.get("/").get_data(as_text=True)
    assert "Seen" in parent.get(f"/family/learners/{kid_id}").get_data(as_text=True)


def test_own_cheer_text_wins_and_is_trimmed(app, family):
    parent, _learner, kid_id = family
    parent.post(f"/family/learners/{kid_id}/cheers", data={"preset": "Proud of you! Keep it up.",
                                                           "message": "  Go   Thandi " + "!" * 300})
    message = query(app, "SELECT message FROM cheers")[0]["message"]
    assert message.startswith("Go Thandi !") and len(message) == fg.MAX_CHEER


def test_learner_cannot_mark_someone_elses_cheer(app, family):
    parent, _learner, kid_id = family
    parent.post(f"/family/learners/{kid_id}/cheers", data={"message": "Hi"})
    other = app.test_client()
    signup(other, "other.kid")
    cheer_id = query(app, "SELECT id FROM cheers")[0]["id"]
    other.post(f"/me/cheers/{cheer_id}/seen")
    assert query(app, "SELECT seen_at FROM cheers")[0]["seen_at"] is None


def test_cheers_are_escaped(app, family):
    parent, learner, kid_id = family
    parent.post(f"/family/learners/{kid_id}/cheers", data={"message": "<script>alert(1)</script>"})
    assert "<script>alert(1)" not in learner.get("/me/").get_data(as_text=True)


# --- coach points -------------------------------------------------------------

def test_checkins_build_a_streak_once_a_day(app, family):
    parent, _learner, kid_id = family
    parent.get("/family/")
    parent.get(f"/family/learners/{kid_id}")
    assert len(query(app, "SELECT day FROM parent_checkins")) == 1
    pid = query(app, "SELECT id FROM users WHERE role = 'parent'")[0]["id"]
    for back in (1, 2):
        run_sql(app, "INSERT INTO parent_checkins (parent_id, day) VALUES (?, ?)",
                (pid, (game.today() - timedelta(days=back)).isoformat()))
    page = parent.get("/family/").get_data(as_text=True)
    assert "3 days" in page and "Regular" in page


def test_coach_state_rules():
    today = date(2026, 12, 10)
    days = [(today - timedelta(days=i)).isoformat() for i in range(3)]
    cheers = [f"2026-12-10T0{i}:00:00+00:00" for i in range(5)]          # 5 on one day: only 3 count
    goals = [{"status": "reached", "rewarded": True}, {"status": "active", "rewarded": False},
             {"status": "cancelled", "rewarded": False}]
    s = fg.coach_state(days, cheers, goals, now=today)
    assert s.xp == 3 * fg.CHECKIN_XP + 3 * fg.CHEER_XP + 2 * fg.GOAL_SET_XP + fg.GOAL_MET_XP + fg.REWARD_XP
    assert s.streak == 3 and s.checked_in_today and s.goals_set == 2 and s.goals_met == 1
    assert {"first_checkin", "checkin_3", "first_cheer", "first_goal", "goal_met", "reward_given"} <= s.badge_keys
    assert "ten_cheers" not in s.badge_keys and "checkin_7" not in s.badge_keys
    assert s.level == 2 and s.title == fg.COACH_TITLES[1]


def test_empty_coach_state():
    s = fg.coach_state([], [], [], now=date(2026, 12, 10))
    assert s.xp == 0 and s.level == 1 and not s.badges and s.streak == 0


def test_learner_family_badges():
    assert fg.learner_family_badges(0, []) == set()
    three = [{"status": "reached"}] * 3
    assert fg.learner_family_badges(1, three) == {"cheered_on", "goal_getter", "three_goals"}


# --- new learner badges -------------------------------------------------------

def test_mastered_and_month_badges(app):
    day = date(2026, 12, 1)
    twice = [att("fam_full", 3, 3, day), att("fam_full", 3, 3, day + timedelta(days=1))]
    assert "first_mastered" in game.compute(twice, now=day + timedelta(days=1)).badge_keys
    assert "first_mastered" not in game.compute(twice[:1], now=day).badge_keys
    month = [att("fam_full", 1, 3, day + timedelta(days=i)) for i in range(30)]
    assert "streak_30" in game.compute(month, now=day + timedelta(days=29)).badge_keys
    assert "streak_30" not in game.compute(month[:29], now=day + timedelta(days=28)).badge_keys


# --- older databases ----------------------------------------------------------

def test_old_database_gains_parent_role_and_keeps_rows(tmp_path):
    path = tmp_path / "old.db"
    conn = sqlite3.connect(path)
    conn.executescript("""
        CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT NOT NULL UNIQUE, name TEXT NOT NULL,
            password_hash TEXT NOT NULL, role TEXT NOT NULL CHECK (role IN ('learner', 'teacher')),
            created_at TEXT NOT NULL, is_admin INTEGER NOT NULL DEFAULT 0, approved INTEGER NOT NULL DEFAULT 1);
        CREATE TABLE attempts (id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
            drill_id TEXT NOT NULL, seed INTEGER NOT NULL, awarded INTEGER NOT NULL, available INTEGER NOT NULL,
            created_at TEXT NOT NULL);
        INSERT INTO users VALUES (7, 'teach@example.com', 'T', 'x', 'teacher', '2026-01-01', 1, 1);
        INSERT INTO users VALUES (8, 'kid@example.com', 'K', 'x', 'learner', '2026-01-01', 0, 1);
        INSERT INTO attempts VALUES (1, 8, 'd', 1, 2, 3, '2026-01-01T00:00:00+00:00');
    """)
    conn.commit()
    conn.close()
    app = create_app({"TESTING": True, "WTF_CSRF_ENABLED": False, "SECRET_KEY": "t", "DATABASE_PATH": str(path)})
    users = {r["id"]: r for r in query(app, "SELECT id, email, role, is_admin FROM users")}
    assert users[7]["is_admin"] == 1 and users[8]["role"] == "learner"
    assert query(app, "SELECT user_id FROM attempts")[0]["user_id"] == 8
    assert signup(app.test_client(), "mom@example.com", "parent").status_code == 302
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA foreign_keys = ON")
    assert conn.execute("PRAGMA foreign_key_check").fetchall() == []
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("INSERT INTO attempts (user_id, drill_id, seed, awarded, available, created_at)"
                     " VALUES (999, 'd', 1, 1, 1, 'now')")
    conn.close()
    # A second start leaves the rebuilt table alone.
    create_app({"TESTING": True, "WTF_CSRF_ENABLED": False, "SECRET_KEY": "t", "DATABASE_PATH": str(path)})
    assert len(query(app, "SELECT id FROM users")) == 3


def test_parent_trying_a_drill_is_told_it_is_not_saved(app):
    parent = app.test_client()
    signup(parent, "mom@example.com", "parent")
    page = parent.post("/drill/fam_full?seed=1", data={"a": "1"}).get_data(as_text=True)
    assert "signed in as a parent, so this try isn" in page


def test_goal_form_defaults_make_a_valid_goal(app, family):
    """Submitting the set-goal form unchanged creates a goal."""
    import re
    parent, _learner, kid_id = family
    page = parent.get(f"/family/learners/{kid_id}").get_data(as_text=True)
    kind = re.search(r'<select id="goal-kind" name="kind">\s*<option value="(\w+)"', page).group(1)
    target = re.search(r'id="goal-target"[^>]*value="(\d+)"', page).group(1)
    days = re.search(r'id="goal-days"[^>]*value="(\d+)"', page).group(1)
    parent.post(f"/family/learners/{kid_id}/goals", data={"kind": kind, "target": target, "days": days})
    assert query(app, "SELECT COUNT(*) AS n FROM family_goals")[0]["n"] == 1
