"""Grade 10 Salaries Journal: post a month's salaries and the employer's contributions.

Convention used (as in the CAPS Grade 10 Salaries Journal): the net salaries are paid by EFT and
recorded in the CPJ; each deduction is credited to the creditor it is owed to; the employer's
contributions are expenses of the business, credited to the same creditors.
"""
from __future__ import annotations

import random
from decimal import Decimal

from ..accounts import Account, Kind, add_accounts
from ..curriculum import CapsPlacement, place
from ..engine import JournalEntry
from ..money import money
from . import register
from ._g10 import BUSINESSES, CAPS_SRC, MONTHS, SOURCE_CAPS, JournalDrill, month_year, rands

add_accounts(
    Account("sars_paye", "SARS (PAYE)", Kind.LIABILITY),
    Account("pension_fund", "Pension fund", Kind.LIABILITY),
    Account("uif_fund", "UIF", Kind.LIABILITY),
    Account("medical_aid_fund", "Medical aid fund", Kind.LIABILITY),
    Account("pension_contributions", "Pension fund contributions", Kind.EXPENSE),
    Account("uif_contributions", "UIF contributions", Kind.EXPENSE),
    Account("medical_aid_contributions", "Medical aid contributions", Kind.EXPENSE),
)
DISTRACTORS = ["creditors_control", "drawings", "accrued_expenses"]


class SalariesJournalDrill(JournalDrill):
    id = "g10-salaries-journal"
    topic = "Salaries and wages"
    title = "Salaries Journal: posting salaries and employer contributions"

    def build(self, seed: int):
        rng = random.Random(seed)
        _, business, town = rng.choice(BUSINESSES)
        month = rng.choice(MONTHS)
        staff = rng.randrange(3, 9)
        gross = Decimal(rng.randrange(60000, 220000, 100))
        paye = money(gross * rng.choice([10, 12, 14, 16, 18]) / 100)
        pens_pct = rng.choice([6, 7, Decimal("7.5"), 8])
        pension = money(gross * pens_pct / 100)
        uif = money(gross / 100)
        medical = Decimal(rng.randrange(900, 2000, 50) * staff)
        net = gross - paye - pension - uif - medical
        emp_pens_pct = rng.choice([8, 10, 12])
        emp_pension = money(gross * emp_pens_pct / 100)
        date = f"{rng.choice([25, 26, 27, 28])} {month_year(month)}"
        lines = [
            ("Net salaries paid by EFT (CPJ)", "salaries", "bank", net),
            ("PAYE deducted (Salaries Journal)", "salaries", "sars_paye", paye),
            ("Pension fund deducted (Salaries Journal)", "salaries", "pension_fund", pension),
            ("UIF deducted (Salaries Journal)", "salaries", "uif_fund", uif),
            ("Medical aid deducted (Salaries Journal)", "salaries", "medical_aid_fund", medical),
            ("Employer's pension fund contribution", "pension_contributions", "pension_fund",
             emp_pension),
            ("Employer's UIF contribution", "uif_contributions", "uif_fund", uif),
            ("Employer's medical aid contribution", "medical_aid_contributions",
             "medical_aid_fund", medical),
        ]
        texts = [f"{i + 1}. {t}" for i, (t, *_) in enumerate(lines)]
        model = [JournalEntry(date, dr, cr, amt, t) for t, dr, cr, amt in lines]
        facts = [("Employer", f"{business}, {town}"), ("Month", month_year(month)),
                 ("Number of employees", str(staff)), ("Gross salaries", rands(gross)),
                 ("PAYE", rands(paye)), ("Pension fund", f"{pens_pct}% of gross salaries"),
                 ("UIF", "1% of gross salaries; the employer pays the same amount"),
                 ("Medical aid", f"{rands(medical)} in total; the employer pays the same amount"),
                 ("Employer's pension contribution", f"{emp_pens_pct}% of gross salaries")]
        notes = ("Salaries and wages is debited with the gross salaries: the net amount paid to "
                 "the workers (CPJ) plus every deduction (Salaries Journal). Each deduction is "
                 "owed to someone else (SARS, the pension fund, UIF, the medical aid fund), so it "
                 "is credited to that creditor until the business pays it over. The employer's "
                 "contributions are extra expenses of the business, debited to their own expense "
                 "accounts and credited to the same creditors. Net salaries = gross - deductions.")
        q = self.question(seed, f"Record the {month_year(month)} salaries of {business} as they "
                          "are posted to the General Ledger. Work out each amount from the facts, "
                          "to the nearest cent.", facts, texts, model, DISTRACTORS, notes,
                          SOURCE_CAPS)
        return q, model


DRILL = register(SalariesJournalDrill())
place(DRILL.id, CapsPlacement(10, 2, 1, "Salaries and wages: recording in the Salaries Journal "
                              "and Cash Payments Journal, deductions and employer contributions "
                              "posted to the General Ledger", CAPS_SRC))
