# Sources of truth

The Department of Basic Education (DBE) is the main source of truth. Drills follow the
CAPS structure (grade, term, paper, topic) in `ledgerdrills/curriculum.py`. Scenarios and
notes are written fresh in the shape of DBE questions; the ledger engine computes every
answer, so marking never relies on a stored answer key.

| Key | Document | Publisher | Licence | How we use it |
|---|---|---|---|---|
| caps-accounting-fet | Curriculum and Assessment Policy Statement (CAPS), Accounting, FET Phase Grades 10 to 12, Annual Teaching Plans | DBE | Government policy document | Topic list, term order, paper split |
| atp-accounting-gr10-2023 | 2023/24 Annual Teaching Plan, Accounting Grade 10 (kept for 2026 by Circular S19 of 2025) | DBE | Government document | Grade 10 term and week order, topic content |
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

## Grade 10 coverage (checked 19 December 2026)

Every Grade 10 drill is placed against the DBE 2023/24 Grade 10 Annual Teaching Plan (ATP), which
DBE Circular S19 of 2025 keeps in force for 2026, and against CAPS. Where the two differ, the ATP
decides the term.

| Term | ATP topics | Drills |
|---|---|---|
| 1 | Informal and indigenous bookkeeping; internal control (meaning, control environment, risk assessment, control activities, information and communication, monitoring); ethics (code of ethics, basic principles); GAAP (historical cost, prudence, materiality, business entity, going concern, matching); accounting concepts; source documents; CRJ, CPJ, PCJ; DJ, DAJ, CJ, CAJ; General Journal (bad debts, interest on overdue accounts, corrections); General, Debtors and Creditors Ledgers; Trial Balance; accounting equation; perpetual inventory | Informal and formal traders; Internal control: basic processes; Internal control: components and areas of control; Ethics: principles in business; Ethics: basic principles for businesses; GAAP principles; Accounting concepts; Source documents and subsidiary journals; Cash journals; Petty Cash Journal; Credit journals; General Journal; General Ledger and Trial Balance; Accounting equation; Inventory: perpetual system |
| 2 | Combined cash and credit transactions; debtors' and creditors' reconciliation; salaries and wages (scales, notches, deductions, employer contributions, Salaries and Wages Journals, CPJ); year-end procedures, final accounts, closing transfers; depreciation (straight line, diminishing balance, additions) | Combined cash and credit transactions; Debtors list and Debtors control; Creditors list and Creditors control; Salaries and wages: deductions and employer contributions; Salaries and wages: salary scales and notches; Salaries Journal; Closing transfers; Fixed assets: depreciation; VAT (see below) |
| 3 | Year-end adjustments; pre- and post-adjustment Trial Balance; post-closing Trial Balance; Income Statement; Balance Sheet; notes; analysis and interpretation (nine indicators and comments) | Year-end adjustments; Post-adjustment and post-closing Trial Balance; Income Statement; Balance Sheet; Notes to the financial statements; Financial indicators; Interpreting financial indicators |
| 4 | Cost accounting (direct and indirect materials and labour, factory overheads, prime cost, fixed and variable costs, work-in-progress); budgeting (concepts, cash and non-cash items, basic calculations) | Cost accounting: cost concepts; Cost accounting: work-in-process; Budgeting: concepts and projected bank balance; Budgeting: cash and non-cash items |

Moved on 19 December 2026 to follow the ATP: Debtors list (term 1 to term 2), Year-end
adjustments (term 2 to term 3) and Cost accounting (term 3 to term 4).

Three things to note:

- **VAT:** CAPS teaches VAT concepts in Grade 10 term 2, but the 2023/24 Grade 10 ATP leaves VAT
  out. The VAT drill stays in term 2 for schools that follow CAPS.
- **Exam papers:** the ATP sets two Grade 10 exam papers (Paper 1: recording, reporting and
  evaluation of financial statements; Paper 2: internal management and control processes) and
  says the content split is in the exam guideline. That guideline was not found on
  education.gov.za, so the Grade 10 drills stay on one paper for now.
- Prior knowledge from Grades 8 and 9 and revision weeks have no drills of their own.
