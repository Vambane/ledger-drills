"""Mock papers and the teacher template editor.

Mock papers:   /mock/                     choose grade and paper
               /mock/<grade>/<paper>?seed one page with every question; POST marks all
Templates:     /teach/templates           list and new
               /teach/templates/<slug>    edit
               /teach/templates/preview   live preview fragment (POST)
"""
from __future__ import annotations

import os
import secrets

from flask import (Blueprint, abort, current_app, flash, g, redirect, render_template, request,
                   url_for)

from ledgerdrills import templates as tpl
from ledgerdrills.accounts import CHART
from ledgerdrills.marking import CORRECT, MESSAGES, OWN_FIGURE
from ledgerdrills.mock import TARGET_MARKS, build_paper, candidates, mark_paper

bp = Blueprint("mock", __name__)

PH_ROWS = 6


@bp.record_once
def _setup(state) -> None:
    app = state.app
    app.config.setdefault("TEMPLATES_DIR", os.environ.get("TEMPLATES_DIR")
                          or os.path.join(app.instance_path, "templates"))
    app.config.setdefault("TEMPLATE_EDITOR_OPEN",
                          os.environ.get("LEDGER_TEMPLATE_EDITOR", "") in {"1", "true", "yes"})
    tpl.load_all(app.config["TEMPLATES_DIR"])


def _accounts() -> list[tuple[str, str]]:
    return [(a, CHART[a].name) for a in CHART]


def _seed_arg() -> int | None:
    raw = request.args.get("seed")
    if raw is None:
        return None
    if not raw.isdigit() or len(raw) > 9:
        abort(404)
    return int(raw)


# ---------------------------------------------------------------- mock papers

@bp.get("/mock/")
def choose():
    counts = {(g, p): len(candidates(g, p)) for g in TARGET_MARKS for p in (1, 2)}
    return render_template("mock/choose.html", counts=counts, targets=TARGET_MARKS)


def _paper(grade: int, paper: int, seed: int):
    if grade not in TARGET_MARKS or paper not in (1, 2):
        abort(404)
    return build_paper(grade, paper, seed)


@bp.get("/mock/<int:grade>/<int:paper>")
def paper_page(grade: int, paper: int):
    seed = _seed_arg()
    if seed is None:
        return redirect(url_for("mock.paper_page", grade=grade, paper=paper,
                                seed=secrets.randbelow(10**6),
                                timer=request.args.get("timer") or None))
    p = _paper(grade, paper, seed)
    return render_template("mock/paper.html", paper=p, names=dict(_accounts()),
                           timer=request.args.get("timer") == "1")


@bp.post("/mock/<int:grade>/<int:paper>")
def paper_mark(grade: int, paper: int):
    seed = _seed_arg()
    if seed is None:
        abort(404)
    p = _paper(grade, paper, seed)
    result = mark_paper(p, request.form)
    return render_template("mock/paper_result.html", paper=p, result=result,
                           totals=result.section_totals(), messages=MESSAGES,
                           ok_codes={CORRECT, OWN_FIGURE})


# ---------------------------------------------------------------- template editor

def _guard_editor():
    """Teachers only once sign-in exists; otherwise closed unless explicitly opened.

    With the platform's auth blueprint registered ("auth", which sets g.user with a
    role), anonymous users go to sign in and learners get 403. Without it, the editor
    is closed unless TEMPLATE_EDITOR_OPEN is set (env LEDGER_TEMPLATE_EDITOR=1), so a
    public deploy cannot be used to write files.
    """
    if "auth" in current_app.blueprints:
        user = getattr(g, "user", None)
        if user is None:
            return redirect(url_for("auth.signin", next=request.full_path))
        if user["role"] != "teacher":
            abort(403)
        return None
    if not current_app.config.get("TEMPLATE_EDITOR_OPEN"):
        abort(403)
    return None


@bp.before_request
def _guard():
    if request.endpoint and request.endpoint.startswith("mock.tpl_"):
        return _guard_editor()
    return None


def _form_to_template(form) -> dict:
    placeholders = {}
    for j in range(PH_ROWS):
        name = (form.get(f"ph_name_{j}") or "").strip()
        if name:
            placeholders[name] = {k: form.get(f"ph_{k}_{j}", "") for k in ("min", "max", "step")}
    transactions = []
    for i in range(tpl.MAX_TRANSACTIONS):
        row = {k: (form.get(f"tx_{k}_{i}") or "").strip()
               for k in ("text", "debit", "credit", "amount")}
        if any(row.values()):
            transactions.append(row)
    data = {k: form.get(k, "") for k in ("slug", "title", "topic", "instructions", "notes",
                                         "grade", "paper", "term")}
    data.update(placeholders=placeholders, transactions=transactions)
    return data


def _template_to_rows(t: dict) -> dict:
    """Flatten a template into the editor's field names."""
    rows = {k: t.get(k, "") for k in ("slug", "title", "topic", "instructions", "notes",
                                      "grade", "paper", "term")}
    for j, (name, r) in enumerate(list((t.get("placeholders") or {}).items())[:PH_ROWS]):
        rows[f"ph_name_{j}"] = name
        for k in ("min", "max", "step"):
            rows[f"ph_{k}_{j}"] = r.get(k, "")
    for i, tx in enumerate((t.get("transactions") or [])[:tpl.MAX_TRANSACTIONS]):
        for k in ("text", "debit", "credit", "amount"):
            rows[f"tx_{k}_{i}"] = tx.get(k, "")
    return rows


def _preview(data: dict, seed: int):
    try:
        drill = tpl.TemplateDrill(data)
    except tpl.TemplateError as exc:
        return None, exc.errors
    return drill.generate(seed), []


def _preview_seed() -> int:
    raw = (request.form.get("preview_seed") or "1").strip()
    return int(raw) if raw.isdigit() and len(raw) <= 9 else 1


def _editor(values: dict, errors=(), status=200):
    raw = str(values.get("preview_seed") or "1")
    seed = int(raw) if raw.isdigit() and len(raw) <= 9 else 1
    has_content = values.get("slug") or values.get("tx_text_0")
    q, perrors = _preview(_form_to_template(values), seed) if has_content else (None, [])
    return render_template("mock/editor.html", v=values, errors=list(errors), q=q,
                           preview_errors=perrors, accounts=_accounts(), ph_rows=PH_ROWS,
                           tx_rows=tpl.MAX_TRANSACTIONS,
                           saved=request.args.get("saved")), status


@bp.get("/teach/templates")
def tpl_list():
    items = tpl.list_templates(current_app.config["TEMPLATES_DIR"])
    return render_template("mock/templates.html", items=items, prefix=tpl.PREFIX)


@bp.get("/teach/templates/new")
def tpl_new():
    return _editor({"grade": 10, "paper": 1, "term": 1, "topic": "General Journal",
                    "preview_seed": 1})


@bp.get("/teach/templates/<slug>")
def tpl_edit(slug: str):
    try:
        t = tpl.load(current_app.config["TEMPLATES_DIR"], slug)
    except (tpl.TemplateError, OSError, ValueError):
        abort(404)
    return _editor({**_template_to_rows(t), "preview_seed": 1})


@bp.post("/teach/templates")
def tpl_save():
    values = request.form.to_dict()
    try:
        drill = tpl.save(current_app.config["TEMPLATES_DIR"], _form_to_template(request.form))
    except tpl.TemplateError as exc:
        return _editor(values, exc.errors, status=400)
    return redirect(url_for("mock.tpl_edit", slug=drill.template["slug"], saved=drill.id))


@bp.post("/teach/templates/<slug>/delete")
def tpl_delete(slug: str):
    try:
        removed = tpl.delete(current_app.config["TEMPLATES_DIR"], slug)
    except tpl.TemplateError:
        abort(404)
    if not removed:
        abort(404)
    flash("Template deleted. Learners' saved results for it are kept.")
    return redirect(url_for("mock.tpl_list"))


@bp.post("/teach/templates/preview")
def tpl_preview():
    q, errors = _preview(_form_to_template(request.form), _preview_seed())
    return render_template("mock/_preview.html", q=q, preview_errors=errors)
