"""Grade 11 Value-Added Tax: VAT calculations at the standard rate of 15%."""
from __future__ import annotations

from decimal import Decimal

from ..marking import FieldSpec
from ..money import money
from . import register
from ._g11 import SURNAMES, Choice, FieldsDrill, g11_place, rands, shuffled, val

RATE = Decimal(15)
CENT = Decimal("0.01")


def vat_in(inclusive) -> Decimal:
    return money(Decimal(inclusive) * RATE / (100 + RATE))


class VatDrill(FieldsDrill):
    id = "g11-vat"
    topic = "VAT"
    title = "VAT calculations"

    def parts(self, rng):
        business = f"{rng.choice(SURNAMES)} Traders"
        cost = rng.randrange(200, 5_001, 10)
        markup = rng.choice([25, 30, 40, 50, 60, 75, 100])
        incl = rng.randrange(1_000, 30_001)
        sales = rng.randrange(300_000, 900_001, 10)      # VAT inclusive
        purch = rng.randrange(150_000, sales * 11 // 10, 10)
        bad = rng.randrange(1_150, 11_501, 115)

        excl = money(Decimal(cost) * (100 + markup) / 100)
        vat = money(excl * RATE / 100)
        price = excl + vat
        vat_incl = vat_in(incl)
        output = vat_in(sales)
        inp = vat_in(purch)
        bad_vat = vat_in(bad)
        due = output - inp - bad_vat
        to_sars = "pay VAT to SARS" if due > 0 else "claim a refund from SARS"

        def c_vat(v):
            return money(val(v, "excl", excl) * RATE / 100)

        def c_price(v):
            return val(v, "excl", excl) + val(v, "vat", vat)

        def c_due(v):
            return val(v, "output", output) - val(v, "input", inp) - val(v, "bad_vat", bad_vat)

        parts = [
            FieldSpec("excl", "Selling price excluding VAT", excl),
            FieldSpec("vat", "VAT on the selling price", vat, compute=c_vat, tolerance=CENT),
            FieldSpec("price", "Selling price including VAT", price, compute=c_price,
                      tolerance=CENT),
            FieldSpec("vat_incl", f"VAT included in {rands(incl)}", vat_incl, 2, tolerance=CENT),
            FieldSpec("output", "Output VAT on sales", output, 2, tolerance=CENT),
            FieldSpec("input", "Input VAT on purchases", inp, 2, tolerance=CENT),
            FieldSpec("bad_vat", "VAT that may be claimed on debts written off", bad_vat, 2,
                      tolerance=CENT),
            FieldSpec("due", "Net VAT for the period (positive: payable)", due, 2,
                      compute=c_due, tolerance=CENT),
            Choice("direction", "For this period the business must",
                   shuffled(rng, ["pay VAT to SARS", "claim a refund from SARS"]), to_sars),
        ]
        facts = [
            ("VAT rate", "15%"),
            ("Cost price of one article (excluding VAT)", f"{rands(cost)}, mark-up {markup}%"),
            ("A cash register slip for an article (VAT inclusive)", rands(incl)),
            ("Sales for the VAT period (VAT inclusive)", rands(sales)),
            ("Purchases for the VAT period (VAT inclusive)", rands(purch)),
            ("Debts written off (VAT inclusive)", rands(bad)),
        ]
        notes = (f"Mark-up first, then VAT: {rands(cost)} + {markup}% = {rands(excl)}; VAT 15% = "
                 f"{rands(vat)}; price {rands(price)}. VAT inside an inclusive amount is 15/115 of "
                 f"it: {rands(incl)} x 15/115 = {rands(vat_incl)}. Output VAT on sales "
                 f"({rands(output)}) less input VAT on purchases ({rands(inp)}) less the VAT on "
                 f"bad debts ({rands(bad_vat)}) = {rands(due)}, so the business must {to_sars}.")
        instructions = (f"{business} is a registered VAT vendor. Calculate the amounts below to "
                        "the nearest cent.")
        return parts, instructions, facts, notes


DRILL = register(VatDrill())
g11_place(DRILL.id, 4, "Value-Added Tax: VAT calculations")
