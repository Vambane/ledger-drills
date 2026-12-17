"""Grade 11 GAAP principles: match each situation to the principle it applies."""
from __future__ import annotations

from . import register
from ._g11 import Choice, FieldsDrill, g11_place, shuffled

PRINCIPLES = ["Historical cost", "Prudence", "Materiality", "Business entity", "Going concern",
              "Matching"]
SITUATIONS = [
    ("Land bought ten years ago is still shown at the price paid, although it is now worth "
     "much more.", "Historical cost"),
    ("New equipment is recorded at the R48 000 actually paid, not the supplier's list price of "
     "R55 000.", "Historical cost"),
    ("A provision is made for debtors who may not pay.", "Prudence"),
    ("Trading stock is valued at the lower of cost and what it can now be sold for.", "Prudence"),
    ("A R90 stapler is recorded as stationery, not as equipment.", "Materiality"),
    ("Petty differences of a few rand are not investigated in a large business.", "Materiality"),
    ("A partner's home electricity paid from the business bank account is recorded as drawings.",
     "Business entity"),
    ("The partners' private cars are not shown in the partnership's Balance Sheet.",
     "Business entity"),
    ("Assets are shown at carrying value, not at forced-sale value, because the business will "
     "keep trading.", "Going concern"),
    ("Insurance paid for next year is left out of this year's expenses.", "Matching"),
    ("Interest earned on a fixed deposit but not yet received is included in this year's "
     "income.", "Matching"),
]


class GaapPrinciplesDrill(FieldsDrill):
    id = "g11-gaap-principles"
    topic = "GAAP principles"
    title = "GAAP principles in a partnership"

    def parts(self, rng):
        picks = rng.sample(SITUATIONS, 5)
        parts = [Choice(f"s{i + 1}", f"Situation {i + 1}: principle applied",
                        shuffled(rng, PRINCIPLES), answer, 2)
                 for i, (_, answer) in enumerate(picks)]
        facts = [(f"Situation {i + 1}", text) for i, (text, _) in enumerate(picks)]
        notes = ("Historical cost: record assets at what was paid. Prudence: do not overstate "
                 "assets or income. Materiality: small amounts need not be treated separately. "
                 "Business entity: the owners' private affairs are kept out of the business "
                 "records. Going concern: assume the business will continue. Matching: income and "
                 "expenses belong to the period they relate to.")
        return parts, "Choose the GAAP principle that each situation applies.", facts, notes


DRILL = register(GaapPrinciplesDrill())
g11_place(DRILL.id, 1, "Financial accounting of partnerships: GAAP principles")
