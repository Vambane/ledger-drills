"""Grade 10 GAAP principles: match each situation to the principle it applies."""
from __future__ import annotations

import random

from ..curriculum import CapsPlacement, place
from . import register
from ._g10 import BUSINESSES, CAPS_SRC, SOURCE_CAPS, FieldsDrill, Pick

OPTIONS = ("Historical cost", "Prudence", "Materiality", "Business entity rule", "Going concern",
           "Matching")
POOL = [
    ("A delivery van is recorded at the R280 000 paid for it, though the same van now sells for "
     "R300 000.", "Historical cost"),
    ("Land bought for R500 000 stays in the books at R500 000 after its market value rises.",
     "Historical cost"),
    ("A debtor who cannot be traced is written off instead of being kept as an asset.",
     "Prudence"),
    ("Damaged stock is valued at the lower amount it can now be sold for, not at cost.",
     "Prudence"),
    ("A R40 stapler is recorded as stationery, not as equipment.", "Materiality"),
    ("A large fire loss is shown as a separate item so users of the statements notice it.",
     "Materiality"),
    ("The owner's private car insurance, paid by the business, is debited to Drawings.",
     "Business entity rule"),
    ("The owner's home electricity account is not recorded as a business expense.",
     "Business entity rule"),
    ("Equipment is shown at carrying value, not at what it would fetch if the shop closed today.",
     "Going concern"),
    ("The statements are prepared on the basis that the business will keep trading next year.",
     "Going concern"),
    ("Insurance paid in advance for next year is taken out of this year's insurance expense.",
     "Matching"),
    ("Telephone costs for the last month, not yet paid, are added to this year's expense.",
     "Matching"),
]


class GaapPrinciplesDrill(FieldsDrill):
    id = "g10-gaap-principles"
    topic = "GAAP principles"
    title = "GAAP principles"

    def build(self, seed: int):
        rng = random.Random(seed)
        _, business, town = rng.choice(BUSINESSES)
        picks = rng.sample(POOL, 5)
        items = [Pick(f"p{i + 1}", f"{i + 1}. {text}", OPTIONS, answer)
                 for i, (text, answer) in enumerate(picks)]
        notes = ("Historical cost: record assets at the price paid for them. Prudence: do not "
                 "overstate assets or profit. Materiality: treat an item by how much it matters "
                 "to users. Business entity: keep the owner's private affairs out of the "
                 "business books. Going concern: assume the business carries on. Matching: "
                 "put income and expenses in the period they belong to.")
        q = self.question(seed, f"{business} applies GAAP. Choose the principle applied in each "
                          "situation.", [("Business", f"{business}, {town}")], items, notes,
                          SOURCE_CAPS)
        return q, items


DRILL = register(GaapPrinciplesDrill())
place(DRILL.id, CapsPlacement(10, 1, 1, "Accounting principles: GAAP (historical cost, prudence, "
                              "materiality, business entity rule, going concern, matching)", CAPS_SRC))
