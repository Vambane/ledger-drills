"""Teacher template drills: validation, generation, marking, storage and editor routes."""
from __future__ import annotations

import json

import pytest

from app import create_app
from ledgerdrills import templates as tpl
from ledgerdrills.curriculum import CAPS
from ledgerdrills.drills import DRILLS
from ledgerdrills.money import fmt


def good(**over):
    t = {"slug": "credit-buys", "title": "Credit purchases", "grade": 10, "paper": 1,
         "placeholders": {"a": {"min": 5000, "max": 20000, "step": 100},
                          "b": {"min": 100, "max": 900, "step": 10}},
         "transactions": [
             {"text": "Bought equipment on credit from Solo Suppliers, R{a}",
              "debit": "equipment", "credit": "creditors_control", "amount": "a"},
             {"text": "Owner took stock worth R{b} for personal use",
              "debit": "drawings", "credit": "trading_stock"}]}
    t.update(over)
    return t


@pytest.fixture(autouse=True)
def cleanup():
    yield
    for drill_id in [d for d in DRILLS if d.startswith(tpl.PREFIX)]:
        tpl.unregister(drill_id)


def _errors(data):
    with pytest.raises(tpl.TemplateError) as exc:
        tpl.validate(data)
    return " ".join(exc.value.errors)


def test_valid_template_passes():
    clean = tpl.validate(good())
    assert clean["transactions"][1]["amount"] == "b"    # inferred from the only placeholder


@pytest.mark.parametrize("text", ["Paid R{A}", "Paid R{a", "Paid R{1a}", "Paid {a.__class__}",
                                  "Paid {a} and {}", "Paid R{zz}"])
def test_bad_placeholders_rejected(text):
    t = good()
    t["transactions"][0]["text"] = text
    assert "placeholder" in _errors(t).lower()


def test_unknown_accounts_rejected():
    t = good()
    t["transactions"][0]["debit"] = "magic_beans"
    t["transactions"][1]["credit"] = "drawings"          # same as debit
    msg = _errors(t)
    assert "unknown debit account" in msg and "must differ" in msg


@pytest.mark.parametrize("over,needle", [
    ({"slug": "../etc"}, "Short name"), ({"grade": 9}, "Grade"), ({"paper": 3}, "Paper"),
    ({"placeholders": {"a": {"min": 500, "max": 100}, "b": {"min": 1, "max": 2}}}, "Range"),
    ({"placeholders": {"a": {"min": "x", "max": 2}, "b": {"min": 1, "max": 2}}}, "whole number"),
    ({"placeholders": {"a": {"min": 1, "max": 2}, "b": {"min": 1, "max": 2}, "c": {"min": 1, "max": 2}}}, "not used"),
    ({"transactions": []}, "at least one"),
])
def test_other_validation(over, needle):
    assert needle in _errors(good(**over))


def test_saved_template_generates_and_marks(tmp_path):
    drill = tpl.save(tmp_path, good())
    assert json.loads((tmp_path / "credit-buys.json").read_text())["title"] == "Credit purchases"
    assert DRILLS["tpl-credit-buys"] is drill and CAPS["tpl-credit-buys"].grade == 10
    q1, q2 = drill.generate(7), drill.generate(7)
    assert q1.transactions == q2.transactions and "{" not in q1.transactions[0]
    q, model = drill.build(7)
    assert 5000 <= model[0].amount <= 20000 and model[0].amount % 100 == 0
    assert fmt(model[0].amount).removesuffix(",00") in q.transactions[0]
    full = {}
    for i, e in enumerate(model):
        full.update({f"debit_{i}": e.debit, f"credit_{i}": e.credit, f"amount_{i}": str(e.amount)})
    result = drill.mark(q, full)
    assert result.awarded == result.available == 6
    assert drill.mark(q, {}).awarded == 0
    # reload from disk registers again (as at app start)
    tpl.unregister(drill.id)
    assert [d.id for d in tpl.load_all(tmp_path)] == ["tpl-credit-buys"]


def test_broken_file_is_skipped(tmp_path):
    (tmp_path / "bad.json").write_text("{not json")
    (tmp_path / "worse.json").write_text(json.dumps(good(slug="worse", grade=4)))
    assert tpl.load_all(tmp_path) == []


def _form(t):
    data = {k: t[k] for k in ("slug", "title", "grade", "paper")}
    for j, (name, r) in enumerate(t["placeholders"].items()):
        data.update({f"ph_name_{j}": name, f"ph_min_{j}": r["min"], f"ph_max_{j}": r["max"],
                     f"ph_step_{j}": r.get("step", 1)})
    for i, tx in enumerate(t["transactions"]):
        data.update({f"tx_{k}_{i}": tx.get(k, "") for k in ("text", "debit", "credit", "amount")})
    return data


def _client(tmp_path, role="teacher"):
    """App with the real sign-in; signs up a user with ``role`` (None stays anonymous)."""
    app = create_app({"TESTING": True, "WTF_CSRF_ENABLED": False, "SECRET_KEY": "t",
                      "TEMPLATES_DIR": str(tmp_path / "tpl"),
                      "DATABASE_PATH": str(tmp_path / "ledger.db")})
    (tmp_path / "tpl").mkdir(exist_ok=True)
    c = app.test_client()
    if role:
        c.post("/account/signup", data={"name": role.title(), "email": f"{role}@example.com",
                                         "password": "password123", "confirm": "password123",
                                         "role": role})
    return c


def test_editor_closed_to_anonymous(tmp_path):
    c = _client(tmp_path, role=None)
    r = c.get("/teach/templates")
    assert r.status_code == 302 and "/account/signin" in r.headers["Location"]
    assert c.post("/teach/templates", data=_form(good())).status_code == 302
    assert not list((tmp_path / "tpl").iterdir())


def test_editor_save_preview_and_play(tmp_path):
    c = _client(tmp_path)
    assert c.get("/teach/templates/new").status_code == 200
    r = c.post("/teach/templates/preview", data={**_form(good()), "preview_seed": "3"})
    assert "Solo Suppliers, R" in r.get_data(as_text=True)
    bad = _form(good())
    bad["tx_debit_0"] = "nope"
    r = c.post("/teach/templates", data=bad)
    assert r.status_code == 400 and "unknown debit account" in r.get_data(as_text=True)
    r = c.post("/teach/templates", data=_form(good()))
    assert r.status_code == 302 and (tmp_path / "tpl" / "credit-buys.json").exists()
    assert "Credit purchases" in c.get("/teach/templates").get_data(as_text=True)
    assert 'value="credit-buys"' in c.get("/teach/templates/credit-buys").get_data(as_text=True)
    assert c.get("/teach/templates/missing").status_code == 404
    assert c.get("/drill/tpl-credit-buys?seed=5").status_code == 200
    # a new app picks saved templates up from disk
    tpl.unregister("tpl-credit-buys")
    _client(tmp_path)
    assert "tpl-credit-buys" in DRILLS


@pytest.mark.parametrize("role,status", [(None, 302), ("learner", 403), ("teacher", 200)])
def test_editor_gated_to_teachers(tmp_path, role, status):
    r = _client(tmp_path, role=role).get("/teach/templates")
    assert r.status_code == status
    if status == 302:
        assert "/account/signin" in r.headers["Location"]
