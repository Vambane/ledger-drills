"""Tests for the Grade 12 Paper 1 drills (company financial reporting)."""
from __future__ import annotations

from decimal import Decimal

import pytest

from ledgerdrills.curriculum import CAPS
from ledgerdrills.drills import DRILLS
from ledgerdrills.engine import Ledger
from ledgerdrills.marking import OWN_FIGURE

P1 = sorted((d for k, d in DRILLS.items() if k.startswith("g12p1-")), key=lambda d: d.id)
FIELDS = [d for d in P1 if hasattr(d, "specs")]
SEEDS = range(50)


def test_every_paper1_topic_has_a_drill():
    assert {d.id for d in P1} >= {
        "g12p1-company-transactions", "g12p1-company-ledger", "g12p1-share-buyback",
        "g12p1-year-end-adjustments", "g12p1-income-statement", "g12p1-balance-sheet",
        "g12p1-fixed-assets-note", "g12p1-cash-flow", "g12p1-financial-indicators",
        "g12p1-audit-report", "g12p1-corporate-governance"}


@pytest.mark.parametrize("drill", P1, ids=lambda d: d.id)
def test_placement_and_source(drill):
    caps = CAPS[drill.id]
    assert (caps.grade, caps.paper, caps.checked) == (12, 1, False)
    q = drill.generate(3)
    assert "Mind the Gap" in q.source and q.notes
    assert (q.grade, q.paper) == (12, 1)


@pytest.mark.parametrize("drill", P1, ids=lambda d: d.id)
def test_same_seed_same_question(drill):
    for seed in (0, 7, 123456):
        assert drill.generate(seed) == drill.generate(seed)
    assert drill.generate(1) != drill.generate(2)


@pytest.mark.parametrize("drill", P1, ids=lambda d: d.id)
def test_model_scores_full_and_blank_scores_zero(drill):
    for seed in SEEDS:
        q = drill.generate(seed)
        full = drill.mark(q, drill.model_form(seed))
        assert full.available > 0 and full.awarded == full.available, seed
        assert drill.mark(q, {}).awarded == 0


@pytest.mark.parametrize("drill", FIELDS, ids=lambda d: d.id)
def test_computes_agree_with_models(drill):
    for seed in SEEDS:
        specs = drill.specs(seed)
        v = {s.key: s.model for s in specs}
        for s in specs:
            if s.compute:
                assert abs(s.compute(v) - s.model) <= s.tolerance, (seed, s.key)
        q = drill.generate(seed)
        assert len(q.model_answer) == len(q.fields)
        for key, opts in q.choices.items():
            assert drill.build(seed).choices[key][1] in opts


def test_journal_models_balance():
    d = DRILLS["g12p1-company-transactions"]
    for seed in SEEDS:
        model = d.model(seed)
        assert len(model) == len(d.generate(seed).transactions)
        assert Ledger().post_all(model).is_balanced()


def test_buyback_split_matches_average_price():
    d = DRILLS["g12p1-share-buyback"]
    for seed in SEEDS:
        v = {s.key: s.model for s in d.specs(seed)}
        assert v["osc_part"] + v["excess"] == v["cash_paid"]
        assert v["excess"] > 0 and v["osc_end"] > 0


def test_balance_sheet_balances():
    d = DRILLS["g12p1-balance-sheet"]
    for seed in SEEDS:
        v = {s.key: s.model for s in d.specs(seed)}
        assert v["ta"] == v["tel"]
        assert v["equity"] > 0 and all(x >= 0 for x in v.values())


def test_cash_flow_reconciles():
    d = DRILLS["g12p1-cash-flow"]
    for seed in SEEDS:
        b = d.build(seed)
        v = {s.key: s.model for s in b.specs}
        assert v["cgo"] > 0
        assert v["net_op"] + v["net_inv"] + v["net_fin"] == v["net_change"]
        assert b.facts["cash0"] + v["net_change"] == b.facts["cash1"] == v["cash1"]


def test_fixed_assets_carrying_values():
    d = DRILLS["g12p1-fixed-assets-note"]
    for seed in SEEDS:
        v = {s.key: s.model for s in d.specs(seed)}
        assert v["result"] != 0
        assert all(v[k] > 0 for k in ("dep_veh", "cv_sold", "veh_cv_end", "eq_cv_end", "total_end"))


def test_own_figure_credit_on_income_statement():
    d = DRILLS["g12p1-income-statement"]
    q = d.generate(5)
    form = d.model_form(5)
    wrong = Decimal(form["net_sales"]) + 1000
    form["net_sales"] = str(wrong)
    form["gp"] = str(wrong - Decimal(form["cos"]))
    items = {i.key: i for i in d.mark(q, form).items}
    assert items["net_sales"].awarded == 0
    assert items["gp"].codes == [OWN_FIGURE] and items["goi"].awarded == 1


@pytest.mark.parametrize("drill", P1, ids=lambda d: d.id)
def test_pages_render_and_mark(drill):
    from app import create_app
    client = create_app({"TESTING": True, "WTF_CSRF_ENABLED": False,
                         "SECRET_KEY": "test"}).test_client()
    page = client.get(f"/drill/{drill.id}?seed=11")
    assert page.status_code == 200
    done = client.post(f"/drill/{drill.id}?seed=11", data=drill.model_form(11))
    assert done.status_code == 200


def test_plain_answers_accept_sa_notation():
    from ledgerdrills.drills._g12p1 import plain_input
    assert [plain_input(t) for t in ("56,3%", "1,6 : 1", "74,8 cents", "455,000", "12")] == \
        ["56.3", "1.6", "74.8", "455,000", "12"]
    d = DRILLS["g12p1-financial-indicators"]
    q = d.generate(1)
    form = {k: v.replace(".", ",") + "%" for k, v in d.model_form(1).items() if k in d.PLAIN}
    items = {i.key: i for i in d.mark(q, form).items}
    assert all(items[k].awarded == items[k].available for k in d.PLAIN)
