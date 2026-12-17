"""Grade 10 Ethics: name the ethical principle a business scenario breaches."""
from __future__ import annotations

import random

from ..curriculum import CapsPlacement, place
from . import register
from ._g10 import BUSINESSES, CAPS_SRC, SOURCE_CAPS, FieldsDrill, Pick

OPTIONS = ("Honesty", "Fairness", "Confidentiality", "Accountability", "Transparency")
POOL = [
    ("A cashier keeps some of the cash takings and records a lower amount.", "Honesty"),
    ("A salesperson promises a product will last ten years, knowing it lasts two.", "Honesty"),
    ("The bookkeeper tells a friend what each employee earns.", "Confidentiality"),
    ("Customers' ID numbers from credit applications are pinned on a notice board.",
     "Confidentiality"),
    ("Two shop assistants doing the same work are paid different wages because of gender.",
     "Fairness"),
    ("The buyer gives a supply contract to a cousin without asking other suppliers for quotes.",
     "Fairness"),
    ("The owner hides an existing loan when applying to the bank for an overdraft.",
     "Transparency"),
    ("The manager will not show the owner the bank statements when asked.", "Transparency"),
    ("Nobody signs when stock leaves the storeroom, so losses cannot be traced to anyone.",
     "Accountability"),
    ("The petty cashier refuses to explain a shortage and says it is not their job.",
     "Accountability"),
]


class EthicsDrill(FieldsDrill):
    id = "g10-ethics"
    topic = "Ethics"
    title = "Ethics: principles in business"

    def build(self, seed: int):
        rng = random.Random(seed)
        _, business, town = rng.choice(BUSINESSES)
        picks = rng.sample(POOL, 5)
        items = [Pick(f"s{i + 1}", f"{i + 1}. {text} Which principle is not upheld?", OPTIONS,
                      answer, marks=2) for i, (text, answer) in enumerate(picks)]
        notes = ("Honesty is about telling the truth and not stealing; fairness is about treating "
                 "people and suppliers equally; confidentiality protects private information; "
                 "accountability means someone answers for each task or asset; transparency means "
                 "the people entitled to information can see it.")
        q = self.question(seed, f"Read each situation at {business}, {town}, and choose the ethical "
                          "principle that is not being upheld.",
                          [("Business", f"{business}, {town}")], items, notes, SOURCE_CAPS)
        return q, items


DRILL = register(EthicsDrill())
place(DRILL.id, CapsPlacement(10, 1, 1, "Ethics: code of ethics and basic principles of ethics",
                              CAPS_SRC))
