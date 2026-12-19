"""Grade 10 covers the whole DBE 2023/24 Annual Teaching Plan, term by term."""
from __future__ import annotations

import re
from decimal import Decimal

import pytest

from ledgerdrills.curriculum import CAPS
from ledgerdrills.drills import DRILLS
from ledgerdrills.engine import Ledger
from ledgerdrills.money import money, parse_money

# Every Grade 10 drill and the ATP term it belongs to.
ATP_TERM = {
    "g10-indigenous-bookkeeping": 1, "g10-internal-control": 1,
    "g10-internal-control-components": 1, "g10-ethics": 1, "g10-ethics-business-principles": 1,
    "g10-gaap-principles": 1, "g10-accounting-concepts": 1, "g10-source-documents": 1,
    "g10-cash-journals": 1, "g10-petty-cash": 1, "g10-credit-journals": 1,
    "g10-general-journal": 1, "g10-ledger-trial-balance": 1, "g10-accounting-equation": 1,
    "g10-inventory-perpetual": 1,
    "g10-combined-transactions": 2, "g10-debtors-list": 2, "g10-creditors-list": 2,
    "g10-salaries-wages": 2, "g10-salary-scales": 2, "g10-salaries-journal": 2,
    "g10-closing-transfers": 2, "g10-depreciation": 2, "g10-vat": 2,
    "g10-year-end-adjustments": 3, "g10-post-adjustment-trial-balance": 3,
    "g10-income-statement": 3, "g10-balance-sheet": 3, "g10-notes-financial-statements": 3,
    "g10-financial-analysis": 3, "g10-interpret-indicators": 3,
    "g10-cost-accounting": 4, "g10-cost-production": 4, "g10-budgeting": 4,
    "g10-budget-cash-items": 4,
}
G10 = {d.id: d for d in DRILLS.values() if d.grade == 10 and not d.id.startswith("tpl-")}
SEEDS = range(60)


def test_every_grade10_drill_has_its_atp_term():
    assert set(G10) == set(ATP_TERM)
    assert {i: CAPS[i].term for i in G10} == ATP_TERM


def test_every_term_has_drills():
    counts = {t: sum(1 for v in ATP_TERM.values() if v == t) for t in (1, 2, 3, 4)}
    assert counts == {1: 15, 2: 9, 3: 7, 4: 4}


@pytest.mark.parametrize("drill_id", sorted(ATP_TERM))
def test_grade10_cites_the_atp(drill_id):
    sources = CAPS[drill_id].sources
    assert "atp-accounting-gr10-2023" in sources and "caps-accounting-fet" in sources
    manifest = open("sources/manifest.csv").read()
    assert all(f"\n{key}," in manifest for key in sources)


def _nums(drill, seed):
    return {i.key: i.model for i in drill.items(seed) if hasattr(i, "model")}


def _facts(q):
    return dict(q.facts)


def test_post_adjustment_and_post_closing_trial_balances_balance():
    d = DRILLS["g10-post-adjustment-trial-balance"]
    for seed in SEEDS:
        q, m = d.generate(seed), _nums(d, seed)
        f = _facts(q)
        dr = sum(parse_money(v) for k, v in f.items() if k.endswith("(Dr)"))
        cr = sum(parse_money(v) for k, v in f.items() if k.endswith("(Cr)"))
        assert dr == cr, seed
        phone = parse_money(re.search(r"(R[\d ]+)", f["Adjustment 3"]).group(1))
        rent = parse_money(f["Rent income (Cr)"]) / 13
        acc = parse_money(f["Accumulated depreciation on equipment (Cr)"]) + m["dep"]
        credits = m["capital"] + acc + parse_money(f["Creditors control (Cr)"]) + phone + rent
        assert m["closing_total"] == credits, seed
        assert m["post_total"] == dr + m["dep"] + phone, seed
        assert m["profit"] > 0 and m["capital"] > 0
        assert parse_money(f["Bank (Dr)"]) >= 5000


def test_salaries_journal_debits_gross_salaries():
    d = DRILLS["g10-salaries-journal"]
    for seed in SEEDS:
        model, f = d.model(seed), _facts(d.generate(seed))
        gross = sum(e.amount for e in model if e.debit == "salaries")
        assert gross == parse_money(f["Gross salaries"])
        assert Ledger().post_all(model).is_balanced()
        assert all(e.amount > 0 for e in model)


def test_combined_transactions_use_six_journals():
    d = DRILLS["g10-combined-transactions"]
    for seed in SEEDS:
        journals = [i.correct for i in d.items(seed) if i.key.startswith("j")]
        assert len(set(journals)) == 6


def test_creditors_list_agrees_after_correction():
    d = DRILLS["g10-creditors-list"]
    for seed in SEEDS:
        m = _nums(d, seed)
        assert m["ctrl"] == m["list"] > 0
        assert all("-" not in v for _, v in d.generate(seed).facts)


def test_notes_and_cost_figures_are_realistic():
    for seed in SEEDS:
        n = _nums(DRILLS["g10-notes-financial-statements"], seed)
        assert 0 < n["cv_close"] < n["cost_close"] and n["cap_close"] > 0
        assert n["acc_close"] + n["cv_close"] == n["cost_close"]
        c = _nums(DRILLS["g10-cost-production"], seed)
        assert c["dm"] > 0 and c["finished"] > 0 and c["unit"] > 0
        s = _nums(DRILLS["g10-salary-scales"], seed)
        assert s["new"] > s["current"] > 0 and s["left"] >= 1


def test_interpretation_answers_follow_the_figures():
    d = DRILLS["g10-interpret-indicators"]
    for seed in SEEDS:
        f = _facts(d.generate(seed))
        num = lambda k: Decimal(f[k].split("%")[0].split(" ")[0].replace(",", "."))  # noqa: E731
        items = {i.key: i for i in d.items(seed)}
        now, target = num("Mark-up achieved this year"), num(
            "Planned mark-up (gross profit on cost of sales)")
        assert items["mu_target"].correct == ("Yes" if now >= target else "No")
        assert money(items["mu_change"].model) == money(now - num("Mark-up achieved last year"))
        better = num("Operating expenses on sales this year") < num(
            "Operating expenses on sales last year")
        assert items["opex"].correct == ("Improved" if better else "Worsened")


def test_moved_drills_follow_the_atp():
    assert CAPS["g10-debtors-list"].term == 2
    assert CAPS["g10-year-end-adjustments"].term == 3
    assert CAPS["g10-cost-accounting"].term == 4


def test_gaap_includes_historical_cost():
    q = DRILLS["g10-gaap-principles"].generate(0)
    assert all("Historical cost" in opts for opts in q.choices.values())


NEW = ["g10-internal-control-components", "g10-ethics-business-principles",
       "g10-combined-transactions", "g10-creditors-list", "g10-salaries-journal",
       "g10-salary-scales", "g10-post-adjustment-trial-balance", "g10-notes-financial-statements",
       "g10-interpret-indicators", "g10-cost-production", "g10-budget-cash-items"]


@pytest.fixture
def client(tmp_path):
    from app import create_app
    return create_app({"TESTING": True, "WTF_CSRF_ENABLED": False, "SECRET_KEY": "test",
                       "DATABASE_PATH": str(tmp_path / "g10.db")}).test_client()


@pytest.mark.parametrize("drill_id", NEW)
def test_new_drills_render_and_mark_in_the_app(client, drill_id):
    drill = DRILLS[drill_id]
    page = client.get(f"/drill/{drill_id}?seed=5")
    assert page.status_code == 200 and drill.title in page.get_data(as_text=True)
    res = client.post(f"/drill/{drill_id}?seed=5", data=drill.model_form(5))
    q = drill.generate(5)
    full = drill.mark(q, drill.model_form(5))
    assert res.status_code == 200 and f"{full.awarded}" in res.get_data(as_text=True)


def test_course_page_lists_every_term_with_new_drills(client):
    html = client.get("/learn").get_data(as_text=True)
    for drill_id in NEW:
        assert DRILLS[drill_id].title in html
