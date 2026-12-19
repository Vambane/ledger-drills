"""The Course map look: mastery levels, today's set, the course page and the step-by-step drill.

Like points and badges, mastery and today's set only read saved attempts: they never change a mark.
"""
from __future__ import annotations

import pytest

from app import game
from ledgerdrills import drills as drills_pkg
from tests.test_game import att
from tests.test_platform import FakeDrill, OtherDrill, signup


@pytest.fixture
def app(monkeypatch, tmp_path):
    monkeypatch.setitem(drills_pkg.DRILLS, FakeDrill.id, FakeDrill())
    monkeypatch.setitem(drills_pkg.DRILLS, OtherDrill.id, OtherDrill())
    from app import create_app
    return create_app({
        "TESTING": True, "WTF_CSRF_ENABLED": False, "SECRET_KEY": "test",
        "DATABASE_PATH": str(tmp_path / "course.db"),
    })


# --- mastery rules -----------------------------------------------------------------

def test_mastery_levels_from_best_score_and_full_marks():
    levels = game.drill_mastery([
        att("low", 2, 5, "2026-12-01T08:00:00+00:00"),
        att("solid", 4, 5, "2026-12-01T08:00:00+00:00"),
        att("once", 5, 5, "2026-12-01T08:00:00+00:00"),
        att("twice", 5, 5, "2026-12-01T08:00:00+00:00"),
        att("twice", 3, 5, "2026-12-02T08:00:00+00:00"),
        att("twice", 5, 5, "2026-12-03T08:00:00+00:00"),
        att("zero", 0, 0, "2026-12-01T08:00:00+00:00"),
    ])
    assert levels["low"]["key"] == "getting_there"
    assert levels["solid"]["key"] == "solid"
    assert levels["once"]["key"] == "solid"          # full marks once is not yet Mastered
    assert levels["twice"]["key"] == "mastered"
    assert levels["zero"]["key"] == "getting_there"  # tried, nothing to mark: still counts as started
    assert "never" not in levels


def test_group_mastery_averages_steps_and_counts_untried_drills():
    levels = {"a": game.MASTERY_INFO["mastered"], "b": game.MASTERY_INFO["mastered"]}
    assert game.mastery_of(["a", "b"], levels)["key"] == "mastered"
    assert game.mastery_of(["a", "b", "c"], levels)["key"] == "solid"           # (4 + 4 + 0) / 3
    assert game.mastery_of(["a", "c", "d"], levels)["key"] == "getting_there"   # (4 + 0 + 0) / 3
    assert game.mastery_of(["c"], levels)["key"] == "not_started"
    assert game.mastery_of([], levels)["key"] == "not_started"


# --- today's set --------------------------------------------------------------------

def test_todays_set_picks_a_weak_spot_a_near_miss_and_something_new(monkeypatch):
    fakes = {d.id: d for d in (FakeDrill(), OtherDrill())}

    class Third(FakeDrill):
        id = "plat_third"
        title = "Third fake drill"
    fakes[Third.id] = Third()
    monkeypatch.setattr(game, "DRILLS", fakes)
    picks = game.todays_set([
        att(FakeDrill.id, 1, 5, "2026-12-01T08:00:00+00:00"),
        att(OtherDrill.id, 4, 5, "2026-12-01T09:00:00+00:00"),
    ])
    assert [(p["drill"].id, p["kind"]) for p in picks] == [
        (FakeDrill.id, "weak"), (OtherDrill.id, "keep"), (Third.id, "new"),
    ]
    assert picks[0]["reason"] == "Your best so far is 20%. One more go."


def test_todays_set_for_a_new_learner_starts_with_the_lowest_grade(monkeypatch):
    monkeypatch.setattr(game, "DRILLS", {d.id: d for d in (FakeDrill(), OtherDrill())})
    picks = game.todays_set([])
    assert [p["drill"].grade for p in picks] == [11, 12]
    assert all(p["kind"] == "new" for p in picks)


def test_todays_set_does_not_change_marks():
    rows = [att("d1", 2, 5, "2026-12-01T08:00:00+00:00")]
    before = [dict(r) for r in rows]
    game.todays_set(rows)
    assert rows == before


# --- pages --------------------------------------------------------------------------

def test_course_page_shows_todays_set_and_mastery_for_a_learner(app):
    c = app.test_client()
    signup(c, "lerato@example.com", name="Lerato Mokoena")
    c.post(f"/drill/{FakeDrill.id}?seed=1", data={})        # 2 / 5
    html = c.get("/").get_data(as_text=True)
    assert "Hello, Lerato" in html and "Today's set" in html
    assert "Fix a weak spot:" in html and "Your best so far is 40%." in html
    assert 'class="mastery m-getting_there"' in html
    assert "Start today's set" in html


def test_course_page_for_visitors_has_no_mastery_bars(app):
    html = app.test_client().get("/").get_data(as_text=True)
    assert "Start here" in html and "Practice drills" in html
    assert 'class="mastery ' not in html


def test_stylesheet_fonts_and_script_are_served_locally(app):
    c = app.test_client()
    html = c.get("/").get_data(as_text=True)
    assert "fonts.googleapis.com" not in html and "/static/app.js" in html
    css = c.get("/static/style.css").get_data(as_text=True)
    assert 'url("fonts/source-sans-3-latin.woff2")' in css
    assert c.get("/static/fonts/source-sans-3-latin.woff2").status_code == 200
    assert c.get("/static/app.js").status_code == 200


def test_results_page_lists_each_item_as_a_step(app):
    c = app.test_client()
    signup(c, "lerato@example.com", name="Lerato")
    html = c.post(f"/drill/{FakeDrill.id}?seed=1", data={}).get_data(as_text=True)
    assert html.count("data-step-to=") == 2 and html.count("data-step ") + html.count("data-step>") >= 2
    assert "Show all marks" in html


def test_topic_anchors_are_unique_when_a_topic_spans_two_terms():
    from ledgerdrills.drills import DRILLS
    from app.routes import course_map
    anchors = [tp["anchor"] for c in course_map({}) for t in c["terms"] for tp in t["topics"]]
    assert len(anchors) == len(set(anchors))
    assert len({d.topic for d in DRILLS.values() if d.grade == 11 and d.topic == "Partnerships"}) == 1


def test_topics_with_the_same_slug_get_distinct_anchors(monkeypatch):
    from app import routes

    class Plus(FakeDrill):
        id, grade, topic = "slug_a", 10, "A+B"

    class Space(FakeDrill):
        id, grade, topic = "slug_b", 10, "A B"
    monkeypatch.setattr(routes, "DRILLS", {d.id: d for d in (Plus(), Space())})
    anchors = [tp["anchor"] for c in routes.course_map({}) for t in c["terms"] for tp in t["topics"]]
    assert sorted(anchors) == ["g10-t0-a-b", "g10-t0-a-b-2"]
