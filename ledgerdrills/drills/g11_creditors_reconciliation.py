"""Grade 11 creditors' reconciliation: correct the creditor's account in the creditors'
ledger and reconcile it with the statement received from the creditor."""
from __future__ import annotations

from decimal import Decimal

from ..marking import FieldSpec
from . import register
from ._g11 import FIRST_NAMES, SURNAMES, FieldsDrill, g11_place, rands, val

SUPPLIERS = ["Wholesalers", "Distributors", "Suppliers", "Trading", "Imports"]


def transpose(rng, amount: int) -> int:
    """Swap two neighbouring, different digits of amount."""
    digits = list(str(amount))
    spots = [i for i in range(len(digits) - 1) if digits[i] != digits[i + 1]
             and not (i == 0 and digits[i + 1] == "0")]
    i = rng.choice(spots)
    digits[i], digits[i + 1] = digits[i + 1], digits[i]
    return int("".join(digits))


class CreditorsReconciliationDrill(FieldsDrill):
    id = "g11-creditors-reconciliation"
    topic = "Reconciliations"
    title = "Creditors' reconciliation statement"

    def parts(self, rng):
        supplier = f"{rng.choice(SURNAMES)} {rng.choice(SUPPLIERS)}"
        buyer = f"{rng.choice(FIRST_NAMES)}'s Store"
        ledger = rng.randrange(12_000, 60_001, 10)
        invoice = rng.randrange(1_500, 9_001, 10)
        discount = rng.randrange(80, 601, 5)
        right = rng.randrange(1_234, 8_999)
        while len(set(str(right))) < 3:
            right += 7
        wrong = transpose(rng, right)
        returns = rng.randrange(300, 2_401, 10)
        payment = rng.randrange(4_000, 20_001, 100)
        error_inv = rng.randrange(900, 5_001, 10)

        adj_err = right - wrong
        corrected = ledger + invoice - discount + adj_err - returns
        stmt = corrected + payment + error_inv

        def c_corr(v):
            return (Decimal(ledger) + val(v, "adj_invoice", invoice) + val(v, "adj_discount", -discount)
                    + val(v, "adj_error", adj_err) + val(v, "adj_returns", -returns))

        def c_stmt(v):
            return val(v, "corrected", corrected) + payment + error_inv

        parts = [
            FieldSpec("adj_invoice", "Creditor's account: invoice not recorded", Decimal(invoice)),
            FieldSpec("adj_discount", "Creditor's account: discount not recorded", Decimal(-discount)),
            FieldSpec("adj_error", "Creditor's account: correction of the posting error",
                      Decimal(adj_err), marks=2),
            FieldSpec("adj_returns", "Creditor's account: credit note not recorded", Decimal(-returns)),
            FieldSpec("corrected", "Correct balance of the creditor's account", Decimal(corrected),
                      marks=2, compute=c_corr),
            FieldSpec("stmt", "Balance per the creditor's statement (reconciled)", Decimal(stmt),
                      marks=2, compute=c_stmt),
        ]
        facts = [
            (f"Account of {supplier} in the creditors' ledger", f"{rands(ledger)} credit"),
            ("Invoice on the statement, not in the Creditors Journal", rands(invoice)),
            ("Discount allowed by the supplier, not recorded by us", rands(discount)),
            ("Invoice posted to the creditor's account as", f"{rands(wrong)}; correct amount "
                                                            f"{rands(right)}"),
            ("Credit note for goods returned, not recorded by us", rands(returns)),
            ("EFT payment made by us on the last day, not on the statement", rands(payment)),
            ("Invoice on the statement that belongs to another customer", rands(error_inv)),
        ]
        notes = (f"Fix our own records first: add the missing invoice (+{rands(invoice)}), "
                 f"subtract the discount (-{rands(discount)}) and the credit note "
                 f"(-{rands(returns)}), and correct the posting by the difference "
                 f"{rands(right)} - {rands(wrong)} = {rands(adj_err)}. Corrected balance: "
                 f"{rands(corrected)}. The supplier's statement is higher because it does not yet "
                 f"show our payment of {rands(payment)} and wrongly includes {rands(error_inv)}: "
                 f"{rands(corrected)} + {rands(payment)} + {rands(error_inv)} = {rands(stmt)}.")
        instructions = (f"{buyer} received a statement from {supplier}. Correct the creditor's "
                        "account, then work out the statement balance that the reconciliation "
                        "should prove. Enter decreases as negative amounts, for example -450.")
        return parts, instructions, facts, notes


DRILL = register(CreditorsReconciliationDrill())
g11_place(DRILL.id, 1, "Reconciliations: creditors' reconciliation statements")
