"""Grade 12 Paper 1: independent audit reports and the role of external auditors."""
from __future__ import annotations

from . import register
from ._g12p1 import placement
from ._g12p1_choice import ChoiceDrill

UNQ, QUAL, DISC = "Unqualified", "Qualified", "Disclaimer (opinion withheld)"
TYPES = [UNQ, QUAL, DISC]


def _scenario(text, correct, note):
    return (f"Type of audit report: {text}", correct, [t for t in TYPES if t != correct], 2, note)


POOL = [
    _scenario("the auditors are satisfied that the statements fairly present the company's "
              "results and position and follow IFRS.", UNQ,
              "no material problems, so the report is a clean (good) report."),
    _scenario("everything is in order except that trading stock was valued above cost, against "
              "IFRS, and the auditors describe this problem.", QUAL,
              "a specific material problem is named, but the rest can be relied on."),
    _scenario("the directors would not let the auditors see the sales records, so the auditors "
              "could not gather enough evidence to give any opinion.", DISC,
              "with too little evidence the auditors give no opinion at all."),
    _scenario("records of a branch were destroyed in a flood and nothing else supports a large "
              "part of revenue; the auditors cannot form an opinion.", DISC,
              "the auditors cannot express an opinion without evidence."),
    _scenario("no depreciation was recorded on vehicles this year; the amount is material but "
              "the problem is limited to that item.", QUAL,
              "one identified material misstatement makes the report qualified."),
    _scenario("a few small errors were found and corrected before the statements were "
              "finalised; the statements comply with IFRS.", UNQ,
              "corrected minor errors do not affect the opinion."),
    ("To whom is the independent auditors' report addressed?", "The shareholders",
     ["The directors", "SARS", "The creditors"], 1,
     "the auditors report to the owners, who appoint them at the AGM."),
    ("With which body must external auditors be registered?",
     "Independent Regulatory Board for Auditors (IRBA)",
     ["Johannesburg Stock Exchange (JSE)", "South African Revenue Service (SARS)",
      "Companies and Intellectual Property Commission (CIPC)"], 1,
     "registered auditors fall under IRBA."),
    ("Who is responsible for preparing the financial statements?", "The directors",
     ["The external auditors", "The shareholders", "The JSE"], 1,
     "the directors prepare them; auditors only give an opinion on them."),
    ("Likely effect of a disclaimer on investors",
     "They may lose confidence and the share price may fall",
     ["The share price is likely to rise", "It has no effect; it is a formality"], 2,
     "a company whose statements cannot be checked is a risky investment."),
    ("Why must external auditors be independent of the company?",
     "So that their opinion is objective and shareholders can rely on it",
     ["So that they can manage the company", "So that they can set the share price"], 2,
     "an opinion is only useful if it is free of influence from the directors."),
    ("What does an unqualified report tell shareholders?",
     "The statements fairly present the company's results and financial position",
     ["The company made a profit", "No fraud of any kind took place"], 2,
     "an audit gives reasonable assurance, not a guarantee of profit or of no fraud."),
]


class AuditReportDrill(ChoiceDrill):
    id = "g12p1-audit-report"
    topic = "Companies: audit reports"
    title = "Independent audit reports"
    POOL = POOL
    PICK = 6
    INSTRUCTIONS = "Choose the best answer for each item about external audits and audit reports."
    INTRO_NOTE = ("Unqualified: a clean report. Qualified: fair except for named problems. "
                  "Disclaimer: no opinion because evidence was lacking.")


DRILL = register(AuditReportDrill())
placement(DRILL.id, 2, "Analysis of published financial statements and audit report: "
          "Independent Auditors' Report")
