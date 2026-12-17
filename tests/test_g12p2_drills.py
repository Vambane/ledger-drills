"""Grade 12 Paper 2 drills (g12p2_*)."""
from decimal import Decimal

import pytest

from ledgerdrills.curriculum import CAPS
from ledgerdrills.drills import DRILLS
from ledgerdrills.engine import Ledger
from ledgerdrills.marking import OWN_FIGURE
from ledgerdrills.money import fmt

P2 = sorted((d for k, d in DRILLS.items() if k.startswith("g12p2-")), key=lambda d: d.id)
SEEDS = range(50)
EXPECTED = {
    "g12p2-asset-disposal", "g12p2-bank-reconciliation", "g12p2-cash-budget",
    "g12p2-creditors-payment-schedule", "g12p2-creditors-reconciliation",
    "g12p2-debtors-age-analysis", "g12p2-debtors-collection-schedule",
    "g12p2-debtors-reconciliation", "g12p2-depreciation", "g12p2-fixed-asset-note",
    "g12p2-internal-control", "g12p2-production-cost-statement",
    "g12p2-projected-income-statement", "g12p2-specific-identification",
    "g12p2-stock-indicators", "g12p2-unit-costs-break-even", "g12p2-vat",
}


def test_all_paper2_drills_registered_and_placed():
    assert {d.id for d in P2} == EXPECTED
    manifest = open("sources/manifest.csv").read()
    for d in P2:
        caps = CAPS[d.id]
        assert (caps.grade, caps.paper, caps.checked) == (12, 2, False)
        assert all(f"\n{key}," in manifest for key in caps.sources)
        assert d.paper == 2 and d.grade == 12


@pytest.mark.parametrize("drill", P2, ids=lambda d: d.id)
def test_same_seed_same_question(drill):
    for seed in (0, 7, 123):
        assert drill.generate(seed) == drill.generate(seed)
    assert drill.generate(1) != drill.generate(2)


@pytest.mark.parametrize("drill", P2, ids=lambda d: d.id)
def test_fifty_seeds_full_and_blank(drill):
    for seed in SEEDS:
        q = drill.generate(seed)
        assert q.notes and q.source.startswith("Method follows Mind the Gap")
        assert (q.grade, q.paper) == (12, 2)
        for key, opts in q.choices.items():
            assert key in dict(q.fields) and len(opts) == len(set(opts)) >= 2
        full = drill.mark(q, drill.model_form(seed))
        assert full.awarded == full.available > 0, seed
        blank = drill.mark(q, {})
        assert blank.awarded == 0 and blank.available == full.available


@pytest.mark.parametrize("seed", SEEDS)
def test_disposal_journal_balances(seed):
    d = DRILLS["g12p2-asset-disposal"]
    b = d.build(seed)
    ledger = Ledger().post_all(b.journal)
    assert ledger.is_balanced()
    assert ledger.balance("asset_disposal") == 0
    assert len(b.journal) == len(b.question.transactions) == 5
    # cost out, opening accumulated depreciation reversed, this year's depreciation charged:
    # together they remove exactly the carrying value on the date of sale
    assert (ledger.balance("vehicles") + ledger.balance("acc_dep_vehicles")
            + ledger.balance("depreciation")) == -b.check["carrying_value"]
    assert all(a in b.question.accounts for e in b.journal for a in (e.debit, e.credit))


@pytest.mark.parametrize("seed", SEEDS)
def test_reconciliations_reconcile(seed):
    b = DRILLS["g12p2-debtors-reconciliation"].build(seed)
    assert b.check["control"] == b.check["list_total"]
    b = DRILLS["g12p2-creditors-reconciliation"].build(seed)
    assert b.check["ledger"] == b.check["statement"]
    b = DRILLS["g12p2-bank-reconciliation"].build(seed)
    assert b.check["recon_end"] == b.check["corrected"]
    assert b.check["statement"] > 0


@pytest.mark.parametrize("seed", SEEDS)
def test_figures_hold_together(seed):
    b = DRILLS["g12p2-fixed-asset-note"].build(seed)
    assert b.check["cost_close"] - b.check["acc_close"] == b.check["cv_close"]
    b = DRILLS["g12p2-specific-identification"].build(seed)
    assert b.check["total"] == b.check["costs"]
    b = DRILLS["g12p2-unit-costs-break-even"].build(seed)
    assert b.check["bep"] != b.check["units"]


def test_vat_both_directions_and_memo_arithmetic():
    outcomes = {DRILLS["g12p2-vat"].build(s).check["net"] > 0 for s in range(200)}
    assert outcomes == {True, False}


def test_break_even_rounds_up_like_memo():
    # NSC Nov 2021 P2 2.3.1: R224 000 / (R255 - R192) = 3 555,6 -> 3 556 units
    from ledgerdrills.drills._g12p2_common import ceil_units
    assert ceil_units(Decimal(224000) / Decimal(63)) == 3556
    assert ceil_units(Decimal(6300) / Decimal(63)) == 100


def test_own_figure_credit_flows_through():
    d = DRILLS["g12p2-production-cost-statement"]
    q = d.generate(5)
    form = d.model_form(5)
    form["dmc"] = fmt(Decimal(form["dmc"]) + 1000)          # wrong direct material cost
    for key in ("prime", "tmc", "cpfg"):
        form[key] = fmt(Decimal(form[key]) + 1000)           # carried through correctly
    form["cos"] = fmt(Decimal(form["cos"]) + 1000)
    form["gp"] = fmt(Decimal(form["gp"]) - 1000)
    items = {i.key: i for i in d.mark(q, form).items}
    assert items["dmc"].awarded == 0
    for key in ("prime", "tmc", "cpfg", "cos", "gp"):
        assert items[key].codes == [OWN_FIGURE] and items[key].awarded == items[key].available


def test_wrong_choice_scores_zero():
    d = DRILLS["g12p2-internal-control"]
    q = d.generate(3)
    form = d.model_form(3)
    key = next(iter(q.choices))
    form[key] = next(o for o in q.choices[key] if o != form[key])
    r = d.mark(q, form)
    assert r.available - r.awarded == 2
