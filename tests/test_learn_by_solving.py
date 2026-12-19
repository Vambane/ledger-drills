"""The "learn by solving" drill page: one question at a time with an instant check.

The check route marks one answer without saving anything; the final score still comes
from marking the whole form.
"""
from __future__ import annotations

import re

import pytest

from app import create_app
from app.routes import CARD_LIMIT, _side_reason
from ledgerdrills.accounts import CHART
from ledgerdrills.drills import DRILLS
from ledgerdrills.marking import CORRECT, OWN_FIGURE

JOURNAL_IDS = [d.id for d in DRILLS.values() if d.generate(1).form == "journal"]
FIELD_IDS = [d.id for d in DRILLS.values() if d.generate(1).form == "fields"]


@pytest.fixture
def client(tmp_path):
    app = create_app({"TESTING": True, "WTF_CSRF_ENABLED": False, "SECRET_KEY": "test",
                      "DATABASE_PATH": str(tmp_path / "solve.db")})
    return app.test_client()


def check(client, drill_id, seed, **data):
    r = client.post(f"/drill/{drill_id}/check?seed={seed}", data=data)
    assert r.status_code == 200, r.get_data(as_text=True)
    return r.get_json()


@pytest.mark.parametrize("drill_id", JOURNAL_IDS)
def test_each_journal_part_has_exactly_one_right_account(client, drill_id):
    q = DRILLS[drill_id].generate(11)
    for i in range(len(q.transactions)):
        for part in ("debit", "credit"):
            right = [a for a in q.accounts if check(client, drill_id, 11, step=i, part=part, value=a)["ok"]]
            assert len(right) == 1, (drill_id, i, part, right)
            answer = check(client, drill_id, 11, step=i, part=part, value=right[0])
            assert answer["expected"] == CHART[right[0]].name and answer["why"]


@pytest.mark.parametrize("drill_id", JOURNAL_IDS)
def test_journal_amount_check_matches_the_final_marking(client, drill_id):
    drill = DRILLS[drill_id]
    q = drill.generate(5)
    wrong = check(client, drill_id, 5, step=0, part="amount", value="1")
    assert wrong["ok"] is False and wrong["expected"].startswith("R")
    right = check(client, drill_id, 5, step=0, part="amount", value=wrong["expected"])
    assert right["ok"] is True
    # The amount the check accepts is the one the final marking accepts.
    debit = [a for a in q.accounts if check(client, drill_id, 5, step=0, part="debit", value=a)["ok"]][0]
    credit = [a for a in q.accounts if check(client, drill_id, 5, step=0, part="credit", value=a)["ok"]][0]
    item = drill.mark(q, {"debit_0": debit, "credit_0": credit, "amount_0": wrong["expected"]}).items[0]
    assert item.awarded == item.available


def test_swapped_sides_get_a_plain_explanation(client):
    drill_id = "g10-credit-journals"
    q = DRILLS[drill_id].generate(3)
    credit = [a for a in q.accounts if check(client, drill_id, 3, step=0, part="credit", value=a)["ok"]][0]
    result = check(client, drill_id, 3, step=0, part="debit", value=credit)
    assert result["ok"] is False and "credited here" in result["why"]


@pytest.mark.parametrize("drill_id", FIELD_IDS)
def test_field_check_accepts_the_model_answer(client, drill_id):
    drill = DRILLS[drill_id]
    q = drill.generate(9)
    items = {it.key: it for it in drill.mark(q, {}).items}
    key = q.fields[0][0]
    if key not in items:
        pytest.skip("this drill marks its fields under other keys")
    answers = {k: "" for k, _ in q.fields}
    expected = items[key].expected
    # Type an amount as a learner would, without its unit; pick an option exactly.
    answers[key] = expected if key in q.choices else re.sub(r"[^\dR,.\- ]", "", expected).strip()
    result = check(client, drill_id, 9, field=key, **answers)
    assert result["ok"] is True
    marked = {it.key: it for it in drill.mark(q, answers).items}[key]
    assert set(marked.codes) & {CORRECT, OWN_FIGURE}


def test_a_percentage_typed_with_its_sign_is_marked_right(client):
    """33,33% and 33,33 mean the same answer, in the instant check and in the final marking."""
    drill_id = "g11-partnership-ratios"
    drill = DRILLS[drill_id]
    q = drill.generate(9)
    key = q.fields[0][0]
    expected = {it.key: it for it in drill.mark(q, {}).items}[key].expected
    assert expected.endswith("%")
    answers = {k: "" for k, _ in q.fields}
    answers[key] = expected                      # e.g. "33,33%", exactly as the app shows it
    assert check(client, drill_id, 9, field=key, **answers)["ok"] is True
    marked = {it.key: it for it in drill.mark(q, answers).items}[key]
    assert CORRECT in marked.codes


@pytest.mark.parametrize("drill_id", FIELD_IDS)
def test_every_answer_typed_as_the_app_shows_it_is_marked_right(drill_id):
    """A learner who types the answer with its unit (R, %, : 1, times, days) gets the mark."""
    drill = DRILLS[drill_id]
    q = drill.generate(13)
    model = {it.key: it.expected for it in drill.mark(q, {}).items}
    answers = {k: model[k] for k, _ in q.fields if k in model}
    if not answers:
        pytest.skip("this drill marks its fields under other keys")
    for it in drill.mark(q, answers).items:
        if it.key in answers:
            assert set(it.codes) & {CORRECT, OWN_FIGURE}, (drill_id, it.key, answers[it.key], it.codes)


def test_check_rejects_bad_input(client):
    drill_id = JOURNAL_IDS[0]
    assert client.post(f"/drill/{drill_id}/check?seed=1", data={"step": "99", "part": "debit"}).status_code == 400
    assert client.post(f"/drill/{drill_id}/check?seed=1", data={"step": "0", "part": "nope"}).status_code == 400
    assert client.post(f"/drill/{drill_id}/check?seed=1", data={"step": "x", "part": "debit"}).status_code == 400
    assert client.post(f"/drill/{drill_id}/check", data={}).status_code == 404
    assert client.post(f"/drill/{FIELD_IDS[0]}/check?seed=1", data={"field": "nope"}).status_code == 400


def test_check_needs_the_csrf_token_when_enabled(tmp_path):
    app = create_app({"TESTING": True, "SECRET_KEY": "test", "DATABASE_PATH": str(tmp_path / "c.db")})
    r = app.test_client().post(f"/drill/{JOURNAL_IDS[0]}/check?seed=1", data={"step": "0", "part": "debit", "value": "bank"})
    assert r.status_code == 400


def test_checks_are_not_saved_as_attempts(client):
    from app.db import get_db
    r = client.post("/account/signup", data={"name": "Lerato", "email": "lerato@example.com",
                                             "password": "password123", "role": "learner"})
    assert r.status_code in (200, 302)
    drill_id = JOURNAL_IDS[0]
    for value in ("bank", "sales", "capital"):
        check(client, drill_id, 2, step=0, part="debit", value=value)
    with client.application.app_context():
        assert get_db().execute("SELECT COUNT(*) FROM attempts").fetchone()[0] == 0
        assert get_db().execute("SELECT COUNT(*) FROM users").fetchone()[0] == 1
    client.post(f"/drill/{drill_id}?seed=2", data={})
    with client.application.app_context():
        assert get_db().execute("SELECT COUNT(*) FROM attempts").fetchone()[0] == 1


def test_journal_page_asks_one_question_per_part(client):
    small = next(i for i in JOURNAL_IDS if len(DRILLS[i].generate(4).accounts) <= CARD_LIMIT)
    html = client.get(f"/drill/{small}?seed=4").get_data(as_text=True)
    assert "data-solve" in html and f"/drill/{small}/check?seed=4" in html
    assert "Which account is debited?" in html and "Which account is credited?" in html
    assert "What amount goes on each side?" in html
    assert 'type="radio" name="debit_0"' in html and 'class="choice"' in html
    assert "Mark my answer" in html and "New figures" in html
    big = next(i for i in JOURNAL_IDS if len(DRILLS[i].generate(4).accounts) > CARD_LIMIT)
    html = client.get(f"/drill/{big}?seed=4").get_data(as_text=True)
    assert '<select name="debit_0"' in html


def test_side_reasons_read_correctly():
    assert _side_reason("bank", "credit") == "Bank is an asset. It decreases on the credit side."
    assert _side_reason("salaries", "debit") == "Salaries and wages is an expense. It increases on the debit side."
    assert _side_reason("capital", "credit") == "Capital is part of owner's equity. It increases on the credit side."
    assert _side_reason("drawings", "debit") == "Drawings is a negative owner's equity account. It increases on the debit side."
    assert _side_reason("acc_dep_equipment", "credit").endswith("It increases on the credit side.")
