"""Grade 10 Internal control: the five components and the areas they protect.

The 2023/24 DBE Grade 10 Annual Teaching Plan (term 1) lists the basic internal control
processes as the control environment, risk assessment, control activities supported by
policies and procedures, information and communication, and monitoring, and asks for
controls over cash, stock, debtors and creditors, and fixed assets.
"""
from __future__ import annotations

import random

from ..curriculum import CapsPlacement, place
from . import register
from ._g10 import BUSINESSES, CAPS_SRC, SOURCE_CAPS, FieldsDrill, Pick

COMPONENTS = ("Control environment", "Risk assessment", "Control activities",
              "Information and communication", "Monitoring")
AREAS = ("Cash", "Trading stock", "Debtors and creditors", "Fixed assets")

COMPONENT_POOL = [
    ("The owner has every worker sign a written code of conduct and follows it too.",
     "Control environment"),
    ("Only people with checked references and the right training are employed.",
     "Control environment"),
    ("The owner lists the ways stock could go missing and rates how likely each one is.",
     "Risk assessment"),
    ("Before opening a second shop, the owner works out where cash could be stolen or "
     "recorded wrongly.", "Risk assessment"),
    ("The manager must approve and sign every order before stock is bought on credit.",
     "Control activities"),
    ("Cash is banked every day and the deposit slip is filed with the cash register roll.",
     "Control activities"),
    ("A staff manual explains how cash, stock and credit must be handled, and every new worker "
     "gets one.", "Information and communication"),
    ("The accounting system prints a weekly report of stock levels and overdue debtors for "
     "the owner.", "Information and communication"),
    ("Each month the owner checks whether staff follow the cash procedures and fixes any "
     "weakness found.", "Monitoring"),
    ("An outside bookkeeper visits every quarter to test whether the controls still work.",
     "Monitoring"),
]
AREA_POOL = [
    ("Cash takings are counted by two people and banked daily.", "Cash"),
    ("Petty cash is kept on the imprest system and every payment needs a voucher.", "Cash"),
    ("Stock leaves the storeroom only against a signed requisition.", "Trading stock"),
    ("Stock is counted every month and compared with the stock records.", "Trading stock"),
    ("Credit is given only after the customer's credit record has been checked.",
     "Debtors and creditors"),
    ("Statements from suppliers are compared with the Creditors Ledger every month.",
     "Debtors and creditors"),
    ("Every computer has an asset number and is listed in the fixed asset register.",
     "Fixed assets"),
    ("Delivery vehicles are locked in a yard at night and a logbook records every trip.",
     "Fixed assets"),
]


class InternalControlComponentsDrill(FieldsDrill):
    id = "g10-internal-control-components"
    topic = "Internal control"
    title = "Internal control: components and areas of control"

    def build(self, seed: int):
        rng = random.Random(seed)
        _, business, town = rng.choice(BUSINESSES)
        comps = rng.sample(COMPONENT_POOL, 5)
        areas = rng.sample(AREA_POOL, 3)
        items = [Pick(f"c{i + 1}", f"{i + 1}. {text} Which component of internal control is this?",
                      COMPONENTS, answer) for i, (text, answer) in enumerate(comps)]
        items += [Pick(f"a{i + 1}", f"{i + 6}. {text} Which area does this control protect?",
                       AREAS, answer) for i, (text, answer) in enumerate(areas)]
        notes = ("The control environment is the attitude and example set by the owner and "
                 "managers. Risk assessment means finding what could go wrong and how likely it is. "
                 "Control activities are the policies and procedures that stop or find errors and "
                 "theft (authorisation, division of duties, safes, documents, reconciliations). "
                 "Information and communication is how procedures and reports reach the right "
                 "people. Monitoring checks that the controls keep working.")
        q = self.question(seed, f"Read how {business} controls its business, then answer the "
                          "questions.", [("Business", f"{business}, {town}")], items, notes,
                          SOURCE_CAPS)
        return q, items


DRILL = register(InternalControlComponentsDrill())
place(DRILL.id, CapsPlacement(10, 1, 1, "Internal control: meaning of internal control and the "
                              "basic processes (control environment, risk assessment, control "
                              "activities, information and communication, monitoring)", CAPS_SRC))
