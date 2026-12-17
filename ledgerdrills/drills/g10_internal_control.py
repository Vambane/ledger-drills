"""Grade 10 Internal control: identify the basic control process each measure uses."""
from __future__ import annotations

import random

from ..curriculum import CapsPlacement, place
from . import register
from ._g10 import BUSINESSES, CAPS_SRC, SOURCE_CAPS, FieldsDrill, Pick

OPTIONS = ("Division of duties", "Physical control over assets", "Proper documentation",
           "Regular checks and reconciliations")
POOL = [
    ("The person who receives cash does not record it in the Cash Receipts Journal.",
     "Division of duties"),
    ("The clerk who orders stock is not the person who pays the supplier.", "Division of duties"),
    ("Trading stock is kept in a locked storeroom.", "Physical control over assets"),
    ("Cash takings are kept in a safe until they are deposited.", "Physical control over assets"),
    ("Every credit sale is recorded on a pre-numbered invoice.", "Proper documentation"),
    ("Each petty cash payment needs a voucher signed by the person who received the money.",
     "Proper documentation"),
    ("The bank statement is compared with the cash journals every month.",
     "Regular checks and reconciliations"),
    ("Stock is counted at the end of each month and compared with the stock records.",
     "Regular checks and reconciliations"),
]


class InternalControlDrill(FieldsDrill):
    id = "g10-internal-control"
    topic = "Internal control"
    title = "Internal control: basic processes"

    def build(self, seed: int):
        rng = random.Random(seed)
        _, business, town = rng.choice(BUSINESSES)
        picks = rng.sample(POOL, 5)
        items = [Pick(f"c{i + 1}", f"{i + 1}. {text}", OPTIONS, answer)
                 for i, (text, answer) in enumerate(picks)]
        notes = ("Internal control is the set of measures that protect assets and keep records "
                 "reliable. Splitting tasks stops one person hiding an error or theft; locks and "
                 "safes protect assets; numbered documents leave a trail; regular counts and "
                 "comparisons find differences early.")
        q = self.question(seed, f"{business} uses the measures below. Choose the control process "
                          "each one shows.", [("Business", f"{business}, {town}")], items, notes,
                          SOURCE_CAPS)
        return q, items


DRILL = register(InternalControlDrill())
place(DRILL.id, CapsPlacement(10, 1, 1, "Internal control: basic internal control processes",
                              CAPS_SRC))
