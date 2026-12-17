"""Grade 12 Paper 2: debtors, creditors and bank reconciliations."""
from __future__ import annotations

import random

from ..curriculum import CapsPlacement, place
from ..marking import FieldSpec
from ..money import fmt
from . import register
from ._g12p2_common import BASE_SOURCES, BUSINESSES, PEOPLE, D, P2Drill, val

CAPS_TOPIC = ("Reconciliations: analysis and interpretation of bank, debtors' and creditors' "
              "reconciliations")


def _r(rng, lo, hi, step=10):
    return D(rng.randrange(lo, hi + 1, step))


# ---------------------------------------------------------------- debtors
# Each error: (text, effect on control, {debtor index: effect on list}).
def _debtor_errors(rng, names, balances):
    a, b, c, d = _r(rng, 1200, 9000), _r(rng, 800, 6000), _r(rng, 900, 9000, 100), _r(rng, 150, 900)
    e = _r(rng, 300, 2000)
    e_wrong = e + D(rng.choice([90, 180, 270, 450]))
    f = balances[2]
    return [
        (f"An invoice for goods sold on credit to {names[0]}, {fmt(a)}, was not recorded at all.",
         a, {0: a}),
        (f"A receipt of {fmt(b)} from {names[1]} was posted to the wrong side of the debtor's "
         "account in the Debtors' Ledger. The Cash Receipts Journal was correct.", D(0), {1: -2 * b}),
        (f"The Debtors' Journal total was undercast by {fmt(c)}.", c, {}),
        (f"Interest of {fmt(d)} on {names[2]}'s overdue account was posted to the Debtors' "
         "Ledger but never journalised in the General Journal.", d, {}),
        (f"A credit note for {fmt(e)} issued to {names[3]} for goods returned was recorded "
         f"in the Debtors' Allowances Journal and posted as {fmt(e_wrong)}.",
         e_wrong - e, {3: e_wrong - e}),
        (f"{names[2]}'s balance of {fmt(f)} in the Debtors' Ledger was copied onto the "
         f"Debtors' List as {fmt(f - 90)}.", D(0), {2: D(90)}),
    ]


class DebtorsReconciliationDrill(P2Drill):
    id = "g12p2-debtors-reconciliation"
    topic = "Reconciliations"
    title = "Debtors' Control and Debtors' List"

    def build(self, seed):
        rng = random.Random(seed)
        names = rng.sample(PEOPLE, 4)
        correct_list = [_r(rng, 32000, 80000, 100) for _ in names]
        errors = rng.sample(_debtor_errors(rng, names, correct_list), 4)
        list_adj = [sum((err[2].get(i, D(0)) for err in errors), D(0)) for i in range(4)]
        given_list = [c - a for c, a in zip(correct_list, list_adj)]
        correct_total = sum(correct_list, D(0))
        ctrl_adj = [err[1] for err in errors]
        given_ctrl = correct_total - sum(ctrl_adj, D(0))

        items = [FieldSpec(f"ctrl_{n}", f"Error ({n + 1}): change to Debtors' Control "
                           "(+ or -, 0 if none)", ctrl_adj[n]) for n in range(4)]

        def c_ctrl(v):
            return given_ctrl + sum((val(v, f"ctrl_{n}", ctrl_adj[n]) for n in range(4)), D(0))
        items.append(FieldSpec("ctrl_correct", "Correct balance of Debtors' Control",
                               correct_total, marks=2, compute=c_ctrl))
        for i, nm in enumerate(names):
            items.append(FieldSpec(f"debtor_{i}", f"Correct balance: {nm}", correct_list[i],
                                   marks=2 if list_adj[i] else 1))

        def c_total(v):
            return sum((val(v, f"debtor_{i}", correct_list[i]) for i in range(4)), D(0))
        items.append(FieldSpec("list_total", "Correct total of the Debtors' List", correct_total,
                               compute=c_total))
        facts = [("Debtors' Control balance (before corrections)", fmt(given_ctrl))]
        facts += [(f"Debtors' List: {nm}", fmt(g)) for nm, g in zip(names, given_list)]
        facts += [(f"Error ({n + 1})", err[0]) for n, err in enumerate(errors)]
        notes = ("Ask for each error whether it touched a journal total (then the control "
                 "account changes) or only a debtor's account (then only the list changes). A "
                 "posting to the wrong side must be reversed and then posted correctly, so it "
                 "moves the balance by twice the amount. Once corrected, the control balance and "
                 "the list total must agree.")
        return self.fields_question(
            seed, f"{rng.choice(BUSINESSES)} Traders found that the Debtors' Control balance does "
            "not agree with the Debtors' List at month end. Use the errors below to correct both.",
            facts, items, notes, rng,
            check=dict(control=correct_total, list_total=sum(correct_list, D(0))))


# ---------------------------------------------------------------- creditors
def _creditor_items(rng, supplier):
    a, b, c, d = _r(rng, 2000, 12000), _r(rng, 3000, 15000, 100), _r(rng, 100, 900), _r(rng, 400, 3000)
    e = _r(rng, 1000, 8000)
    f, g = _r(rng, 80, 600), _r(rng, 1000, 7000)
    return [
        (f"Invoice for {fmt(a)} on the statement was not recorded in the Creditors' Journal.",
         a, D(0)),
        (f"An EFT of {fmt(b)} made on the last day of the month does not appear on the "
         "statement.", D(0), -b),
        (f"{supplier} agreed to a discount of {fmt(c)} for early payment but it is not on the "
         "statement. It was recorded in our books.", D(0), -c),
        (f"Goods returned, {fmt(d)}, were recorded in our books but not on the statement.",
         D(0), -d),
        (f"An invoice of {fmt(e + 90)} was recorded in the Creditors' Journal as {fmt(e)}.",
         D(90), D(0)),
        (f"Interest of {fmt(f)} was charged on the statement in error; the account is paid "
         "on time.", D(0), -f),
        (f"An invoice of {fmt(g)} appears twice on the statement.", D(0), -g),
    ]


class CreditorsReconciliationDrill(P2Drill):
    id = "g12p2-creditors-reconciliation"
    topic = "Reconciliations"
    title = "Creditors' reconciliation"

    def build(self, seed):
        rng = random.Random(seed)
        supplier = rng.choice(["Cape Wholesalers", "Highveld Suppliers", "Ubuntu Distributors",
                               "Karoo Trading Co.", "Ithala Packaging"])
        found = rng.sample(_creditor_items(rng, supplier), 4)
        correct = _r(rng, 20000, 80000, 100)
        led_adj = [x[1] for x in found]
        st_adj = [x[2] for x in found]
        given_led = correct - sum(led_adj, D(0))
        given_st = correct - sum(st_adj, D(0))
        items = []
        for n in range(4):
            items.append(FieldSpec(f"led_{n}", f"Item ({n + 1}): change to Creditors' Ledger "
                                   "balance (+ or -, 0 if none)", led_adj[n]))
            items.append(FieldSpec(f"st_{n}", f"Item ({n + 1}): change to statement balance "
                                   "(+ or -, 0 if none)", st_adj[n]))

        def c_led(v):
            return given_led + sum((val(v, f"led_{n}", led_adj[n]) for n in range(4)), D(0))

        def c_st(v):
            return given_st + sum((val(v, f"st_{n}", st_adj[n]) for n in range(4)), D(0))
        items += [FieldSpec("led_correct", "Correct Creditors' Ledger balance", correct,
                            marks=2, compute=c_led),
                  FieldSpec("st_correct", "Statement balance after adjustments", correct,
                            marks=2, compute=c_st)]
        facts = [(f"{supplier}: balance in the Creditors' Ledger", fmt(given_led)),
                 (f"{supplier}: balance on the creditor's statement", fmt(given_st))]
        facts += [(f"Item ({n + 1})", x[0]) for n, x in enumerate(found)]
        notes = ("Errors and omissions in our own books change the Creditors' Ledger; items the "
                 "supplier has wrong, or has not yet received, change the statement. Read the "
                 "statement as the supplier's debtor account for us: our payments and returns "
                 "reduce it. After adjusting, both balances must be the same.")
        return self.fields_question(
            seed, f"{rng.choice(BUSINESSES)} Stores compares its account for {supplier} with the "
            "statement received at month end. Show how each item changes the two balances.",
            facts, items, notes, rng, check=dict(ledger=correct, statement=correct))


# ---------------------------------------------------------------- bank
class BankReconciliationDrill(P2Drill):
    id = "g12p2-bank-reconciliation"
    topic = "Reconciliations"
    title = "Bank account and bank reconciliation statement"

    def build(self, seed):
        rng = random.Random(seed)
        prov = _r(rng, 6000, 40000)
        charges, interest = _r(rng, 180, 650), _r(rng, 60, 400)
        debit_order, direct = _r(rng, 900, 3500), _r(rng, 2000, 12000)
        dep_true = _r(rng, 3000, 9000)
        dep_wrong = dep_true - _r(rng, 90, 900, 90)
        crj = interest + direct + (dep_true - dep_wrong)
        cpj = charges + debit_order
        corrected = prov + crj - cpj
        out_dep, out_eft = _r(rng, 4000, 20000), _r(rng, 3000, 18000)
        bank_err = _r(rng, 500, 4000)
        stmt = corrected - out_dep + out_eft - bank_err
        if stmt <= 0:
            out_eft += 25000
            stmt += 25000
        biz = rng.choice(BUSINESSES)
        facts = [
            ("Bank account balance before entries below (favourable)", fmt(prov)),
            ("Bank charges on the statement, not in the journals", fmt(charges)),
            ("Interest on the favourable balance, not in the journals", fmt(interest)),
            ("Debit order for insurance, not in the journals", fmt(debit_order)),
            ("EFT received directly from a debtor, not in the journals", fmt(direct)),
            ("Deposit recorded in the CRJ", f"{fmt(dep_wrong)}; the bank statement correctly "
             f"shows {fmt(dep_true)}"),
            ("Balance per bank statement (favourable)", fmt(stmt)),
            ("Deposit in the CRJ not yet on the statement", fmt(out_dep)),
            ("EFT payment in the CPJ not yet on the statement", fmt(out_eft)),
            ("Amount debited by the bank in error (another client's)", fmt(bank_err)),
        ]

        def c_bal(v):
            return prov + val(v, "crj", crj) - val(v, "cpj", cpj)

        def c_end(v):
            return (stmt + val(v, "rec_dep", out_dep) + val(v, "rec_eft", -out_eft)
                    + val(v, "rec_err", bank_err))
        items = [
            FieldSpec("crj", "Total of extra receipts to enter in the CRJ", crj, marks=3),
            FieldSpec("cpj", "Total of extra payments to enter in the CPJ", cpj, marks=2),
            FieldSpec("bank_balance", "Correct bank account balance", corrected, compute=c_bal),
            FieldSpec("rec_dep", "Reconciliation: outstanding deposit (+ or -)", out_dep),
            FieldSpec("rec_eft", "Reconciliation: outstanding EFT (+ or -)", -out_eft),
            FieldSpec("rec_err", "Reconciliation: bank error (+ or -)", bank_err),
            FieldSpec("rec_end", "Reconciliation: balance per bank account", corrected,
                      compute=c_end),
        ]
        notes = ("First bring the bank account up to date: anything the bank has processed that "
                 "is not in the journals goes into the CRJ or CPJ, and an under-recorded deposit "
                 "is a further receipt. Then start the one-column statement with the bank "
                 "statement balance (favourable is positive), add deposits the bank has not yet "
                 "received, subtract EFTs it has not yet processed, and add back the bank's own "
                 "error. The result must equal the corrected bank account.")
        return self.fields_question(
            seed, f"{biz} Enterprises is reconciling its bank account at month end. Show "
            "decreases as negative amounts in the reconciliation.",
            facts, items, notes, rng, check=dict(corrected=corrected, statement=stmt,
                                                 recon_end=stmt + out_dep - out_eft + bank_err))


DEBTORS = register(DebtorsReconciliationDrill())
CREDITORS = register(CreditorsReconciliationDrill())
BANK = register(BankReconciliationDrill())
_SRC = BASE_SOURCES + ("nsc-2024-nov-p2-mg", "nsc-2024-mj-p2-mg", "nsc-2024-mj-p2-qp")
for _d in (DEBTORS, CREDITORS, BANK):
    place(_d.id, CapsPlacement(12, 2, 2, CAPS_TOPIC, _SRC))
