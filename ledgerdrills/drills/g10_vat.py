"""Grade 10 VAT: classify supplies and do basic VAT calculations at the current rate."""
from __future__ import annotations

import random
from decimal import Decimal

from ..curriculum import CapsPlacement, place
from ..money import money
from . import register
from ._g10 import BUSINESSES, CAPS_SRC, SOURCE_CAPS, FieldsDrill, Num, Pick, rands, val

RATE = Decimal("15")   # South African standard VAT rate (%)
OPTIONS = ("Zero-rated", "Exempt", "Standard-rated (15%)")
ZERO = ["Brown bread", "Maize meal", "Fresh vegetables", "Fresh milk", "Eggs", "Dried beans",
        "Rice", "Illuminating paraffin"]
EXEMPT = ["Bus fare", "Rent of a family home", "Interest earned on a savings account",
          "Train fare"]
STANDARD = ["School shoes", "A restaurant meal", "Cell phone airtime", "A lounge suite",
            "Washing powder", "A laptop"]
NAMES = {"Zero-rated": ZERO, "Exempt": EXEMPT, "Standard-rated (15%)": STANDARD}


class VatDrill(FieldsDrill):
    id = "g10-vat"
    topic = "Value Added Tax"
    title = "VAT: concepts and calculations"

    def build(self, seed: int):
        rng = random.Random(seed)
        _, business, town = rng.choice(BUSINESSES)
        kinds = list(OPTIONS) + [rng.choice(OPTIONS)]
        rng.shuffle(kinds)
        chosen, items = [], []
        for i, kind in enumerate(kinds):
            name = rng.choice([n for n in NAMES[kind] if n not in chosen])
            chosen.append(name)
            items.append(Pick(f"item{i + 1}", f"VAT treatment: {name}", OPTIONS, kind))
        excl = Decimal(rng.randrange(400, 20000, 20))
        incl = Decimal(rng.randrange(115, 23000, 23)) * 5   # divisible by 115: whole-rand VAT
        vat_on_excl = money(excl * RATE / 100)
        vat_in_incl = money(incl * RATE / (100 + RATE))
        items += [
            Num("vat_excl", f"VAT on goods priced at {rands(excl)} excluding VAT", vat_on_excl),
            Num("price_incl", "Price of those goods including VAT", excl + vat_on_excl,
                compute=lambda v: excl + val(v, "vat_excl", vat_on_excl)),
            Num("vat_incl", f"VAT included in an invoice of {rands(incl)} including VAT",
                vat_in_incl, marks=2),
            Num("amount_excl", "Amount of that invoice excluding VAT", incl - vat_in_incl,
                compute=lambda v: incl - val(v, "vat_incl", vat_in_incl)),
        ]
        notes = (f"VAT is an indirect tax collected for SARS by registered vendors. At {RATE}%: "
                 f"VAT on an exclusive price = price x {RATE}/100; VAT inside an inclusive price "
                 f"= price x {RATE}/{100 + RATE}. Basic foods such as brown bread, maize meal, "
                 "fresh produce and milk are zero-rated (VAT at 0%); exempt supplies such as "
                 "public transport fares, residential rent and interest carry no VAT at all; "
                 "most other goods and services are standard-rated.")
        q = self.question(seed, f"{business} is a registered VAT vendor. Classify each supply, "
                          "then calculate the amounts (to the nearest cent).",
                          [("Business", f"{business}, {town}"), ("VAT rate", f"{RATE}%")],
                          items, notes, SOURCE_CAPS)
        return q, items


DRILL = register(VatDrill())
place(DRILL.id, CapsPlacement(10, 2, 1, "Value Added Tax: need, purpose and principles of VAT; "
                              "zero-rated, exempt and VAT-able items; current VAT rate", CAPS_SRC))
