# DBE sources

`manifest.csv` lists every Department of Basic Education document the drills rely on: title, year, grade, paper, official URL, licence, how it was read and its status. Only official education.gov.za links are listed.

## Rules

- The repo is public. Past papers, memos and exam guidelines are "Copyright reserved", so they are **linked, never committed**. Downloaded copies are kept outside the repo (in the project's shared folder), never in git.
- Mind the Gap is CC BY-NC-SA 3.0: anything adapted from it credits the DBE, stays non-commercial and is shared under the same licence.
- Drills use generated figures. No question text is copied; past papers are used to check format, method and mark allocation.

## How files are read

1. Digital PDFs: text and tables are extracted directly (pdfplumber). OCR is only for pages that are scans, and those pages are flagged in `how_read`.
2. Every extracted figure is checked against the memo's totals before it is used, because a misread number would break marking.
3. `status` says what each file was used for, and what is still to check.

All 11 documents were downloaded from www.education.gov.za on 17 December 2026 and read as digital PDFs. None needed OCR (two Mind the Gap pages are blank).

## Checks so far

| Drill | Past paper | Finding |
| --- | --- | --- |
| g12 inventory valuation | NSC P2 Nov 2024, Q2; Mind the Gap ch. 6 | Marks now follow the memo: numerator 2, denominator 2, unit cost 1 (one part correct), weighted-average closing stock 2 method marks, FIFO split into last purchase 2 and earlier purchase 2 plus total 1. Following Mind the Gap, the drill also asks cost of sales and gross profit under FIFO, and multiplies the rounded unit cost by units on hand. Not yet drilled: specific identification, carriage and customs duties in stock cost. CAPS term 2, Paper 2 confirmed. |
| g11 partnership appropriation | CAPS | CAPS places partnerships (salaries, interest on capital, appropriation) in Grade 11 term 1. NSC papers and Mind the Gap are Grade 12 only. |
| g10 general journal | CAPS | CAPS places the General Journal of a sole trader in Grade 10 term 1. Grade 10 papers are provincial. |
