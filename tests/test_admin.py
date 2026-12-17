"""First teacher is admin; later teachers wait for approval; admin resets passwords; templates delete."""
import re
import sqlite3

import pytest

from app import create_app


@pytest.fixture
def app(tmp_path):
    return create_app({"TESTING": True, "WTF_CSRF_ENABLED": False, "SECRET_KEY": "t",
                       "DATABASE_PATH": str(tmp_path / "t.db"), "TEMPLATES_DIR": str(tmp_path / "tpl")})


def signup(c, email, role, password="password123"):
    return c.post("/account/signup", data={"name": email.split("@")[0], "email": email,
                                           "password": password, "role": role})


def signin(c, email, password="password123"):
    return c.post("/account/signin", data={"email": email, "password": password})


def test_first_teacher_admin_others_need_approval(app):
    admin, other, learner = app.test_client(), app.test_client(), app.test_client()
    signup(admin, "boss@example.com", "teacher")
    assert admin.get("/admin/").status_code == 200

    r = signup(other, "new@example.com", "teacher")
    assert "/account/signin" in r.headers["Location"]
    assert signin(other, "new@example.com").status_code == 401
    assert other.get("/teach/").status_code in (302, 401, 403)
    assert "new@example.com" in admin.get("/admin/").get_data(as_text=True)

    uid = sqlite3.connect(app.config["DATABASE_PATH"]).execute(
        "SELECT id FROM users WHERE email='new@example.com'").fetchone()[0]
    assert admin.post(f"/admin/users/{uid}/approve").status_code == 302
    assert signin(other, "new@example.com").status_code == 302
    assert other.get("/admin/").status_code == 403          # approved teacher is not admin

    signup(learner, "kid@example.com", "learner")           # learners need no approval
    assert learner.get("/me/").status_code == 200
    assert learner.get("/admin/").status_code == 403
    assert app.test_client().get("/admin/").status_code == 302


def test_reject_and_password_reset(app):
    admin, other = app.test_client(), app.test_client()
    signup(admin, "boss@example.com", "teacher")
    signup(other, "kid@example.com", "learner")
    signup(app.test_client(), "spam@example.com", "teacher")
    db = sqlite3.connect(app.config["DATABASE_PATH"])
    spam = db.execute("SELECT id FROM users WHERE email='spam@example.com'").fetchone()[0]
    kid = db.execute("SELECT id FROM users WHERE email='kid@example.com'").fetchone()[0]
    assert admin.post(f"/admin/users/{kid}/reject").status_code == 400   # only waiting sign-ups
    admin.post(f"/admin/users/{spam}/reject")
    assert db.execute("SELECT 1 FROM users WHERE id=?", (spam,)).fetchone() is None

    page = admin.post(f"/admin/users/{kid}/reset", follow_redirects=True).get_data(as_text=True)
    temp = re.search(r"kid@example.com: (\S+)", page).group(1)
    assert signin(app.test_client(), "kid@example.com").status_code == 401
    assert signin(app.test_client(), "kid@example.com", temp).status_code == 302


def test_old_database_gets_an_admin(tmp_path):
    path = tmp_path / "old.db"
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT NOT NULL UNIQUE, name TEXT NOT NULL,"
                 " password_hash TEXT NOT NULL, role TEXT NOT NULL, created_at TEXT NOT NULL)")
    conn.execute("INSERT INTO users VALUES (1,'a@x.com','A','h','learner','2026'), (2,'t@x.com','T','h','teacher','2026')")
    conn.commit()
    conn.close()
    create_app({"TESTING": True, "SECRET_KEY": "t", "DATABASE_PATH": str(path)})
    rows = sqlite3.connect(path).execute("SELECT email, is_admin, approved FROM users ORDER BY id").fetchall()
    assert rows == [("a@x.com", 0, 1), ("t@x.com", 1, 1)]


def test_teacher_deletes_template(app, tmp_path):
    from ledgerdrills.drills import DRILLS
    from tests.test_templates import _form, good
    c = app.test_client()
    signup(c, "boss@example.com", "teacher")
    assert c.post("/teach/templates", data=_form(good())).status_code == 302
    assert "tpl-credit-buys" in DRILLS
    assert c.post("/teach/templates/credit-buys/delete").status_code == 302
    assert "tpl-credit-buys" not in DRILLS and not (tmp_path / "tpl" / "credit-buys.json").exists()
    assert c.post("/teach/templates/credit-buys/delete").status_code == 404
