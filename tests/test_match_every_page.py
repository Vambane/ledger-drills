"""Every page shares the learn-by-solving look of the practice pages.

The account, dashboard, teacher, admin and mock paper pages open with the same colour
banner as Learn, use sections with a round icon and chunky cards, and show topic maps
as a path of round nodes. These tests render each page with sample data and check the
look's building blocks are there, that every class the pages use is styled, and that
the forms still send the same fields as before (the look changed, the behaviour didn't).
"""
from __future__ import annotations

import re
import sqlite3
from pathlib import Path

import pytest

from app import create_app
from ledgerdrills import drills as drills_pkg
from ledgerdrills import mock
from ledgerdrills.drills.base import Question
from ledgerdrills.marking import CORRECT, SIDE_REVERSED, ItemResult, MarkResult
from tests.test_mock import registry  # noqa: F401  (fixture: fake drills for mock papers)

ROOT = Path(__file__).resolve().parents[1]
CSS = (ROOT / "app" / "static" / "style.css").read_text(encoding="utf-8")
TEMPLATES = ROOT / "app" / "templates"
RESTYLED = sorted([*(TEMPLATES / "platform").glob("*.html"), *(TEMPLATES / "mock").glob("*.html")])


class HalfDrill:
    """Marks 2 of 5: one item right, one with the sides swapped."""
    id = "look_half"
    grade = 10
    paper = 1
    topic = "Look topic"
    title = "Half-marks drill"

    def generate(self, seed: int) -> Question:
        return Question(drill_id=self.id, seed=seed, title=self.title, grade=self.grade, paper=self.paper,
                        topic=self.topic, instructions="Do it.", facts=[], form="fields",
                        fields=[("a", "Amount A"), ("b", "Amount B")])

    def mark(self, question, form):
        return MarkResult(items=[ItemResult("a", "Amount A", 2, 2, [CORRECT]),
                                 ItemResult("b", "Amount B", 0, 3, [SIDE_REVERSED])])


@pytest.fixture
def app(monkeypatch, tmp_path):
    monkeypatch.setitem(drills_pkg.DRILLS, HalfDrill.id, HalfDrill())
    return create_app({"TESTING": True, "WTF_CSRF_ENABLED": False, "SECRET_KEY": "test",
                       "DATABASE_PATH": str(tmp_path / "look.db"), "TEMPLATES_DIR": str(tmp_path / "tpl")})


def _signup(client, login, role, name):
    return client.post("/account/signup", data={"name": name, "email": login, "password": "password123",
                                                "role": role})


def _query(app, sql, args=()):
    conn = sqlite3.connect(app.config["DATABASE_PATH"])
    conn.row_factory = sqlite3.Row
    try:
        return conn.execute(sql, args).fetchall()
    finally:
        conn.close()


@pytest.fixture
def world(app):
    """A teacher (also the admin) with a class, a learner in it with a saved try and a queried
    mark, a parent who links to the learner, sends a cheer and sets a goal, and a second
    teacher waiting for approval."""
    teacher, learner, parent, waiting = (app.test_client() for _ in range(4))
    _signup(teacher, "teach@example.com", "teacher", "Ms Mokoena")
    class_id = int(teacher.post("/teach/classes", data={"name": "10A Accounting"})
                   .headers["Location"].rstrip("/").split("/")[-1])
    code = _query(app, "SELECT join_code FROM classes WHERE id = ?", (class_id,))[0]["join_code"]
    teacher.post(f"/teach/classes/{class_id}/assignments", data={"drill_id": HalfDrill.id, "due_date": "2099-03-01"})
    _signup(learner, "lerato@example.com", "learner", "Lerato Dube")
    learner.post("/me/join", data={"code": code})
    learner.post(f"/drill/{HalfDrill.id}?seed=3", data={})
    attempt_id = _query(app, "SELECT id FROM attempts")[0]["id"]
    learner.post(f"/me/attempts/{attempt_id}/dispute", data={"item_key": "b", "comment": "I think B is right."})
    learner.post("/me/family-code")
    family_code = _query(app, "SELECT code FROM family_codes")[0]["code"]
    _signup(parent, "mom@example.com", "parent", "Nomsa Dube")
    kid_id = int(parent.post("/family/link", data={"code": family_code})
                 .headers["Location"].rstrip("/").split("/")[-1])
    parent.post(f"/family/learners/{kid_id}/cheers", data={"preset": "Proud of you! Keep it up."})
    parent.post(f"/family/learners/{kid_id}/goals", data={"kind": "points", "target": "30", "days": "7",
                                                         "reward": "Pizza on Friday"})
    _signup(waiting, "new@example.com", "teacher", "Mr Waiting")
    return {"teacher": teacher, "learner": learner, "parent": parent, "anon": app.test_client(),
            "class_id": class_id, "kid_id": kid_id}


def _pages(world):
    """(name, client, path) for every page that moved to the new look."""
    c, k = world["class_id"], world["kid_id"]
    return [
        ("sign in", world["anon"], "/account/signin"),
        ("sign up", world["anon"], "/account/signup"),
        ("learner dashboard", world["learner"], "/me/"),
        ("family dashboard", world["parent"], "/family/"),
        ("family learner", world["parent"], f"/family/learners/{k}"),
        ("teacher dashboard", world["teacher"], "/teach/"),
        ("class detail", world["teacher"], f"/teach/classes/{c}"),
        ("queried marks", world["teacher"], "/teach/disputes"),
        ("resolved marks", world["teacher"], "/teach/disputes?status=resolved"),
        ("admin", world["teacher"], "/admin/"),
        ("mock papers", world["anon"], "/mock/"),
        ("mock paper", world["anon"], "/mock/12/1?seed=3&timer=1"),
        ("drill templates", world["teacher"], "/teach/templates"),
        ("template editor", world["teacher"], "/teach/templates/new"),
    ]


def _html(client, path):
    r = client.get(path)
    assert r.status_code == 200, path
    return r.get_data(as_text=True)


def test_every_page_opens_with_the_colour_banner(world):
    for name, client, path in _pages(world):
        html = _html(client, path)
        assert 'class="page-hero' in html, name
        assert html.count("<h1") == 1, name


def test_every_page_uses_round_section_icons_or_the_sign_in_panel(world):
    for name, client, path in _pages(world):
        html = _html(client, path)
        assert any(part in html for part in ('class="sec-title', 'class="auth"', 'class="tabs"', 'class="q-node')), name


def test_mock_result_page_has_the_score_ring_and_a_row_per_question(registry, tmp_path):  # noqa: F811
    client = create_app({"TESTING": True, "WTF_CSRF_ENABLED": False, "SECRET_KEY": "t",
                         "DATABASE_PATH": str(tmp_path / "m.db"), "TEMPLATES_DIR": str(tmp_path)}).test_client()
    p = mock.build_paper(12, 1, 3)
    form = {}
    for item in p.items:
        form.update(item.drill.full_answer(item.question, item.prefix))
    html = client.post("/mock/12/1?seed=3", data=form).get_data(as_text=True)
    assert 'class="card result-hero"' in html and "--pct: 100" in html and "Excellent paper!" in html
    assert html.count('class="q-node ok"') == len(p.sections)
    assert f"{p.marks} / {p.marks}" in html
    blank = client.post("/mock/12/1?seed=3", data={}).get_data(as_text=True)
    assert "--pct: 0" in blank and 'class="q-node bad"' in blank and "Keep going." in blank


def test_topic_maps_are_paths_of_round_nodes(world):
    for client, path in ((world["learner"], "/me/"), (world["parent"], f"/family/learners/{world['kid_id']}")):
        html = _html(client, path)
        assert 'class="path compact"' in html and 'class="node"' in html
        assert 'class="path-item m-getting_there"' in html          # the half-marks topic
        assert 'class="grade-node"' in html


def test_learner_dashboard_keeps_its_working_parts(world):
    html = _html(world["learner"], "/me/")
    assert "My progress" in html and "Level 1" in html and "Daily streak" in html and "Topic map" in html
    assert 'action="/me/join"' in html and 'name="code"' in html
    assert 'action="/me/family-code"' in html
    assert "Assigned work" in html and "2099-03-01" in html and "40%" in html
    assert "Retry with new figures" in html and f'href="/drill/{HalfDrill.id}"' in html
    assert "Proud of you! Keep it up." in html and "Thanks!" in html
    assert "Earn points: 30 points" in html and "Pizza on Friday" in html
    assert "I think B is right." not in html                         # the learner sees the status, not the comment
    assert "My queried marks" in html and "open" in html


def test_family_pages_keep_their_forms(world):
    html = _html(world["parent"], "/family/")
    assert "Coach level 1" in html and "Goals reached" in html and 'class="page-hero warm"' in html
    for field in ('name="name"', 'name="username"', 'name="password"', 'action="/family/link"'):
        assert field in html
    kid = _html(world["parent"], f"/family/learners/{world['kid_id']}")
    assert 'class="chip-set cheer-presets"' in kid and 'name="preset"' in kid and 'name="message"' in kid
    for field in ('name="kind"', 'name="target"', 'name="days"', 'name="reward"'):
        assert field in kid
    assert "Not seen yet" in kid and 'class="week-dots"' in kid


def test_teacher_pages_keep_their_forms(world):
    c = world["class_id"]
    home = _html(world["teacher"], "/teach/")
    assert "10A Accounting" in home and "1 open" in home and 'class="panel class-card"' in home
    assert 'aria-current="page">My classes' in home
    detail = _html(world["teacher"], f"/teach/classes/{c}")
    assert 'class="join-code"' in detail and 'name="drill_id"' in detail and 'name="due_date"' in detail
    assert detail.count('class="chip-set"') == 3 and 'name="grade" value="10"' in detail
    assert f'action="/teach/classes/{c}/leaderboard"' in detail and "Download CSV" in detail
    world["teacher"].post(f"/teach/classes/{c}/scope", data={"grade": "12"})
    assert 'value="12" checked' in _html(world["teacher"], f"/teach/classes/{c}")
    queried = _html(world["teacher"], "/teach/disputes")
    assert "I think B is right." in queried and 'class="quote"' in queried and 'name="note"' in queried
    assert queried.index('aria-current="page">Open') < queried.index(">Resolved")


def test_admin_page_lists_waiting_teachers_with_both_buttons(world):
    html = _html(world["teacher"], "/admin/")
    assert "new@example.com" in html and "Approve" in html and "Remove" in html and "Reset password" in html


def test_sign_up_still_offers_three_roles_as_cards(world):
    html = _html(world["anon"], "/account/signup")
    assert html.count('type="radio" name="role"') == 3 and 'value="learner" checked' in html
    assert 'class="role-pick"' in html and "Nothing is ever emailed" in html
    signin = _html(world["anon"], "/account/signin")
    assert 'name="email"' in signin and 'name="password"' in signin and "Email or username" in signin


def test_every_class_on_the_restyled_pages_is_styled_or_a_known_hook():
    hooks = {"answer", "txn", "journal", "dispute", "inline", "model", "summary", "who", "grow", "total",
             "new", "on", "ok", "bad", "sun", "quiet", "warm", "brand", "level", "streak", "done", "locked",
             "kind-new", "kind-weak", "toggle-form", "how-points", "stack", "narrow", "chip", "cheer-chip",
             "link", "family-badges", "goal-form", "cheer-list", "editor-form"}
    used = set()
    for path in [*RESTYLED, TEMPLATES / "_ui" / "macros.html"]:
        for attr in re.findall(r'class="([^"{]*)"', path.read_text(encoding="utf-8")):
            used.update(attr.split())
    missing = sorted(c for c in used if c not in hooks and not re.search(r"\." + re.escape(c) + r"\b", CSS))
    assert not missing, f"classes with no style: {missing}"


def test_the_stylesheet_still_loads_nothing_from_the_internet():
    assert "@import" not in CSS
    for url in re.findall(r"url\(([^)]*)\)", CSS):
        assert "//" not in url, url
    for path in [*RESTYLED, TEMPLATES / "_ui" / "macros.html", TEMPLATES / "base.html"]:
        text = path.read_text(encoding="utf-8")
        assert not re.search(r'(src|href)="https?://(?!creativecommons\.org)', text), path.name
