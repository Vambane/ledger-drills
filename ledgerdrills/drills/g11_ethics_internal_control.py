"""Grade 11 ethics and internal control: identify the principle or control in a scenario."""
from __future__ import annotations

from . import register
from ._g11 import Choice, FieldsDrill, g11_place, shuffled

ETHICS = ["Accountability", "Transparency", "Confidentiality", "Integrity"]
CONTROLS = ["Division of duties", "Documentation", "Physical controls", "Internal audit"]
ETHICS_CASES = [
    ("The club treasurer will not let members see the bank statements at the AGM.",
     "Transparency"),
    ("The partners pin the audited financial statements on the staff notice board.",
     "Transparency"),
    ("The manager has to explain to the partners why repairs cost far more than budgeted.",
     "Accountability"),
    ("Each committee member signs for the money they spend and reports on it at meetings.",
     "Accountability"),
    ("The bookkeeper tells a friend what the other employees earn.", "Confidentiality"),
    ("A bank clerk discusses a client's overdraft with the client's neighbour.",
     "Confidentiality"),
    ("A cashier rings up cash sales at a lower amount and keeps the difference.", "Integrity"),
    ("A salesperson reports an undercharged customer, though nobody would have noticed.",
     "Integrity"),
]
CONTROL_CASES = [
    ("The employee who receives cash is not the one who writes up the Cash Receipts Journal.",
     "Division of duties"),
    ("The buyer places orders, but the storeman receives and checks the goods.",
     "Division of duties"),
    ("Every cash sale is supported by a pre-numbered receipt.", "Documentation"),
    ("No payment is made without an approved and signed supplier's invoice.", "Documentation"),
    ("Trading stock is kept in a locked storeroom watched by cameras.", "Physical controls"),
    ("Cash is banked daily and only the manager holds the safe keys.", "Physical controls"),
    ("An employee outside the sales department does surprise stock counts and reports to the "
     "partners.", "Internal audit"),
    ("A staff member regularly tests whether the control procedures are followed and reports "
     "findings to the owners.", "Internal audit"),
]


class EthicsInternalControlDrill(FieldsDrill):
    id = "g11-ethics-internal-control"
    topic = "Ethics and internal control"
    title = "Ethics and internal control scenarios"

    def parts(self, rng):
        cases = ([(t, a, ETHICS) for t, a in rng.sample(ETHICS_CASES, 3)]
                 + [(t, a, CONTROLS) for t, a in rng.sample(CONTROL_CASES, 3)])
        parts, facts = [], []
        for i, (text, answer, options) in enumerate(cases):
            kind = "ethical principle" if options is ETHICS else "internal control"
            parts.append(Choice(f"c{i + 1}", f"Scenario {i + 1}: {kind}",
                                shuffled(rng, options), answer, 2))
            facts.append((f"Scenario {i + 1}", text))
        notes = ("Accountability means answering for your decisions and the resources you "
                 "manage; transparency means open, honest reporting; confidentiality protects "
                 "private information; integrity is honesty when nobody is checking. Division of "
                 "duties stops one person from handling a whole transaction; documentation leaves "
                 "a written trail; physical controls protect assets; internal audit checks that "
                 "the controls work.")
        return parts, "Choose the best answer for each scenario.", facts, notes


DRILL = register(EthicsInternalControlDrill())
g11_place(DRILL.id, 1, "Ethics and internal control (integrated with all topics)")
