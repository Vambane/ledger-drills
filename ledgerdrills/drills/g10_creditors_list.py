"""Grade 10 Reconciliation: correct the Creditors control account and the Creditors list."""
from __future__ import annotations

import random
from decimal import Decimal

from ..curriculum import CapsPlacement, place
from . import register
from ._g10 import BUSINESSES, CAPS_SRC, CREDITORS, SOURCE_CAPS, FieldsDrill, Num, rands, val


def _errors(rng):
    """(text, change to the control balance, change to the list total). Creditors have credit
    balances, so a change that makes what is owed bigger is positive."""
    r = lambda lo, hi, step: Decimal(rng.randrange(lo, hi, step))  # noqa: E731
    c1, c2 = rng.sample(CREDITORS, 2)
    out = []
    x = r(100, 2000, 10)
    out.append((f"The Creditors Journal was undercast by {rands(x)}", x, Decimal(0)))
    a = r(1000, 5000, 10)
    b = a - r(100, 900, 10)
    out.append((f"An invoice of {rands(a)} from {c1} was posted to the creditor's account as "
                f"{rands(b)}", Decimal(0), a - b))
    x = r(200, 3000, 10)
    out.append((f"A payment of {rands(x)} to {c2} was posted to the credit side of the "
                "creditor's account", Decimal(0), -2 * x))
    x = r(100, 1500, 10)
    out.append((f"A credit note of {rands(x)} received from {c1} for goods returned was not "
                "posted to the creditor's account", Decimal(0), -x))
    x = r(500, 4000, 10)
    out.append((f"An invoice of {rands(x)} from {c1} was posted to {c2}'s account",
                Decimal(0), Decimal(0)))
    x = r(20, 400, 5)
    out.append((f"Interest of {rands(x)} charged by {c2} on the overdue account was posted to "
                "the creditor's account but not recorded in the General Journal", x, Decimal(0)))
    a = r(800, 4000, 10)
    b = a - r(100, 700, 10)
    out.append((f"The Creditors Allowances Journal total of {rands(b)} was posted to the control "
                f"account as {rands(a)}", a - b, Decimal(0)))
    return out


class CreditorsListDrill(FieldsDrill):
    id = "g10-creditors-list"
    topic = "Reconciliations"
    title = "Creditors list and Creditors control"

    def build(self, seed: int):
        rng = random.Random(seed)
        _, business, town = rng.choice(BUSINESSES)
        errors = rng.sample(_errors(rng), 3)
        true = Decimal(rng.randrange(20000, 60000, 10))
        ctrl_given = true - sum(e[1] for e in errors)
        list_given = true - sum(e[2] for e in errors)
        items = []
        for i, (text, c, l) in enumerate(errors):
            items += [Num(f"c{i + 1}", f"{i + 1}. {text}: change to Creditors control", c),
                      Num(f"l{i + 1}", f"{i + 1}. {text}: change to Creditors list", l)]
        n = len(errors)
        items += [
            Num("ctrl", "Correct balance of Creditors control", true, marks=2,
                compute=lambda v: ctrl_given + sum(val(v, f"c{i + 1}", errors[i][1])
                                                   for i in range(n))),
            Num("list", "Correct total of the Creditors list", true, marks=2,
                compute=lambda v: list_given + sum(val(v, f"l{i + 1}", errors[i][2])
                                                   for i in range(n)))]
        notes = ("Creditors control has a credit balance: what the business owes. An error in a "
                 "journal total or in posting a total affects only the control account; an error "
                 "in posting to one creditor's account affects only the list. A payment posted to "
                 "the wrong side is out by twice the amount. Posting to the wrong creditor changes "
                 "neither total. After correction the two figures must agree.")
        q = self.question(seed, f"The Creditors control balance of {business} does not agree with "
                          "the Creditors list. Show the change each error needs (negative to "
                          "reduce, 0 for none), then the corrected totals.",
                          [("Business", f"{business}, {town}"),
                           ("Creditors control balance", rands(ctrl_given)),
                           ("Creditors list total", rands(list_given))], items, notes,
                          SOURCE_CAPS)
        return q, items


DRILL = register(CreditorsListDrill())
place(DRILL.id, CapsPlacement(10, 2, 1, "Reconciliations: preparation of the creditors' list to "
                              "agree to the Creditors control account", CAPS_SRC))
