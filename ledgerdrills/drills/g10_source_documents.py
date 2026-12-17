"""Grade 10 Source documents and subsidiary journals: match each transaction to both."""
from __future__ import annotations

import random

from ..curriculum import CapsPlacement, place
from . import register
from ._g10 import BUSINESSES, CAPS_SRC, CREDITORS, DEBTORS, SOURCE_CAPS, FieldsDrill, Pick

DOCS = ("Duplicate receipt", "Cash register roll", "Cheque counterfoil or EFT advice",
        "Duplicate invoice", "Original invoice", "Duplicate credit note", "Duplicate debit note",
        "Petty cash voucher", "Journal voucher")
JOURNALS = ("Cash Receipts Journal", "Cash Payments Journal", "Petty Cash Journal",
            "Debtors Journal", "Debtors Allowances Journal", "Creditors Journal",
            "Creditors Allowances Journal", "General Journal")
POOL = [
    ("Sold goods on credit to {d}.", "Duplicate invoice", "Debtors Journal"),
    ("{d} returned damaged goods bought on credit.", "Duplicate credit note",
     "Debtors Allowances Journal"),
    ("Bought trading stock on credit from {c}.", "Original invoice", "Creditors Journal"),
    ("Returned faulty goods to {c}.", "Duplicate debit note", "Creditors Allowances Journal"),
    ("Recorded the total cash sales for the day.", "Cash register roll", "Cash Receipts Journal"),
    ("Received money from {d} in settlement of the account.", "Duplicate receipt",
     "Cash Receipts Journal"),
    ("Paid {c} by EFT.", "Cheque counterfoil or EFT advice", "Cash Payments Journal"),
    ("Paid for cleaning materials from the petty cash box.", "Petty cash voucher",
     "Petty Cash Journal"),
    ("The owner took trading stock for personal use.", "Journal voucher", "General Journal"),
    ("Wrote off the account of {d} as irrecoverable.", "Journal voucher", "General Journal"),
]


class SourceDocumentsDrill(FieldsDrill):
    id = "g10-source-documents"
    topic = "Source documents and journals"
    title = "Source documents and subsidiary journals"

    def build(self, seed: int):
        rng = random.Random(seed)
        _, business, town = rng.choice(BUSINESSES)
        items = []
        for i, (tpl, doc, journal) in enumerate(rng.sample(POOL, 5)):
            text = tpl.format(d=rng.choice(DEBTORS), c=rng.choice(CREDITORS))
            items.append(Pick(f"doc{i + 1}", f"{i + 1}. {text} Source document", DOCS, doc))
            items.append(Pick(f"jnl{i + 1}", f"{i + 1}. {text} Subsidiary journal", JOURNALS,
                              journal))
        notes = ("Cash in: receipts and the cash register roll go to the CRJ. Cash out: cheque "
                 "counterfoils or EFT advices go to the CPJ; small cash payments use petty cash "
                 "vouchers in the PCJ. Credit sales use the duplicate invoice (DJ); returns by "
                 "debtors use the duplicate credit note (DAJ). Credit purchases use the original "
                 "invoice from the supplier (CJ); returns to suppliers use the duplicate debit "
                 "note (CAJ). Anything else goes through the General Journal on a journal voucher.")
        q = self.question(seed, f"For each transaction of {business}, choose the source document "
                          "and the subsidiary journal it is recorded in.",
                          [("Business", f"{business}, {town}")], items, notes, SOURCE_CAPS)
        return q, items


DRILL = register(SourceDocumentsDrill())
place(DRILL.id, CapsPlacement(10, 1, 1, "Financial accounting of a sole trader: source documents "
                              "and subsidiary journals", CAPS_SRC))
