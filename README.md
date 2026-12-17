# Ledger drills

Free CAPS Accounting practice for Grades 10 to 12. Each drill gives fresh figures from a
seed, the ledger engine computes the model answer, and the marker gives line-by-line
feedback with own-figure credit.

Proof of concept: one drill per grade.

| Grade | Drill | CAPS placement |
|---|---|---|
| 10 | General Journal (sole trader) | Term 1, Paper 1 |
| 11 | Partnership: appropriation of net profit | Term 1, Paper 1 |
| 12 | Inventory valuation: weighted average and FIFO | Term 2, Paper 2 |

Sources and licences: see [SOURCES.md](SOURCES.md). No drill has had a teacher check yet.

## Run it

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
SECRET_KEY=dev flask --app wsgi run
pytest -q
```

## Layout

```
ledgerdrills/        pure Python, no Flask
  money.py           Decimal rands, parsing learner input, SA formatting
  accounts.py        chart of accounts (CAPS names)
  engine.py          journal entries and ledger
  marking.py         journal and field marking, error codes, own-figure credit
  curriculum.py      CAPS grade, term, paper, topic and sources per drill
  drills/            one module per drill, registered in drills/__init__.py
app/                 Flask app: index, question page with answer grid, results
tests/               pytest and Hypothesis tests
render.yaml          Render web service
```

## Adding a drill

1. Add a module in `ledgerdrills/drills/` with `generate(seed)` and `mark(question, form)`.
2. Import it at the bottom of `ledgerdrills/drills/__init__.py`.
3. Add its CAPS placement in `ledgerdrills/curriculum.py`.
4. Add Hypothesis tests that every seed balances and the model answer gets full marks.
