"""Mock papers, with fake drills so the tests do not depend on which real drills exist."""
from __future__ import annotations

import random

import pytest

from app import create_app
from ledgerdrills import drills as drills_pkg
from ledgerdrills import mock
from ledgerdrills.curriculum import CAPS, CapsPlacement
from ledgerdrills.drills.base import Question
from ledgerdrills.marking import FieldSpec, mark_fields


class FakeFields:
    """n fields, one mark each; the answer to field k is seed + k."""

    def __init__(self, drill_id, topic, n, grade=12, paper=1):
        self.id, self.topic, self.n, self.grade, self.paper = drill_id, topic, n, grade, paper
        self.title = f"Fake {drill_id}"

    def specs(self, seed):
        from decimal import Decimal
        return [FieldSpec(f"f{k}", f"Field {k}", Decimal(seed + k)) for k in range(self.n)]

    def generate(self, seed):
        return Question(drill_id=self.id, seed=seed, title=self.title, grade=self.grade,
                        paper=self.paper, topic=self.topic, instructions="Calculate.",
                        facts=[("Seed", str(seed))], form="fields",
                        fields=[(s.key, s.label) for s in self.specs(seed)],
                        notes=f"Worked notes for {self.id}")

    def mark(self, question, form):
        return mark_fields(self.specs(question.seed), form)

    def full_answer(self, question, prefix=""):
        return {f"{prefix}{s.key}": str(s.model) for s in self.specs(question.seed)}


FAKES = [FakeFields("fk-a", "Topic term 3", 10), FakeFields("fk-b", "Topic term 1", 17),
         FakeFields("fk-c", "Topic term 2", 25), FakeFields("fk-d", "Topic term 1", 8),
         FakeFields("fk-other", "Other paper", 20, paper=2)]
TERMS = {"fk-a": 3, "fk-b": 1, "fk-c": 2, "fk-d": 1, "fk-other": 1}


@pytest.fixture
def registry(monkeypatch):
    reg = {d.id: d for d in FAKES}
    monkeypatch.setattr(drills_pkg, "DRILLS", reg)
    monkeypatch.setattr(mock, "DRILLS", reg)
    for d in FAKES:
        monkeypatch.setitem(CAPS, d.id, CapsPlacement(d.grade, TERMS[d.id], d.paper, d.topic, ("x",)))
    return reg


def _shape(p):
    return [(i.number, i.drill.id, i.question.seed, i.marks) for i in p.items]


def test_paper_reproducible_from_seed(registry):
    a, b = mock.build_paper(12, 1, 4242), mock.build_paper(12, 1, 4242)
    assert _shape(a) == _shape(b)
    assert any(_shape(mock.build_paper(12, 1, s)) != _shape(a) for s in range(1, 20))


def test_paper_independent_of_registration_order(registry, monkeypatch):
    before = _shape(mock.build_paper(12, 1, 7))
    rev = dict(reversed(list(registry.items())))
    monkeypatch.setattr(mock, "DRILLS", rev)
    assert _shape(mock.build_paper(12, 1, 7)) == before


def test_paper_shape(registry):
    for seed in range(30):
        p = mock.build_paper(12, 1, seed)
        assert 0 < p.marks <= 150
        assert p.marks >= 150 - 25            # fills close to the target
        assert all(i.drill.paper == 1 and i.drill.grade == 12 for i in p.items)
        assert len(p.sections) <= mock.MAX_SECTIONS
        terms = [CAPS[s.items[0].drill.id].term for s in p.sections]
        assert terms == sorted(terms)         # CAPS topic order
        assert p.minutes == round(p.marks * 0.8)


def test_marks_add_up_and_full_answers_score_full(registry):
    p = mock.build_paper(12, 1, 99)
    form = {}
    for item in p.items:
        form.update(item.drill.full_answer(item.question, item.prefix))
    result = mock.mark_paper(p, form)
    assert result.available == p.marks == sum(i.marks for i in p.items)
    assert result.awarded == result.available
    totals = result.section_totals()
    assert sum(a for a, _ in totals.values()) == result.awarded
    assert sum(m for _, m in totals.values()) == result.available


def test_answers_do_not_leak_between_questions(registry):
    p = mock.build_paper(12, 1, 5)
    first = p.items[0]
    result = mock.mark_paper(p, first.drill.full_answer(first.question, first.prefix))
    assert result.outcomes[0].result.awarded == first.marks
    assert result.awarded == first.marks


def test_empty_registry_gives_empty_paper(registry):
    p = mock.build_paper(10, 2, 1)
    assert p.sections == [] and p.marks == 0


@pytest.fixture
def client(registry, tmp_path):
    app = create_app({"TESTING": True, "WTF_CSRF_ENABLED": False, "SECRET_KEY": "t",
                      "TEMPLATES_DIR": str(tmp_path)})
    return app.test_client()


def test_routes_render_and_mark(client):
    assert client.get("/mock/").status_code == 200
    r = client.get("/mock/12/1")
    assert r.status_code == 302 and "seed=" in r.headers["Location"]
    r = client.get("/mock/12/1?seed=3&timer=1")
    html = r.get_data(as_text=True)
    assert r.status_code == 200 and 'id="timer"' in html and "Question 1" in html
    p = mock.build_paper(12, 1, 3)
    assert f'name="{p.items[0].prefix}f0"' in html
    form = {}
    for item in p.items:
        form.update(item.drill.full_answer(item.question, item.prefix))
    html = client.post("/mock/12/1?seed=3", data=form).get_data(as_text=True)
    assert f"{p.marks} / {p.marks}" in html and "Worked notes for" in html
    assert client.get("/mock/9/1?seed=1").status_code == 404
    assert client.post("/mock/12/1").status_code == 404


def test_real_registry_builds_papers():
    """Whatever real drills are registered, every paper builds and a blank answer marks."""
    for g in (10, 11, 12):
        for paper in (1, 2):
            p = mock.build_paper(g, paper, random.Random(g * paper).randrange(10**6))
            result = mock.mark_paper(p, {})
            assert result.available == p.marks <= mock.TARGET_MARKS[g]
