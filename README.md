# Ledger drills

Free CAPS Accounting practice for Grades 10 to 12. Each drill gives fresh figures from a
seed, the ledger engine computes the model answer, and the marker gives line-by-line
feedback with own-figure credit.

69 drills cover every CAPS Accounting topic:

| Grade | Paper | Drills |
|---|---|---|
| 10 | Paper 1 (single paper) | 24 |
| 11 | Paper 1 (single paper) | 16 |
| 12 | Paper 1 | 11 |
| 12 | Paper 2 | 18 |

Also in the app:

- **Mock papers** (`/mock/`): a full paper for a grade and paper from one seed (Grade 12 aims at 150 marks in 2 hours), marked in one submit with worked solutions.
- **Accounts and classes:** learners and teachers sign in; teachers make classes with join codes, assign drills with due dates, see results, export CSV, set exam scope and resolve queried marks.
- **Learner dashboard:** saved attempts, progress by topic and mistakes grouped by error type.
- **Template editor** (teachers): write a General Journal drill with amount ranges, preview it and save it as a new drill.

Sources and licences: see [SOURCES.md](SOURCES.md). Every drill is marked awaiting a teacher check (`checked=False` in `curriculum.py`).

## Run it

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
SECRET_KEY=dev flask --app wsgi run
pytest -q
```

Settings (environment variables):

| Name | Default | What it does |
|---|---|---|
| `SECRET_KEY` | none, required | Signs sessions and CSRF tokens |
| `DATABASE_PATH` | `instance/ledger.db` | SQLite file for users, classes and attempts |
| `TEMPLATES_DIR` | `instance/templates` | Where teacher templates are saved as JSON |

On a host with a temporary disk (such as Render's free plan) the SQLite file and templates are lost on each deploy, so set both paths to a persistent disk before real use.

## Layout

```
ledgerdrills/        pure Python, no Flask
  money.py           Decimal rands, parsing learner input, SA formatting
  accounts.py        chart of accounts (CAPS names)
  engine.py          journal entries and ledger
  marking.py         journal and field marking, error codes, own-figure credit
  curriculum.py      CAPS grade, term, paper, topic and sources per drill
  mock.py            mock paper assembly and marking
  templates.py       teacher-written General Journal templates
  drills/            one module per drill, found automatically; _*.py are helpers
app/                 Flask app: drills, mock papers, sign-in (auth), learner, teacher, db
tests/               pytest and Hypothesis tests
render.yaml          Render web service
```

## Adding a drill

1. Add a module `ledgerdrills/drills/g<grade>_<topic>.py` that calls `register(drill)`; it is picked up automatically.
2. Call `place(drill_id, CapsPlacement(grade, term, paper, caps_topic, sources))` in the same module.
3. Add any accounts it needs with `add_accounts(...)`.
4. Add tests that the same seed gives the same question, the model answer gets full marks, a blank gets zero and many seeds run without error.
