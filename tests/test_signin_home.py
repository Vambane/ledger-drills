"""The home page is the sign-in page for visitors who are not signed in.

Signed-in people still land on the course at "/". The course itself is at /learn for
everyone, so drills still work without an account, and sign up stays its own page.
"""
from __future__ import annotations

import pytest

from app import create_app


@pytest.fixture
def app(tmp_path):
    return create_app({"TESTING": True, "WTF_CSRF_ENABLED": False, "SECRET_KEY": "test",
                       "DATABASE_PATH": str(tmp_path / "home.db")})


def _signup(client, login="thandi.m", role="learner"):
    return client.post("/account/signup", data={"name": "Thandi", "email": login, "password": "password123",
                                                "role": role})


def test_visitors_land_on_the_sign_in_page(app):
    r = app.test_client().get("/")
    html = r.get_data(as_text=True)
    assert r.status_code == 200
    assert '<h1 id="signin-title">Sign in</h1>' in html and "Welcome to Ledger drills" in html
    assert 'action="/account/signin"' in html and 'name="email"' in html and 'name="password"' in html
    assert 'href="/account/signup"' in html and 'href="/learn"' in html and "Practise without an account" in html
    assert 'class="path"' not in html                     # no course on the home page for visitors


def test_the_course_stays_open_to_everyone_at_learn(app):
    html = app.test_client().get("/learn").get_data(as_text=True)
    assert "<h2>Grade 10</h2>" in html and 'class="path"' in html and "Create a free account" in html
    assert 'href="/learn" aria-current="page">Learn' in html


def test_sign_in_from_the_home_page_then_home_is_the_course(app):
    c = app.test_client()
    _signup(c)
    signed_out = c.post("/account/signout")
    assert signed_out.headers["Location"].endswith("/")
    home = c.get("/").get_data(as_text=True)
    assert "You have signed out." in home and 'action="/account/signin"' in home
    r = c.post("/account/signin", data={"email": "thandi.m", "password": "password123"})
    assert r.status_code == 302
    html = c.get("/").get_data(as_text=True)
    assert 'class="path"' in html and "Today's set" in html and 'id="signin-title"' not in html
    assert 'href="/learn" aria-current="page">Learn' in html


def test_a_wrong_password_from_home_shows_the_error_on_the_sign_in_page(app):
    c = app.test_client()
    _signup(app.test_client())
    r = c.post("/account/signin", data={"email": "thandi.m", "password": "nope-nope"})
    assert r.status_code == 401 and "incorrect" in r.get_data(as_text=True)


def test_sign_in_keeps_where_you_were_going(app):
    html = app.test_client().get("/account/signin?next=/me/").get_data(as_text=True)
    assert 'action="/account/signin?next=/me/"' in html
    c = app.test_client()
    _signup(app.test_client())
    r = c.post("/account/signin?next=/me/", data={"email": "thandi.m", "password": "password123"})
    assert r.headers["Location"].endswith("/me/")


def test_sign_up_is_still_its_own_page(app):
    html = app.test_client().get("/account/signup").get_data(as_text=True)
    assert 'id="signup-title">Create an account' in html and 'id="signin-title"' not in html
