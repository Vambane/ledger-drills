# Sources of truth

The Department of Basic Education (DBE) is the main source of truth. Drills follow the
CAPS structure (grade, term, paper, topic) in `ledgerdrills/curriculum.py`. Scenarios and
notes are written fresh in the shape of DBE questions; the ledger engine computes every
answer, so marking never relies on a stored answer key.

| Key | Document | Publisher | Licence | How we use it |
|---|---|---|---|---|
| caps-accounting-fet | Curriculum and Assessment Policy Statement (CAPS), Accounting, FET Phase Grades 10 to 12, Annual Teaching Plans | DBE | Government policy document | Topic list, term order, paper split |
| mtg-accounting-gr12 | Mind the Gap Grade 12 Accounting study guide (2014), education.gov.za | DBE | CC BY-NC-SA 3.0: credit DBE and authors, no commercial use, share changes alike | Question shapes and terminology for Grade 12; any text adapted from it must carry attribution and stay non-commercial |
| dbe-exam-guidelines | Accounting examination guidelines, Grades 11 and 12 | DBE | Government document | Mock paper weighting, cognitive levels, yearly exam scope |
| nsc-past-papers | NSC Accounting past papers and marking guidelines, education.gov.za | DBE | Check the terms on each paper before reusing any question text | Question formats and marking conventions only; no questions copied |

## Rules

- Write scenarios and notes in our own words. Copy no textbook or past-paper text.
- If Mind the Gap text is ever adapted, Ledger drills must stay free and non-commercial for that content, credit DBE, and use CC BY-NC-SA for the adapted parts.
- Anything not traceable to a DBE source is flagged "needs check" in `curriculum.py`.
- A teacher checks each drill before learners use it; set `checked=True` only after that.

## Status (proof of concept)

All three drills are placed against the CAPS Annual Teaching Plan (Grade 10 Term 1, Grade 11
Term 1, Grade 12 Term 2). None has had a teacher check yet.
