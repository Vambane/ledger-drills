# DBE sources

`manifest.csv` lists every Department of Basic Education document the drills rely on: title, year, grade, paper, official URL, licence, how it was read and its status. Only official education.gov.za links are listed.

## Rules

- The repo is public. Past papers, memos and exam guidelines are "Copyright reserved", so they are **linked, never committed**. Downloaded copies go in `sources/cache/`, which git ignores.
- Mind the Gap is CC BY-NC-SA 3.0: anything adapted from it credits the DBE, stays non-commercial and is shared under the same licence.
- Drills use generated figures. No question text is copied; past papers are used to check format, method and mark allocation.

## How files are read

1. Digital PDFs: text and tables are extracted directly (pdfplumber). OCR is only for pages that are scans, and those pages are flagged in `how_read`.
2. Every extracted figure is checked against the memo's totals before it is used, because a misread number would break marking.
3. `status` says what each file was used for, and what is still to check.

The build environment on 17 December 2026 could not download from education.gov.za directly, so the first check (Paper 2 November 2024, Question 2) was made from a web copy. Downloads and full extraction follow once that host is reachable.

## Checks so far

| Drill | Past paper | Finding |
| --- | --- | --- |
| g12 inventory valuation | NSC P2 Nov 2024, Q2 | Same methods (weighted average and FIFO) and same targets (unit cost, closing stock value). The memo gives method marks for one part correct and splits marks between numerator and denominator; the drill marks each figure with own-figure credit, so finer method marks are still to add. |
| g11 partnership appropriation | none yet | NSC papers are Grade 12 only; Grade 11 is set by provinces. |
| g10 general journal | none yet | As above, Grade 10 papers are provincial. |
