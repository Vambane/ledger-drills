"""Grade 10 Reconciliation: correct the Debtors control account and the Debtors list."""
from __future__ import annotations

import random
from decimal import Decimal

from ..curriculum import CapsPlacement, place
from . import register
from ._g10 import BUSINESSES, CAPS_SRC, DEBTORS, SOURCE_CAPS, FieldsDrill, Num, rands, val


def _errors(rng):
    r = lambda lo, hi, step: Decimal(rng.randrange(lo, hi, step))  # noqa: E731
    d1, d2 = rng.sample(DEBTORS, 2)
    out = []  # (text, effect on control, effect on list)
    x = r(100, 2000, 10)
    out.append((f"The Debtors Journal was undercast by {rands(x)}", x, Decimal(0)))
    a = r(1000, 5000, 10)
    b = a - r(100, 900, 10)
    out.append((f"An invoice of {rands(a)} was posted to {d1}'s account as {rands(b)}",
                Decimal(0), a - b))
    x = r(200, 3000, 10)
    out.append((f"A receipt of {rands(x)} from {d2} was posted to the debit side of the "
                "debtor's account", Decimal(0), -2 * x))
    x = r(100, 1500, 10)
    out.append((f"A credit note of {rands(x)} issued to {d1} was not posted to the debtor's "
                "account", Decimal(0), -x))
    x = r(500, 4000, 10)
    out.append((f"An invoice of {rands(x)} was posted to {d2}'s account instead of {d1}'s",
                Decimal(0), Decimal(0)))
    x = r(20, 400, 5)
    out.append((f"Interest of {rands(x)} on {d2}'s overdue account was posted to the debtor's "
                "account but not recorded in the General Journal", x, Decimal(0)))
    a = r(800, 4000, 10)
    b = a - r(100, 700, 10)
    out.append((f"The Debtors Allowances Journal total of {rands(b)} was posted to the control "
                f"account as {rands(a)}", a - b, Decimal(0)))
    return out


class DebtorsListDrill(FieldsDrill):
    id = "g10-debtors-list"
    topic = "Reconciliations"
    title = "Debtors list and Debtors control"

    def build(self, seed: int):
        rng = random.Random(seed)
        _, business, town = rng.choice(BUSINESSES)
        errors = rng.sample(_errors(rng), 3)
        true = Decimal(rng.randrange(20000, 60000, 10))
        ctrl_given = true - sum(e[1] for e in errors)
        list_given = true - sum(e[2] for e in errors)
        items = []
        for i, (text, c, l) in enumerate(errors):
            items += [Num(f"c{i + 1}", f"{i + 1}. {text}: change to Debtors control", c),
                      Num(f"l{i + 1}", f"{i + 1}. {text}: change to Debtors list", l)]
        n = len(errors)
        items += [
            Num("ctrl", "Correct balance of Debtors control", true, marks=2,
                compute=lambda v: ctrl_given + sum(val(v, f"c{i + 1}", errors[i][1])
                                                   for i in range(n))),
            Num("list", "Correct total of the Debtors list", true, marks=2,
                compute=lambda v: list_given + sum(val(v, f"l{i + 1}", errors[i][2])
                                                   for i in range(n)))]
        notes = ("Errors in a journal total or in posting a total affect only the control "
                 "account; errors in posting to one debtor's account affect only the list. A "
                 "credit posted as a debit is out by twice the amount. Posting to the wrong "
                 "debtor changes neither total. After correction the two figures must agree.")
        q = self.question(seed, f"The Debtors control balance of {business} does not agree with "
                          "the Debtors list. Show the change each error needs (negative to "
                          "reduce, 0 for none), then the corrected totals.",
                          [("Business", f"{business}, {town}"),
                           ("Debtors control balance", rands(ctrl_given)),
                           ("Debtors list total", rands(list_given))], items, notes, SOURCE_CAPS)
        return q, items


DRILL = register(DebtorsListDrill())
place(DRILL.id, CapsPlacement(10, 1, 1, "Reconciliations: preparation of debtors' and creditors' "
                              "lists to agree to control accounts", CAPS_SRC))
