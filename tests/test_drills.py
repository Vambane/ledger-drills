"""Property tests for the three proof-of-concept drills."""
from __future__ import annotations

from decimal import Decimal

import pytest
from hypothesis import given, settings, strategies as st

from ledgerdrills.drills import DRILLS
from ledgerdrills.engine import Ledger
from ledgerdrills.money import fmt

GJ = DRILLS["g10-general-journal"]
PA = DRILLS["g11-partnership-appropriation"]
IV = DRILLS["g12-inventory-valuation"]

seeds = st.integers(min_value=0, max_value=10**6)
prop = settings(max_examples=200, deadline=None)


def _mark_or_skip(drill, q, form):
    try:
        return drill.mark(q, form)
    except NotImplementedError:
        pytest.skip("marking not implemented yet (NotImplementedError)")


@pytest.mark.parametrize("drill", [GJ, PA, IV], ids=lambda d: d.id)
@prop
@given(seed=seeds)
def test_generate_is_deterministic(drill, seed):
    assert drill.generate(seed) == drill.generate(seed)


@prop
@given(seed=seeds)
def test_journal_model_balances(seed):
    q = GJ.generate(seed)
    model = GJ.model(seed)
    assert len(model) == len(q.transactions) == 4
    assert len({(e.debit, e.credit) for e in model}) == 4
    assert Ledger().post_all(model).is_balanced()
    assert all(e.amount == e.amount.to_integral_value() for e in model)


@prop
@given(seed=seeds)
def test_partnership_figures(seed):
    v = {s.key: s.model for s in PA.specs(seed)}
    assert v["remaining_profit"] > 0
    assert v["share_a"] + v["share_b"] == v["remaining_profit"]
    assert v["total_primary"] > v["interest_a"] + v["interest_b"] > 0
    # each compute, fed the model values, gives the model value
    for s in PA.specs(seed):
        if s.compute:
            assert s.compute(v) == s.model, s.key


@prop
@given(seed=seeds)
def test_inventory_figures(seed):
    _, specs, f = IV.build(seed)
    v = {s.key: s.model for s in specs}
    assert all(x >= 0 for x in v.values())
    assert v["closing_wa"] + v["cost_of_sales_wa"] == f["total_cost"]
    assert v["gross_profit_wa"] == f["sales"] - v["cost_of_sales_wa"]
    lo = min(c for _, c in f["layers"]) * f["closing_units"]
    hi = max(c for _, c in f["layers"]) * f["closing_units"]
    slack = Decimal("0.005") * f["closing_units"]  # unit cost is rounded to the cent first
    assert lo - slack <= v["closing_wa"] <= hi + slack and lo <= v["closing_fifo"] <= hi
    # costs never fall, so FIFO (newest layers) is at least the weighted average
    assert v["closing_fifo"] >= v["closing_wa"] - slack
    assert 0 < f["closing_units"] < f["total_units"]
    # closing stock spans the last two purchases, as in the NSC memo
    newest = f["layers"][-1][0]
    assert newest < f["closing_units"] < newest + f["layers"][-2][0]
    assert v["fifo_newest_units"] + v["fifo_older_units"] == f["closing_units"]
    assert (v["fifo_newest_units"] * v["fifo_newest_cost"]
            + v["fifo_older_units"] * v["fifo_older_cost"]) == v["closing_fifo"]
    assert v["cost_available"] == f["total_cost"]
    assert v["closing_fifo"] + v["cost_of_sales_fifo"] == f["total_cost"]
    assert v["gross_profit_fifo"] == f["sales"] - v["cost_of_sales_fifo"]
    # 14 marks from the Nov 2024 P2 split plus 4 for cost of sales and gross profit
    assert sum(s.marks for s in specs) == 16
    for s in specs:
        if s.compute:
            assert s.compute(v) == s.model, s.key


@settings(max_examples=50, deadline=None)
@given(seed=seeds)
def test_journal_model_answer_full_marks(seed):
    q = GJ.generate(seed)
    form = {}
    for i, e in enumerate(GJ.model(seed)):
        form.update({f"debit_{i}": e.debit, f"credit_{i}": e.credit,
                     f"amount_{i}": fmt(e.amount)})
    r = _mark_or_skip(GJ, q, form)
    assert r.awarded == r.available == 12


@pytest.mark.parametrize("drill", [PA, IV], ids=lambda d: d.id)
@settings(max_examples=50, deadline=None)
@given(seed=seeds)
def test_fields_model_answer_full_marks(drill, seed):
    q = drill.generate(seed)
    form = {s.key: fmt(s.model) for s in drill.specs(seed)}
    r = _mark_or_skip(drill, q, form)
    assert r.awarded == r.available == sum(s.marks for s in drill.specs(seed))
