"""Tests for every Grade 10 drill."""
from __future__ import annotations

from decimal import Decimal

import pytest

from ledgerdrills.curriculum import CAPS
from ledgerdrills.drills import DRILLS
from ledgerdrills.drills._g10 import FieldsDrill, JournalDrill, Num
from ledgerdrills.engine import Ledger
from ledgerdrills.marking import OWN_FIGURE
from ledgerdrills.money import money

G10 = sorted((d for d in DRILLS.values() if d.grade == 10), key=lambda d: d.id)
OURS = [d for d in G10 if isinstance(d, (FieldsDrill, JournalDrill))]
SEEDS = range(50)


def _model_form(drill, seed):
    if hasattr(drill, "model_form"):
        return drill.model_form(seed)
    form = {}
    for i, e in enumerate(drill.model(seed)):   # the original General Journal drill
        form.update({f"debit_{i}": e.debit, f"credit_{i}": e.credit, f"amount_{i}": str(e.amount)})
    return form


def test_grade10_topics_present():
    expected = {"g10-general-journal", "g10-accounting-concepts", "g10-gaap-principles",
                "g10-ethics", "g10-internal-control", "g10-indigenous-bookkeeping",
                "g10-accounting-equation", "g10-source-documents", "g10-cash-journals",
                "g10-credit-journals", "g10-petty-cash", "g10-ledger-trial-balance",
                "g10-debtors-list", "g10-inventory-perpetual", "g10-salaries-wages", "g10-vat",
                "g10-year-end-adjustments", "g10-depreciation", "g10-closing-transfers",
                "g10-income-statement", "g10-balance-sheet", "g10-financial-analysis",
                "g10-cost-accounting", "g10-budgeting", "g10-internal-control-components",
                "g10-ethics-business-principles", "g10-combined-transactions",
                "g10-creditors-list", "g10-salaries-journal", "g10-salary-scales",
                "g10-post-adjustment-trial-balance", "g10-notes-financial-statements",
                "g10-interpret-indicators", "g10-cost-production", "g10-budget-cash-items"}
    assert expected <= {d.id for d in G10}


@pytest.mark.parametrize("drill", G10, ids=lambda d: d.id)
def test_placement(drill):
    p = CAPS[drill.id]
    assert (p.grade, p.paper) == (10, 1) and 1 <= p.term <= 4 and not p.checked


@pytest.mark.parametrize("drill", G10, ids=lambda d: d.id)
def test_deterministic_full_marks_and_blank(drill):
    for seed in SEEDS:
        q = drill.generate(seed)
        assert q == drill.generate(seed)
        full = drill.mark(q, _model_form(drill, seed))
        assert full.available > 0 and full.awarded == full.available, (seed, [
            (i.key, i.codes) for i in full.items if i.awarded < i.available])
        assert drill.mark(q, {}).awarded == 0


@pytest.mark.parametrize("drill", OURS, ids=lambda d: d.id)
def test_notes_and_source(drill):
    q = drill.generate(1)
    assert q.notes and "DBE CAPS Accounting" in q.source
    if "mtg-accounting-gr12" in CAPS[drill.id].sources:
        assert "Mind the Gap" in q.source and "CC BY-NC-SA" in q.source


@pytest.mark.parametrize("drill", [d for d in G10 if hasattr(d, "model") and d.id != "g10-general-journal"],
                         ids=lambda d: d.id)
def test_journal_models_balance(drill):
    for seed in SEEDS:
        model = drill.model(seed)
        assert len(model) == len(drill.generate(seed).transactions)
        assert Ledger().post_all(model).is_balanced()
        assert all(e.amount > 0 for e in model)


@pytest.mark.parametrize("drill", [d for d in OURS if isinstance(d, FieldsDrill)],
                         ids=lambda d: d.id)
def test_compute_matches_model(drill):
    """Fed the model's own figures, every own-figure rule gives the model figure."""
    for seed in SEEDS:
        nums = [i for i in drill.items(seed) if isinstance(i, Num)]
        values = {n.key: money(n.model) for n in nums}
        for n in nums:
            if n.compute:
                assert abs(money(n.compute(values)) - money(n.model)) <= n.tol, (seed, n.key)


def test_own_figure_credit():
    drill = DRILLS["g10-income-statement"]
    form = drill.model_form(7)
    wrong = money(Decimal(form["sales"]) + 1000)
    form["sales"] = str(wrong)
    form["gp"] = str(money(Decimal(form["gp"]) + 1000))
    res = {i.key: i for i in drill.mark(drill.generate(7), form).items}
    assert res["sales"].awarded == 0 and res["gp"].codes == [OWN_FIGURE]


def test_ratio_and_percentage_input():
    drill = DRILLS["g10-financial-analysis"]
    form = drill.model_form(3)
    form["current"] = form["current"].replace(".", ",")[:-1] + " : 1"
    form["gp_sales"] = form["gp_sales"] + "%"
    res = drill.mark(drill.generate(3), form)
    assert res.awarded == res.available


def test_realistic_figures():
    for seed in SEEDS:
        bs = {n.key: n.model for n in DRILLS["g10-balance-sheet"].items(seed)}
        assert all("-" not in v for _, v in DRILLS["g10-balance-sheet"].generate(seed).facts)
        assert bs["equity"] > 0 and bs["ta"] == bs["equity"] + bs["ncl"] + bs["cl"]
        dl = DRILLS["g10-debtors-list"].generate(seed).facts
        assert all("-" not in v for _, v in dl)
        tb = {n.key: n.model for n in DRILLS["g10-ledger-trial-balance"].items(seed)}
        assert min(tb.values()) > 0
        inc = {n.key: n.model for n in DRILLS["g10-income-statement"].items(seed)}
        assert inc["np"] > 0
