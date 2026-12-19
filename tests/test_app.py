"""Flask app tests with fake drills, independent of the real drills and marker."""
from __future__ import annotations

import pytest

from app import create_app
from ledgerdrills import drills as drills_pkg
from ledgerdrills.drills.base import Question
from ledgerdrills.marking import CORRECT, MESSAGES, SIDE_REVERSED, ItemResult, MarkResult


class FakeJournal:
    id = "fake_journal"
    grade = 10
    paper = 1
    topic = "Fake journals"
    title = "Fake journal drill"

    def generate(self, seed: int) -> Question:
        return Question(
            drill_id=self.id, seed=seed, title=self.title, grade=self.grade, paper=self.paper,
            topic=self.topic, instructions="Journalise each transaction.",
            facts=[("Opening bank", f"R{seed}")], form="journal",
            transactions=["Sold goods for cash", "Paid salaries"],
            accounts=["bank", "sales", "salaries"],
            model_answer=[("1", "Bank / Sales R100,00")],
        )

    def mark(self, question, form):
        self.last_form = dict(form)
        return MarkResult(items=[
            ItemResult("row1", "Transaction 1", 3, 3, [CORRECT], "Bank / Sales R100,00", "Bank / Sales R100,00"),
            ItemResult("row2", "Transaction 2", 1, 3, [SIDE_REVERSED], "Salaries / Bank R50,00", "Bank / Salaries R50,00"),
        ])


class FakeFields:
    id = "fake_fields"
    grade = 12
    paper = 2
    topic = "Fake ratios"
    title = "Fake fields drill"

    def generate(self, seed: int) -> Question:
        return Question(
            drill_id=self.id, seed=seed, title=self.title, grade=self.grade, paper=self.paper,
            topic=self.topic, instructions="Calculate.", facts=[], form="fields",
            fields=[("gross_profit", "Gross profit"), ("net_profit", "Net profit")],
        )

    def mark(self, question, form):
        return MarkResult(items=[ItemResult("gross_profit", "Gross profit", 2, 2, [CORRECT], "R10,00", "R10,00")])


@pytest.fixture
def fakes(monkeypatch):
    journal, fields = FakeJournal(), FakeFields()
    monkeypatch.setitem(drills_pkg.DRILLS, journal.id, journal)
    monkeypatch.setitem(drills_pkg.DRILLS, fields.id, fields)
    return journal, fields


@pytest.fixture
def client(fakes):
    app = create_app({"TESTING": True, "WTF_CSRF_ENABLED": False, "SECRET_KEY": "test"})
    return app.test_client()


def test_healthz(client):
    r = client.get("/healthz")
    assert r.status_code == 200 and r.data == b"ok"


def test_index_lists_drills_by_grade(client):
    r = client.get("/learn")
    html = r.get_data(as_text=True)
    assert r.status_code == 200
    for text in ("Grade 10", "Grade 11", "Grade 12", "Fake journal drill", "Fake fields drill", "Paper 2", "Fake ratios"):
        assert text in html


def test_unknown_drill_404(client):
    assert client.get("/drill/nope").status_code == 404
    assert client.get("/drill/nope?seed=1").status_code == 404


def test_bad_seed_404(client):
    assert client.get("/drill/fake_journal?seed=abc").status_code == 404
    assert client.post("/drill/fake_journal?seed=abc").status_code == 404


def test_redirects_to_seed(client):
    r = client.get("/drill/fake_journal")
    assert r.status_code == 302
    assert "/drill/fake_journal?seed=" in r.headers["Location"]


def test_journal_question_shows_grid(client):
    html = client.get("/drill/fake_journal?seed=42").get_data(as_text=True)
    for name in ("debit_0", "credit_0", "amount_0", "debit_1", "credit_1", "amount_1"):
        assert f'name="{name}"' in html
    assert "Sold goods for cash" in html and "Salaries and wages" in html and "R42" in html
    assert 'inputmode="decimal"' in html and 'name="csrf_token"' in html


def test_fields_question_shows_inputs(client):
    html = client.get("/drill/fake_fields?seed=7").get_data(as_text=True)
    assert 'name="gross_profit"' in html and 'name="net_profit"' in html and "Net profit" in html


def test_post_shows_score_and_messages(client, fakes):
    r = client.post("/drill/fake_journal?seed=42", data={"debit_0": "bank", "credit_0": "sales", "amount_0": "100"})
    html = r.get_data(as_text=True)
    assert r.status_code == 200
    assert "4 / 6" in html
    assert MESSAGES[CORRECT] in html and MESSAGES[SIDE_REVERSED] in html
    assert "Salaries / Bank R50,00" in html and "Model answer" in html
    assert "Try again with the same figures" in html and "New figures" in html
    assert fakes[0].last_form["debit_0"] == "bank"


def test_csrf_enforced_when_enabled(fakes):
    app = create_app({"TESTING": True, "SECRET_KEY": "test"})
    assert app.test_client().post("/drill/fake_journal?seed=1", data={}).status_code == 400


def test_missing_secret_key_fails_in_production(monkeypatch):
    monkeypatch.delenv("SECRET_KEY", raising=False)
    monkeypatch.delenv("FLASK_DEBUG", raising=False)
    with pytest.raises(RuntimeError):
        create_app()
