"""Grade 12 Paper 2: VAT payable to or receivable from SARS."""
from __future__ import annotations

import random

from ..curriculum import CapsPlacement, place
from ..marking import FieldSpec
from ..money import fmt, money
from . import register
from ._g12p2_common import BASE_SOURCES, BUSINESSES, D, P2Drill, Pick, val

RATE = D("0.15")
PAYABLE, RECEIVABLE = "Payable to SARS", "Receivable from SARS"


class VatDrill(P2Drill):
    id = "g12p2-vat"
    topic = "VAT"
    title = "VAT payable to or receivable from SARS"

    def build(self, seed):
        rng = random.Random(seed)
        biz = rng.choice(BUSINESSES)
        opening = D(rng.randrange(8000, 40001, 10))
        paid = opening - D(rng.randrange(0, 3001, 10))
        sales_excl = D(rng.randrange(300, 1201) * 1000)
        zero_rated = D(rng.randrange(5, 31)) * sales_excl / 100
        # purchases sometimes heavy (stock build-up), so the business can be owed a refund
        purch_incl = D(rng.randrange(150, 1300) * 1150)
        returns_incl = D(rng.randrange(4, 60) * 115)
        bad_incl = D(rng.randrange(10, 80) * 115)
        drawings_excl = D(rng.randrange(20, 200) * 10)

        out_sales = money((sales_excl - zero_rated) * RATE)
        inp_purch = money(purch_incl * 15 / 115)
        vat_ret = money(returns_incl * 15 / 115)
        vat_bad = money(bad_incl * 15 / 115)
        vat_draw = money(drawings_excl * RATE)
        net = opening - paid + out_sales - inp_purch - vat_ret - vat_bad + vat_draw
        if net == 0:
            drawings_excl += 100
            vat_draw = money(drawings_excl * RATE)
            net += 15

        def signed(v):
            return (opening - paid + val(v, "out_sales", out_sales) - val(v, "inp_purch", inp_purch)
                    - val(v, "vat_returns", vat_ret) - val(v, "vat_bad", vat_bad)
                    + val(v, "vat_draw", vat_draw))
        items = [
            FieldSpec("out_sales", "Output VAT on sales", out_sales, marks=3),
            FieldSpec("inp_purch", "Input VAT on purchases of trading stock", inp_purch, marks=2),
            FieldSpec("vat_returns", "VAT on goods returned by debtors", vat_ret),
            FieldSpec("vat_bad", "VAT on debts written off", vat_bad),
            FieldSpec("vat_draw", "VAT on goods taken by the owner", vat_draw),
            FieldSpec("net", "Amount payable to or receivable from SARS (amount only)", abs(net),
                      marks=2, compute=lambda v: abs(signed(v))),
            Pick("direction", "Is the amount payable to SARS or receivable from SARS?",
                 PAYABLE if net > 0 else RECEIVABLE, [PAYABLE, RECEIVABLE], marks=1),
        ]
        facts = [
            ("VAT owed to SARS on 1 March 2026", fmt(opening)),
            ("Paid to SARS during March", fmt(paid)),
            ("Total sales for March (excluding VAT)", fmt(sales_excl)),
            ("Included in sales: zero-rated basic foodstuffs", fmt(zero_rated)),
            ("Purchases of trading stock (including VAT)", fmt(purch_incl)),
            ("Goods returned by debtors (including VAT)", fmt(returns_incl)),
            ("Debts written off as irrecoverable (including VAT)", fmt(bad_incl)),
            ("Goods taken by the owner for own use, at cost (excluding VAT)", fmt(drawings_excl)),
            ("VAT rate", "15%"),
        ]
        notes = ("Output VAT is 15% of standard-rated sales only, so take the zero-rated portion "
                 "out first. Amounts that include VAT give the VAT as 15/115 of the amount. "
                 "Returns by debtors and bad debts reduce what is owed to SARS; goods the owner "
                 "takes are a deemed supply, so VAT on them is owed. Start with the balance owed, "
                 "less the payment, then add output and subtract input items. A positive result "
                 "is payable to SARS; a negative one is a refund due from SARS.")
        return self.fields_question(
            seed, f"{biz} Supermarket is a registered VAT vendor. Calculate the VAT items for "
            "March 2026 and the amount due to or from SARS on 31 March 2026.",
            facts, items, notes, rng, check=dict(net=net))


DRILL = register(VatDrill())
place(DRILL.id, CapsPlacement(
    12, 3, 2, "VAT: calculation of amount payable to or receivable from SARS; VAT control",
    BASE_SOURCES + ("nsc-2024-mj-p2-mg", "nsc-2024-mj-p2-qp")))
