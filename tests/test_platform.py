"""Platform tests: accounts, classes, saved attempts, dashboards, teacher tools, access control."""
from __future__ import annotations

import csv
import io
import re
import sqlite3

import pytest

from app import create_app
from ledgerdrills import drills as drills_pkg
from ledgerdrills.drills.base import Question
from ledgerdrills.marking import CORRECT, MESSAGES, SIDE_REVERSED, ItemResult, MarkResult


class FakeDrill:
    id = "plat_fake"
    grade = 11
    paper = 1
    topic = "Plat topic"
    title = "Platform fake drill"

    def generate(self, seed: int) -> Question:
        return Question(
            drill_id=self.id, seed=seed, title=self.title, grade=self.grade, paper=self.paper,
            topic=self.topic, instructions="Do it.", facts=[], form="fields",
            fields=[("a", "Amount A"), ("b", "Amount B")],
        )

    def mark(self, question, form):
        return MarkResult(items=[
            ItemResult("a", "Amount A", 2, 2, [CORRECT]),
            ItemResult("b", "Amount B", 0, 3, [SIDE_REVERSED]),
        ])


class OtherDrill(FakeDrill):
    id = "plat_other"
    grade = 12
    paper = 2
    topic = "Other topic"
    title = "Other fake drill"


@pytest.fixture
def app(monkeypatch, tmp_path):
    monkeypatch.setitem(drills_pkg.DRILLS, FakeDrill.id, FakeDrill())
    monkeypatch.setitem(drills_pkg.DRILLS, OtherDrill.id, OtherDrill())
    return create_app({
        "TESTING": True, "WTF_CSRF_ENABLED": False, "SECRET_KEY": "test",
        "DATABASE_PATH": str(tmp_path / "test.db"),
    })


def signup(client, email, role="learner", name=None, password="password123"):
    """Sign up and end signed in; a later teacher is approved as the admin would."""
    r = client.post("/account/signup", data={
        "name": name or email.split("@")[0], "email": email, "password": password, "role": role,
    })
    if role == "teacher" and "/account/signin" in r.headers.get("Location", ""):
        conn = sqlite3.connect(client.application.config["DATABASE_PATH"])
        conn.execute("UPDATE users SET approved = 1 WHERE email = ?", (email.lower(),))
        conn.commit()
        conn.close()
        r = client.post("/account/signin", data={"email": email, "password": password})
    return r


def signout(client):
    return client.post("/account/signout")


def query(app, sql, args=()):
    conn = sqlite3.connect(app.config["DATABASE_PATH"])
    conn.row_factory = sqlite3.Row
    try:
        return conn.execute(sql, args).fetchall()
    finally:
        conn.close()


@pytest.fixture
def classroom(app):
    """A teacher with a class and one joined learner. Returns (teacher client, learner client, class id, code)."""
    teacher, learner = app.test_client(), app.test_client()
    signup(teacher, "teach@example.com", "teacher", name="Ms Teacher")
    r = teacher.post("/teach/classes", data={"name": "12A Accounting"})
    class_id = int(r.headers["Location"].rstrip("/").split("/")[-1])
    code = query(app, "SELECT join_code FROM classes WHERE id = ?", (class_id,))[0]["join_code"]
    signup(learner, "lerato@example.com", name="Lerato")
    learner.post("/me/join", data={"code": code.lower()})
    return teacher, learner, class_id, code


# --- accounts -----------------------------------------------------------------

def test_schema_created_from_env(monkeypatch, tmp_path):
    path = tmp_path / "sub" / "env.db"
    monkeypatch.setenv("DATABASE_PATH", str(path))
    create_app({"TESTING": True, "SECRET_KEY": "x"})
    tables = {r[0] for r in sqlite3.connect(path).execute("SELECT name FROM sqlite_master WHERE type='table'")}
    assert {"users", "classes", "memberships", "attempts", "attempt_items", "assignments", "disputes", "class_scope"} <= tables


def test_signup_hashes_password_and_signs_in(app):
    c = app.test_client()
    r = signup(c, "Thandi@Example.com")
    assert r.status_code == 302 and r.headers["Location"].endswith("/me/")
    row = query(app, "SELECT email, role, password_hash FROM users")[0]
    assert row["email"] == "thandi@example.com" and row["role"] == "learner"
    assert "password123" not in row["password_hash"] and row["password_hash"].count("$") >= 2
    assert "Sign out (Thandi)" in c.get("/").get_data(as_text=True)


def test_signup_validation_and_duplicates(app):
    c = app.test_client()
    assert signup(c, "a@example.com", password="short").status_code == 400
    assert signup(c, "not an email!").status_code == 400  # not an email, and not a valid username
    assert signup(c, "a@example.com", role="admin").status_code == 400
    assert signup(c, "a@example.com").status_code == 302
    r = signup(app.test_client(), "A@example.com")
    assert r.status_code == 400 and "already exists" in r.get_data(as_text=True)


def test_signin_signout(app):
    c = app.test_client()
    signup(c, "t@example.com", "teacher")
    signout(c)
    assert c.get("/teach/").status_code == 302
    bad = c.post("/account/signin", data={"email": "t@example.com", "password": "wrongpass1"})
    assert bad.status_code == 401 and "incorrect" in bad.get_data(as_text=True)
    ok = c.post("/account/signin", data={"email": "T@example.com", "password": "password123"})
    assert ok.status_code == 302 and ok.headers["Location"].endswith("/teach/")
    assert c.get("/teach/").status_code == 200


def test_signin_next_is_local_only(app):
    c = app.test_client()
    signup(c, "l@example.com")
    signout(c)
    r = c.post("/account/signin?next=//evil.example/x", data={"email": "l@example.com", "password": "password123"})
    assert r.headers["Location"] == "/"
    signout(c)
    r = c.post("/account/signin?next=/me/", data={"email": "l@example.com", "password": "password123"})
    assert r.headers["Location"].endswith("/me/")


def test_signout_requires_post_and_csrf(app, tmp_path):
    strict = create_app({"TESTING": True, "SECRET_KEY": "t", "DATABASE_PATH": str(tmp_path / "s.db")})
    c = strict.test_client()
    assert c.get("/account/signout").status_code == 405
    assert c.post("/account/signup", data={"name": "x", "email": "x@example.com", "password": "password123"}).status_code == 400


# --- access control -----------------------------------------------------------

def test_anonymous_redirected_to_signin(app):
    c = app.test_client()
    for url in ("/me/", "/teach/", "/teach/disputes"):
        r = c.get(url)
        assert r.status_code == 302 and "/account/signin" in r.headers["Location"]


def test_learner_cannot_open_teacher_pages(classroom):
    _, learner, class_id, _ = classroom
    for url in ("/teach/", f"/teach/classes/{class_id}", f"/teach/classes/{class_id}/results.csv", "/teach/disputes"):
        assert learner.get(url).status_code == 403
    assert learner.post("/teach/classes", data={"name": "x"}).status_code == 403
    assert learner.post(f"/teach/classes/{class_id}/assignments", data={}).status_code == 403


def test_teacher_cannot_open_learner_pages_or_other_classes(app, classroom):
    teacher, _, class_id, _ = classroom
    assert teacher.get("/me/").status_code == 403
    other = app.test_client()
    signup(other, "other@example.com", "teacher")
    assert other.get(f"/teach/classes/{class_id}").status_code == 404
    assert other.get(f"/teach/classes/{class_id}/results.csv").status_code == 404
    assert other.post(f"/teach/classes/{class_id}/scope", data={"grade": "10"}).status_code == 404


# --- classes and attempts -----------------------------------------------------

def test_class_join_code(app, classroom):
    teacher, learner, class_id, code = classroom
    assert re.fullmatch(r"[A-HJ-NP-Z2-9]{8}", code)
    assert len(query(app, "SELECT * FROM memberships WHERE class_id = ?", (class_id,))) == 1
    assert "12A Accounting" in learner.get("/me/").get_data(as_text=True)
    assert code in teacher.get("/teach/").get_data(as_text=True)
    r = learner.post("/me/join", data={"code": "NOPE1234"}, follow_redirects=True)
    assert "No class has that join code" in r.get_data(as_text=True)
    learner.post("/me/join", data={"code": code})  # joining twice is harmless
    assert len(query(app, "SELECT * FROM memberships")) == 1


def test_anonymous_attempt_not_saved(app):
    c = app.test_client()
    r = c.post("/drill/plat_fake?seed=5", data={"a": "1"})
    assert r.status_code == 200 and "2 / 5" in r.get_data(as_text=True)
    assert "save your progress" in r.get_data(as_text=True)
    assert query(app, "SELECT * FROM attempts") == []


def test_teacher_attempt_not_saved(app, classroom):
    teacher = classroom[0]
    teacher.post("/drill/plat_fake?seed=5", data={})
    assert query(app, "SELECT * FROM attempts") == []


def test_learner_attempt_saved_with_items(app, classroom):
    learner = classroom[1]
    html = learner.post("/drill/plat_fake?seed=77", data={"a": "1"}).get_data(as_text=True)
    assert "Saved to your progress" in html and 'name="item_key"' in html
    a = query(app, "SELECT * FROM attempts")[0]
    assert (a["drill_id"], a["seed"], a["awarded"], a["available"]) == ("plat_fake", 77, 2, 5)
    assert a["created_at"]
    items = query(app, "SELECT item_key, awarded, available, codes FROM attempt_items ORDER BY id")
    assert [tuple(i) for i in items] == [("a", 2, 2, CORRECT), ("b", 0, 3, SIDE_REVERSED)]


def test_learner_dashboard(classroom):
    learner = classroom[1]
    learner.post("/drill/plat_fake?seed=1", data={})
    learner.post("/drill/plat_fake?seed=2", data={})
    html = learner.get("/me/").get_data(as_text=True)
    assert "Progress by grade and topic" in html and "Plat topic" in html and "4 / 10" in html and "40%" in html
    assert "Recent attempts" in html and "Platform fake drill" in html
    assert "My mistakes" in html and MESSAGES[SIDE_REVERSED] in html and "(2)" in html
    assert 'href="/drill/plat_fake"' in html and "Retry with new figures" in html


# --- teacher tools ------------------------------------------------------------

def test_assignment_and_results(app, classroom):
    teacher, learner, class_id, _ = classroom
    r = teacher.post(f"/teach/classes/{class_id}/assignments", data={"drill_id": "plat_fake", "due_date": "2027-03-01"})
    assert r.status_code == 303
    assert teacher.post(f"/teach/classes/{class_id}/assignments", data={"drill_id": "nope", "due_date": "2027-03-01"}).status_code == 303
    assert teacher.post(f"/teach/classes/{class_id}/assignments", data={"drill_id": "plat_fake", "due_date": "soon"}).status_code == 303
    assert len(query(app, "SELECT * FROM assignments")) == 1
    html = learner.get("/me/").get_data(as_text=True)
    assert "Assigned work" in html and "2027-03-01" in html and "Not done yet" in html
    learner.post("/drill/plat_fake?seed=3", data={})
    assert "40%" in learner.get("/me/").get_data(as_text=True)
    page = teacher.get(f"/teach/classes/{class_id}").get_data(as_text=True)
    assert "Lerato" in page and "Platform fake drill" in page and "40%" in page and "2027-03-01" in page


def test_csv_export(app, classroom):
    teacher, learner, class_id, _ = classroom
    evil = app.test_client()
    signup(evil, "evil@example.com", name="=HYPERLINK(1)")
    code = query(app, "SELECT join_code FROM classes")[0]["join_code"]
    evil.post("/me/join", data={"code": code})
    evil.post("/drill/plat_other?seed=1", data={})
    learner.post("/drill/plat_fake?seed=3", data={})
    r = teacher.get(f"/teach/classes/{class_id}/results.csv")
    assert r.status_code == 200 and r.mimetype == "text/csv"
    assert "attachment" in r.headers["Content-Disposition"]
    rows = list(csv.DictReader(io.StringIO(r.get_data(as_text=True))))
    lerato = [x for x in rows if x["learner"] == "Lerato"][0]
    assert (lerato["drill_id"], lerato["attempts"], lerato["best_percent"]) == ("plat_fake", "1", "40")
    assert any(x["learner"] == "'=HYPERLINK(1)" for x in rows)


def test_dispute_flow(app, classroom):
    teacher, learner, _, _ = classroom
    learner.post("/drill/plat_fake?seed=9", data={})
    attempt_id = query(app, "SELECT id FROM attempts")[0]["id"]
    assert learner.post(f"/me/attempts/{attempt_id}/dispute", data={"item_key": "zzz", "comment": "x"}).status_code == 404
    r = learner.post(f"/me/attempts/{attempt_id}/dispute", data={"item_key": "b", "comment": "My entry was right."})
    assert r.status_code == 303
    page = teacher.get("/teach/disputes").get_data(as_text=True)
    assert "My entry was right." in page and "Lerato" in page and "Amount B" in page
    assert "1 open" in teacher.get("/teach/").get_data(as_text=True)
    dispute_id = query(app, "SELECT id FROM disputes")[0]["id"]

    stranger = app.test_client()
    signup(stranger, "stranger@example.com", "teacher")
    assert "My entry was right." not in stranger.get("/teach/disputes").get_data(as_text=True)
    assert stranger.post(f"/teach/disputes/{dispute_id}/resolve", data={}).status_code == 404
    assert learner.post(f"/teach/disputes/{dispute_id}/resolve", data={}).status_code == 403

    teacher.post(f"/teach/disputes/{dispute_id}/resolve", data={"note": "Agreed, mark changed."})
    d = query(app, "SELECT status, teacher_note, resolved_at FROM disputes")[0]
    assert d["status"] == "resolved" and d["teacher_note"] == "Agreed, mark changed." and d["resolved_at"]
    assert "My entry was right." not in teacher.get("/teach/disputes").get_data(as_text=True)
    assert "My entry was right." in teacher.get("/teach/disputes?status=resolved").get_data(as_text=True)
    assert "Agreed, mark changed." in learner.get("/me/").get_data(as_text=True)


def test_other_learner_cannot_dispute_my_attempt(app, classroom):
    learner = classroom[1]
    learner.post("/drill/plat_fake?seed=9", data={})
    attempt_id = query(app, "SELECT id FROM attempts")[0]["id"]
    other = app.test_client()
    signup(other, "o@example.com")
    assert other.post(f"/me/attempts/{attempt_id}/dispute", data={"item_key": "b", "comment": "x"}).status_code == 404


def test_exam_scope_shows_first(app, classroom):
    teacher, learner, class_id, _ = classroom
    assert "In your exam scope" not in learner.get("/").get_data(as_text=True)
    teacher.post(f"/teach/classes/{class_id}/scope", data={"grade": ["12", "99"], "paper": "2"})
    assert {(r["kind"], r["value"]) for r in query(app, "SELECT kind, value FROM class_scope")} == {("grade", "12"), ("paper", "2")}
    html = learner.get("/").get_data(as_text=True)
    scope_part = html.split("In your exam scope")[1].split("Grade 10")[0]
    assert "Other fake drill" in scope_part and "Platform fake drill" not in scope_part
    assert html.index("In your exam scope") < html.index("<h2>Grade 10</h2>")
    assert "In your exam scope" in learner.get("/me/").get_data(as_text=True)
    page = teacher.get(f"/teach/classes/{class_id}").get_data(as_text=True)
    assert 'value="12" checked' in page
    teacher.post(f"/teach/classes/{class_id}/scope", data={"topic": "Plat topic"})
    scope_part = learner.get("/").get_data(as_text=True).split("In your exam scope")[1].split("Grade 10")[0]
    assert "Platform fake drill" in scope_part and "Other fake drill" not in scope_part
