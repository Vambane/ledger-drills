"""Grade 10 Ethics: basic principles of ethical business conduct.

The 2023/24 DBE Grade 10 Annual Teaching Plan (term 1) names the basic principles as
leadership, discipline, transparency, accountability, fairness, sustainability and
responsible management. Each scenario shows one principle being upheld.
"""
from __future__ import annotations

import random

from ..curriculum import CapsPlacement, place
from . import register
from ._g10 import BUSINESSES, CAPS_SRC, SOURCE_CAPS, FieldsDrill, Pick

OPTIONS = ("Leadership", "Discipline", "Transparency", "Accountability", "Fairness",
           "Sustainability", "Responsible management")
POOL = [
    ("The owner arrives on time, follows the same rules as the staff and sets the example.",
     "Leadership"),
    ("The manager guides staff through a new procedure and takes the lead when problems come up.",
     "Leadership"),
    ("A worker who breaks the cash-handling rules gets the written warning the policy sets out.",
     "Discipline"),
    ("Procedures are followed every day, even when the shop is very busy.", "Discipline"),
    ("The owner gives the bank the full financial statements when asking for a loan.",
     "Transparency"),
    ("Prices and credit terms are displayed clearly so customers know what they will pay.",
     "Transparency"),
    ("Each cashier signs for a float and answers for any shortage at the end of the shift.",
     "Accountability"),
    ("The storeman signs for all stock received, so the storeman answers for it.",
     "Accountability"),
    ("All suppliers are asked for quotes and the best quote wins the contract.", "Fairness"),
    ("Workers doing the same job are paid the same wage.", "Fairness"),
    ("The business uses recycled packaging and plans so that it can keep trading for many years.",
     "Sustainability"),
    ("Solar panels are installed to cut electricity use and costs over the long term.",
     "Sustainability"),
    ("The owner uses the business's money carefully, avoids waste and pays debts on time.",
     "Responsible management"),
    ("Profits are reinvested wisely instead of being spent on luxuries the business does not need.",
     "Responsible management"),
]


class EthicsBusinessPrinciplesDrill(FieldsDrill):
    id = "g10-ethics-business-principles"
    topic = "Ethics"
    title = "Ethics: basic principles for businesses"

    def build(self, seed: int):
        rng = random.Random(seed)
        _, business, town = rng.choice(BUSINESSES)
        chosen = rng.sample(OPTIONS, 5)
        picks = [rng.choice([p for p in POOL if p[1] == c]) for c in chosen]
        items = [Pick(f"e{i + 1}", f"{i + 1}. {text} Which principle is being upheld?", OPTIONS,
                      answer, marks=2) for i, (text, answer) in enumerate(picks)]
        notes = ("Leadership: managers set the example and guide others. Discipline: rules and "
                 "procedures are kept, and breaking them has consequences. Transparency: people who "
                 "are entitled to information can see it. Accountability: someone answers for each "
                 "task or asset. Fairness: people and suppliers are treated equally. "
                 "Sustainability: the business protects resources so it can carry on in future. "
                 "Responsible management: resources are used carefully and wisely.")
        q = self.question(seed, f"Read each situation at {business}, {town}, and choose the "
                          "ethical principle it shows.", [("Business", f"{business}, {town}")],
                          items, notes, SOURCE_CAPS)
        return q, items


DRILL = register(EthicsBusinessPrinciplesDrill())
place(DRILL.id, CapsPlacement(10, 1, 1, "Ethics: basic principles (leadership, discipline, "
                              "transparency, accountability, fairness, sustainability and "
                              "responsible management)", CAPS_SRC))
