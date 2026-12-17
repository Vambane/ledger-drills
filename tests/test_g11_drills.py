"""Tests for every Grade 11 drill."""
from __future__ import annotations

from decimal import Decimal

import pytest

from ledgerdrills.curriculum import CAPS
from ledgerdrills.drills import DRILLS
from ledgerdrills.engine import Ledger
from ledgerdrills.marking import FieldSpec
from ledgerdrills.money import parse_money

G11 = sorted((d for d in DRILLS.values() if d.grade == 11 and hasattr(d, "model_form")),
             key=lambda d: d.id)
ids = [d.id for d in G11]
SEEDS = range(50)


def test_grade11_covers_caps_topics():
    topics = {d.topic for d in G11}
    for t in ("Reconciliations", "Fixed assets", "Partnerships", "Clubs", "Cost accounting",
              "Budgeting", "Inventory systems", "VAT", "Ethics and internal control",
              "GAAP principles"):
        assert t in topics, t
    assert all(CAPS[d.id].grade == 11 and CAPS[d.id].paper == 1 for d in G11)


@pytest.mark.parametrize("drill", G11, ids=ids)
def test_same_seed_same_question(drill):
    for seed in (0, 7, 123456):
        assert drill.generate(seed) == drill.generate(seed)
    assert drill.generate(1) != drill.generate(2)


@pytest.mark.parametrize("drill", G11, ids=ids)
def test_model_scores_full_and_blank_scores_zero(drill):
    for seed in SEEDS:
        q = drill.generate(seed)
        assert q.notes and q.source and q.model_answer
        full = drill.mark(q, drill.model_form(seed))
        assert full.available > 0 and full.awarded == full.available, (seed, [
            (i.key, i.codes, i.expected, i.given) for i in full.items if i.awarded < i.available])
        blank = drill.mark(q, {})
        assert blank.awarded == 0 and blank.available == full.available


@pytest.mark.parametrize("drill", G11, ids=ids)
def test_fields_and_computes_are_consistent(drill):
    for seed in SEEDS:
        q = drill.generate(seed)
        if q.form != "fields":
            continue
        assert len({k for k, _ in q.fields}) == len(q.fields)
        for key, opts in q.choices.items():
            assert len(set(opts)) == len(opts) >= 2
        specs = drill.specs(seed)
        values = {s.key: s.model for s in specs}
        for s in specs:
            assert isinstance(s, FieldSpec)
            if s.compute:
                assert abs(s.compute(values) - s.model) <= s.tolerance, (seed, s.key)


@pytest.mark.parametrize("drill", G11, ids=ids)
def test_own_figure_credit(drill):
    """A wrong first figure, carried through correctly, still earns the later marks."""
    for seed in range(10):
        q = drill.generate(seed)
        if q.form != "fields":
            continue
        specs = drill.specs(seed)
        dependent = [s for s in specs if s.compute]
        if not dependent:
            continue
        form = drill.model_form(seed)
        first = specs[0]
        form[first.key] = str(first.model + 1000)
        values = {s.key: parse_money(form.get(s.key)) for s in specs}
        for s in specs:
            if s.compute and s.key != first.key:
                own = s.compute(values)
                values[s.key] = own
                form[s.key] = str(own)
        res = drill.mark(q, form)
        lost = [i for i in res.items if i.awarded < i.available]
        assert [i.key for i in lost] == [first.key], (seed, [(i.key, i.codes) for i in lost])


@pytest.mark.parametrize("drill", [d for d in G11 if d.generate(0).form == "journal"],
                         ids=lambda d: d.id)
def test_journal_model_balances(drill):
    for seed in SEEDS:
        model = drill.model(seed)
        assert Ledger().post_all(model).is_balanced()
        assert all(e.amount > 0 for e in model)


def test_sanity_of_figures():
    for seed in SEEDS:
        bs = {s.key: s.model for s in DRILLS["g11-partnership-balance-sheet"].specs(seed)}
        assert bs["equity"] > 0 and bs["ncl"] > 0 and bs["ta"] == bs["tel"]
        ca = {s.key: s.model for s in DRILLS["g11-cost-accounting"].specs(seed)}
        assert ca["contribution"] > 0 and ca["profit"] > 0
        fa = {s.key: s.model for s in DRILLS["g11-fixed-asset-disposal"].specs(seed)}
        assert fa["cv"] > 0 and fa["amount"] > 0
        cl = {s.key: s.model for s in DRILLS["g11-club-receipts-payments"].specs(seed)}
        assert cl["arrears"] > 0 and cl["closing"] > 0


def test_decimal_comma_with_one_digit():
    assert parse_money("1,5") == Decimal("1.50")
    assert parse_money("34,25") == Decimal("34.25")
    assert parse_money("1,500") == Decimal("1500.00")
