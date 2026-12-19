# Ledger drills

Free CAPS Accounting practice for Grades 10 to 12. Each drill gives fresh figures from a
seed, the ledger engine computes the model answer, and the marker gives line-by-line
feedback with own-figure credit.

80 drills cover every CAPS Accounting topic:

| Grade | Paper | Drills |
|---|---|---|
| 10 | Paper 1 (single paper) | 35 |
| 11 | Paper 1 (single paper) | 16 |
| 12 | Paper 1 | 11 |
| 12 | Paper 2 | 18 |

Also in the app:

- **Admin:** the first teacher or parent to sign up approves teachers and resets passwords.
- **Parent accounts** (`/family/`): a parent makes their learner's account (or links to one with a family code), follows their progress, sets goals with rewards and sends cheers.
- **Mock papers** (`/mock/`): a full paper for a grade and paper from one seed (Grade 12 aims at 150 marks in 2 hours), marked in one submit with worked solutions.
- **Accounts and classes:** learners, parents and teachers sign in with an email or a username; teachers make classes with join codes, assign drills with due dates, see results, export CSV, set exam scope and resolve queried marks.
- **Learner dashboard:** saved attempts, progress by topic and mistakes grouped by error type.
- **Template editor** (teachers): write a General Journal drill with amount ranges, preview it and save it as a new drill.

Grade 10 covers every topic of the DBE 2023/24 Grade 10 Annual Teaching Plan, which the DBE kept for 2026, term by term: 15 drills in term 1, 9 in term 2, 7 in term 3 and 4 in term 4. See [SOURCES.md](SOURCES.md) for the topic-by-topic check.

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
4. Your browser opens at http://localhost:5050. Keep the black window open while you use the app, and close it to stop. It opens on the sign-in page: sign in, create an account, or choose **Practise without an account** to go straight to the drills (also at http://localhost:5050/learn).

**If the page says "Access to localhost was denied" (HTTP 403):** another program is using the port. On a Mac this is usually AirPlay Receiver on port 5000, which is why the app uses 5050. Start it on another port, for example `./start.sh --port 5051`, and open that address.

**Accounts:** sign up as a learner, a parent or a teacher. An email address or a username both work, and nothing is ever emailed. **The first teacher or parent to sign up becomes the admin** of that copy. Parents need no approval, because they only see learners linked to them. Other teachers can sign in once the admin approves them on the Admin page. There is no email offline, so if someone forgets their password, a linked parent sets a new one on their learner's page, or the admin resets it on the Admin page and passes on the temporary password.

**Set up a parent and a learner:** sign up as a parent, then use "Make your learner's account" on My family to choose your learner's name, username and password. If your learner already has an account, they tap "Make a family code" on My progress and you enter that code (it works once, for a day). Teachers can delete their own drill templates.

**Use one laptop for a whole class:** start it with `start.bat --lan` (Windows) or `./start.sh --lan` (Mac and Linux). The window shows an address such as `http://192.168.1.20:5050`. Learners on the same Wi-Fi type that address into their browser. If they can't connect, allow Python through the laptop's firewall when it asks.

**Your data:** accounts, classes, results and teacher templates are all saved in the `data` folder inside the project folder.

- **Back up:** stop the app, then copy the `data` folder to a USB stick or cloud drive.
- **Restore or move to a new laptop:** put the `data` folder back in the same place and start the app.
- Keep the `data` folder private. It holds learners' names, email addresses or usernames, and the key that signs sign-ins.

**Install on a laptop with no internet at all:** on a computer that has internet, open a terminal in the project folder and run `pip download -r requirements.txt -d wheels`. This makes a `wheels` folder. Copy the whole project folder to the offline laptop, and the start script installs from `wheels` with no internet.

## Points, levels and badges

Signed-in learners earn points for practice, so steady work feels rewarding. Points never change a mark.

- **Points:** 5 for finishing a drill, 1 per mark earned, 10 more for full marks, and 5 more for beating an earlier score on the same drill. Only the first 20 attempts each day earn points, so points reward steady practice over cramming.
- **Levels:** every level needs 50 more points than the last, from "Trainee bookkeeper" upward.
- **Daily streak:** counts days in a row with at least one drill, in South African time (`APP_TZ_OFFSET_HOURS`, default 2).
- **Badges:** 13 milestones such as first drill, full marks, a comeback on a drill you got wrong, a 7-day streak, a first Mastered drill, a 30-day streak and finishing a CAPS term. Three family badges come from a linked parent: a first cheer, a first goal reached and three goals reached.
- **Mastery:** every drill moves through four levels: Not started, Getting there, Solid (a best score of 70% or more) and Mastered (full marks twice). Topics and terms show the average of their drills.
- **Today's set:** the course page suggests three drills each day: a weak spot to fix, a drill that is nearly mastered, and something new in your grade.
- **Topic map:** shows your mastery of each CAPS topic and links to the next drill.
- **Class leaderboard:** off by default. A teacher can switch it on per class. It shows this week's points with first names only.

- **Family goals:** a linked parent sets up to three goals at a time (points, practice days, drills, or full marks on different drills) for 1 to 31 days, with an optional reward. The learner sees a progress bar on the course page and My progress.
- **Cheers:** a parent picks a ready-made cheer or writes one (up to 140 characters). The learner sees "1 new cheer" in the top bar and taps Thanks!, and the parent sees it was read.

Learner points, levels and badges are worked out from saved attempts, so nothing new is stored for them apart from the leaderboard switch.

## Parent coach points

Parents are gamified too, to reward steady, kind support. Coach points never change a learner's mark.

- **Coach points:** 5 for checking in on your learner (once a day), 2 per cheer (up to 3 a day), 5 for setting a goal, 20 more when your learner reaches it, and 5 for marking a promised reward as given.
- **Coach levels:** from "New supporter" through "Cheerleader" and "Head coach" to "Family legend". Each level needs 40 more points than the last.
- **Check-in streak:** days in a row you opened My family or your learner's page.
- **Coach badges:** 9, such as First look, Steady support (7-day check-in streak), Number one fan (10 cheers), Team win (a goal reached) and Promise kept (a reward given).
- **Your learner's page:** level, streak, the last 7 days, this week's points, badges, mastery by topic, recent drills and the mistakes to work on together.

## Look and feel

The "Learn by solving" look is warm and friendly: a warm white page, rounded white cards, big chunky buttons, one indigo colour for actions, sunny yellow for points and streaks, green for correct and coral for "not quite".

- **Home:** a "Start today's set" card at the top, then each term as a path of topic circles that fill in as your mastery grows (yellow getting there, blue solid, green with a tick for mastered). Today's set, your level and a topic list sit in the side column.
- **Drills ask one question per screen.** A journal drill asks, for each transaction, which account is debited, which is credited and the amount, and two small T-accounts fill in as you go. Other drills ask one field at a time, with tap-to-pick cards for choices. Up to 18 accounts show as cards; a longer list (the General Journal's) stays a drop-down.
- **Instant feedback:** Check sends that one answer to `POST /drill/<id>/check`, which marks it without saving anything and says why in one plain sentence ("Bank is an asset. It decreases on the credit side."), or gives the right answer. A checked answer is kept as given, so the score that counts still comes from marking the whole form at the end.
- **Results** open with your score ring and points on an indigo card, then walk through each mark one at a time.

Without JavaScript every question shows on one page and marking is unchanged. Everything works offline: the stylesheet is plain CSS, the icons are inline SVG, the only network call is the same-site check, and the Nunito font is bundled in `app/static/fonts` under the SIL Open Font License (`OFL.txt`).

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
app/                 Flask app: drills, mock papers, sign-in (auth), learner, family (parents), teacher, db
tests/               pytest and Hypothesis tests
run_local.py         offline launcher; start.bat, start.command, start.sh wrap it
render.yaml          optional online demo (Render)
```

## Adding a drill

1. Add a module `ledgerdrills/drills/g<grade>_<topic>.py` that calls `register(drill)`; it is picked up automatically.
2. Call `place(drill_id, CapsPlacement(grade, term, paper, caps_topic, sources))` in the same module.
3. Add any accounts it needs with `add_accounts(...)`.
4. Add tests that the same seed gives the same question, the model answer gets full marks, a blank gets zero and many seeds run without error.
