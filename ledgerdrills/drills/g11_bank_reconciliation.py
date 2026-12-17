"""Grade 11 bank reconciliation: complete the cash journals, correct the Bank account and
prepare the bank reconciliation statement."""
from __future__ import annotations

from decimal import Decimal

from ..marking import FieldSpec
from . import register
from ._g11 import FIRST_NAMES, SURNAMES, Choice, FieldsDrill, g11_place, rands, shuffled, val

MONTHS = [("April", "30 April 2026"), ("June", "30 June 2026"), ("August", "31 August 2026"),
          ("October", "31 October 2026"), ("January", "31 January 2027")]
SHOPS = ["Hardware", "Outfitters", "Pharmacy", "Stationers", "Electrical"]


class BankReconciliationDrill(FieldsDrill):
    id = "g11-bank-reconciliation"
    topic = "Reconciliations"
    title = "Bank reconciliation statement"

    def parts(self, rng):
        owner = f"{rng.choice(FIRST_NAMES)} {rng.choice(SURNAMES)}"
        business = f"{owner.split()[1]} {rng.choice(SHOPS)}"
        month, end = rng.choice(MONTHS)
        before = rng.randrange(18_000, 95_001, 10)
        charges = rng.randrange(180, 951, 5)
        interest = rng.randrange(60, 481)
        debit_order = rng.randrange(800, 3_601, 10)
        eft_debtor = rng.randrange(1_500, 9_001, 10)
        rd = rng.randrange(900, 4_801, 10)
        right = rng.randrange(1_200, 5_001, 10)
        diff = rng.choice([90, 180, 270, 450, 540, 900])
        over = rng.random() < 0.5            # payment recorded too high: correct in CRJ
        wrong = right + diff if over else right - diff
        out_dep = rng.randrange(2_500, 15_001, 10)
        chq1, chq2 = rng.randrange(700, 6_001, 10), rng.randrange(700, 6_001, 10)
        n1, n2 = rng.sample(range(301, 399), 2)

        crj = interest + eft_debtor + (diff if over else 0)
        cpj = charges + debit_order + rd + (0 if over else diff)
        bank = before + crj - cpj
        out_chq = chq1 + chq2
        stmt = bank + out_chq - out_dep

        def c_bank(v):
            return Decimal(before) + val(v, "crj", crj) - val(v, "cpj", cpj)

        def c_stmt(v):
            return val(v, "bank", bank) + val(v, "out_chq", out_chq) - out_dep

        parts = [
            FieldSpec("crj", "Total of the extra entries in the Cash Receipts Journal",
                      Decimal(crj), marks=2),
            FieldSpec("cpj", "Total of the extra entries in the Cash Payments Journal",
                      Decimal(cpj), marks=2),
            FieldSpec("bank", f"Correct balance of the Bank account on {end}",
                      Decimal(bank), marks=2, compute=c_bank),
            FieldSpec("out_chq", "Total of the outstanding cheques", Decimal(out_chq)),
            FieldSpec("stmt", f"Balance per bank statement on {end}", Decimal(stmt),
                      marks=2, compute=c_stmt),
            Choice("side", "A favourable balance on the bank statement shows as a",
                   shuffled(rng, ["credit balance", "debit balance"]), "credit balance"),
        ]
        rec_text = "recorded as"
        facts = [
            (f"Bank account, {end}, before the items below", f"{rands(before)} favourable"),
            ("On the statement only: bank charges", rands(charges)),
            ("On the statement only: interest on the current account", rands(interest)),
            ("On the statement only: debit order for insurance", rands(debit_order)),
            ("On the statement only: EFT received from a debtor", rands(eft_debtor)),
            ("On the statement only: debtor's cheque returned R/D", rands(rd)),
            ("Error found", f"Cheque {n1 - 100} for repairs was {rec_text} {rands(wrong)} "
                            f"in the CPJ; the bank paid the correct {rands(right)}"),
            ("In the journals only: deposit made on the last day", rands(out_dep)),
            ("In the journals only: cheques not yet presented",
             f"No. {n1}: {rands(chq1)}; No. {n2}: {rands(chq2)}"),
        ]
        fix = ("The overstated payment of " + rands(diff) + " is corrected in the CRJ."
               if over else "The understated payment of " + rands(diff) + " is added in the CPJ.")
        notes = (f"Receipts the business has not yet recorded (interest, the debtor's EFT) go in the "
                 f"CRJ; payments it has not recorded (bank charges, the debit order, the R/D cheque) "
                 f"go in the CPJ. {fix} Corrected Bank account: {rands(before)} + {rands(crj)} - "
                 f"{rands(cpj)} = {rands(bank)}. The statement has not yet shown the outstanding "
                 f"cheques ({rands(out_chq)}) or the late deposit ({rands(out_dep)}), so the "
                 f"statement balance is {rands(bank)} + {rands(out_chq)} - {rands(out_dep)} = "
                 f"{rands(stmt)}. The bank owes the business, so the statement shows a credit.")
        instructions = (f"{business} received its bank statement for {month}. Compare it with the "
                        "cash journals, then answer below. All balances are favourable.")
        return parts, instructions, facts, notes


DRILL = register(BankReconciliationDrill())
g11_place(DRILL.id, 1, "Reconciliations: bank reconciliation statements")
