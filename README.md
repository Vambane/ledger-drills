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

- **Admin:** the first teacher approves other teachers and resets passwords.
- **Mock papers** (`/mock/`): a full paper for a grade and paper from one seed (Grade 12 aims at 150 marks in 2 hours), marked in one submit with worked solutions.
- **Accounts and classes:** learners and teachers sign in; teachers make classes with join codes, assign drills with due dates, see results, export CSV, set exam scope and resolve queried marks.
- **Learner dashboard:** saved attempts, progress by topic and mistakes grouped by error type.
- **Template editor** (teachers): write a General Journal drill with amount ranges, preview it and save it as a new drill.

Sources and licences: see [SOURCES.md](SOURCES.md). Every drill is marked awaiting a teacher check (`checked=False` in `curriculum.py`).

## Run it on your laptop (no internet, no AI, no cost)

Ledger drills runs entirely on one computer. It uses no AI service, no paid hosting and nothing from the internet while it runs.

**You need:** Python 3.10 or newer from [python.org](https://www.python.org/downloads/). On Windows, tick "Add python.exe to PATH" when you install it.

**Start it:**

1. Download this project (green **Code** button, then **Download ZIP**) and unzip it.
2. Open the folder and start it:
   - **Windows:** double-click `start.bat`
   - **Mac:** double-click `start.command` (the first time, right-click it and choose **Open**)
   - **Linux:** run `./start.sh`
3. The first start sets things up and needs internet once, for about a minute. After that it starts offline.
4. Your browser opens at http://localhost:5050. Keep the black window open while you use the app, and close it to stop.

**If the page says "Access to localhost was denied" (HTTP 403):** another program is using the port. On a Mac this is usually AirPlay Receiver on port 5000, which is why the app uses 5050. Start it on another port, for example `./start.sh --port 5051`, and open that address.

**The first teacher to sign up becomes the admin.** Other teachers can sign in once the admin approves them on the Admin page. There is no email offline, so if someone forgets their password, the admin resets it there and passes on the temporary password. Teachers can delete their own drill templates.

**Use one laptop for a whole class:** start it with `start.bat --lan` (Windows) or `./start.sh --lan` (Mac and Linux). The window shows an address such as `http://192.168.1.20:5050`. Learners on the same Wi-Fi type that address into their browser. If they can't connect, allow Python through the laptop's firewall when it asks.

**Your data:** accounts, classes, results and teacher templates are all saved in the `data` folder inside the project folder.

- **Back up:** stop the app, then copy the `data` folder to a USB stick or cloud drive.
- **Restore or move to a new laptop:** put the `data` folder back in the same place and start the app.
- Keep the `data` folder private. It holds learners' names, email addresses and the key that signs sign-ins.

**Install on a laptop with no internet at all:** on a computer that has internet, open a terminal in the project folder and run `pip download -r requirements.txt -d wheels`. This makes a `wheels` folder. Copy the whole project folder to the offline laptop, and the start script installs from `wheels` with no internet.

## Points, levels and badges

Signed-in learners earn points for practice, so steady work feels rewarding. Points never change a mark.

- **Points:** 5 for finishing a drill, 1 per mark earned, 10 more for full marks, and 5 more for beating an earlier score on the same drill. Only the first 20 attempts each day earn points, so points reward steady practice over cramming.
- **Levels:** every level needs 50 more points than the last, from "Trainee bookkeeper" upward.
- **Daily streak:** counts days in a row with at least one drill, in South African time (`APP_TZ_OFFSET_HOURS`, default 2).
- **Badges:** 11 milestones such as first drill, full marks, a comeback on a drill you got wrong, a 7-day streak and finishing a CAPS term.
- **Mastery:** every drill moves through four levels: Not started, Getting there, Solid (a best score of 70% or more) and Mastered (full marks twice). Topics and terms show the average of their drills.
- **Today's set:** the course page suggests three drills each day: a weak spot to fix, a drill that is nearly mastered, and something new in your grade.
- **Topic map:** shows your mastery of each CAPS topic and links to the next drill.
- **Class leaderboard:** off by default. A teacher can switch it on per class. It shows this week's points with first names only.

Everything is worked out from saved attempts, so nothing new is stored apart from the leaderboard switch.

## Look and feel

The "Course map" look is calm and clean: a dark teal top bar, a sidebar that lists each grade's topics by CAPS term, and mastery bars for every skill. Journal drills show one transaction at a time with Back and Next, and the results page walks through each mark the same way (`app/static/app.js`). Without JavaScript every step simply shows on one page, and marking is unchanged either way. Everything works offline: the stylesheet is plain CSS, the icons are inline SVG, and the Source Sans 3 font is bundled in `app/static/fonts` under the SIL Open Font License (`OFL.txt`).

## For developers

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
python run_local.py            # or: SECRET_KEY=dev flask --app wsgi run
pytest -q
```

Settings (environment variables; `run_local.py` sets the first three for you):

| Name | Default | What it does |
|---|---|---|
| `SECRET_KEY` | generated into `data/secret_key` | Signs sessions and CSRF tokens |
| `DATABASE_PATH` | `data/ledger.db` | SQLite file for users, classes and attempts |
| `TEMPLATES_DIR` | `data/templates` | Where teacher templates are saved as JSON |
| `LEDGER_DATA_DIR` | `data` | Puts the whole data folder somewhere else |

`render.yaml` can still put a free demo online, but a free host's disk is wiped on each deploy, so saved accounts don't last there.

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
run_local.py         offline launcher; start.bat, start.command, start.sh wrap it
render.yaml          optional online demo (Render)
```

## Adding a drill

1. Add a module `ledgerdrills/drills/g<grade>_<topic>.py` that calls `register(drill)`; it is picked up automatically.
2. Call `place(drill_id, CapsPlacement(grade, term, paper, caps_topic, sources))` in the same module.
3. Add any accounts it needs with `add_accounts(...)`.
4. Add tests that the same seed gives the same question, the model answer gets full marks, a blank gets zero and many seeds run without error.
