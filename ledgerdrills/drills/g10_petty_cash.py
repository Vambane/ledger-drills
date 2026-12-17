"""Grade 10 Petty Cash Journal: analyse vouchers, total the columns and restore the imprest."""
from __future__ import annotations

import random
from decimal import Decimal

from ..curriculum import CapsPlacement, place
from . import register
from ._g10 import BUSINESSES, CAPS_SRC, MONTHS, SOURCE_CAPS, FieldsDrill, Num, month_year, rands, val

VOUCHERS = [
    ("Bought printer paper", "stationery"), ("Bought pens and envelopes", "stationery"),
    ("Paid a casual worker for cleaning", "wages"), ("Paid a casual worker to unload stock", "wages"),
    ("Bought tea and coffee for the office", "sundry"), ("Paid for a parcel courier", "sundry"),
    ("The owner took cash for a taxi fare home", "sundry"), ("Donation to a school fun run", "sundry"),
]


class PettyCashDrill(FieldsDrill):
    id = "g10-petty-cash"
    topic = "Petty Cash Journal"
    title = "Petty Cash Journal and imprest"

    def build(self, seed: int):
        rng = random.Random(seed)
        _, business, town = rng.choice(BUSINESSES)
        month = rng.choice(MONTHS)
        imprest = Decimal(rng.choice([1000, 1500, 2000, 2500]))
        vouchers = [v for v in VOUCHERS if v[1] != "wages"]
        picks = rng.sample([v for v in VOUCHERS if v[1] == "wages"], 1) + rng.sample(vouchers, 4)
        rng.shuffle(picks)
        amounts = [Decimal(rng.randrange(40, int(imprest) // 6, 5)) for _ in picks]
        cols = {"stationery": Decimal(0), "wages": Decimal(0), "sundry": Decimal(0)}
        for (_, col), amt in zip(picks, amounts):
            cols[col] += amt
        total = sum(amounts)
        sum_cols = lambda v: sum(val(v, k, cols[k]) for k in cols)  # noqa: E731
        items = [Num("stationery", "Stationery column total", cols["stationery"]),
                 Num("wages", "Wages column total", cols["wages"]),
                 Num("sundry", "Sundry accounts column total", cols["sundry"]),
                 Num("total", "Total payments (Amount column)", total, compute=sum_cols),
                 Num("on_hand", "Cash in the petty cash box before the imprest is restored",
                     imprest - total, compute=lambda v: imprest - val(v, "total", total)),
                 Num("restore", "Amount of the cheque or EFT to restore the imprest", total,
                     marks=2, compute=lambda v: val(v, "total", total))]
        days = sorted(rng.sample(range(1, 29), len(picks)))
        facts = [("Business", f"{business}, {town}"), ("Imprest amount", rands(imprest))] + [
            (f"PCV {i + 1}, {d} {month_year(month)}", f"{text}: {rands(a)}")
            for i, ((text, _), a, d) in enumerate(zip(picks, amounts, days))]
        notes = ("Each voucher goes in the Amount column and in one analysis column; the column "
                 "totals add up to the Amount total. The box now holds the imprest less the "
                 "payments. At month end the petty cashier gets a cheque or EFT for exactly the "
                 "amount spent, which brings the box back to the imprest (recorded in the CPJ, "
                 "Petty cash debited).")
        q = self.question(seed, f"Use the petty cash vouchers of {business} for "
                          f"{month_year(month)} to answer the questions.", facts, items, notes,
                          SOURCE_CAPS)
        return q, items


DRILL = register(PettyCashDrill())
place(DRILL.id, CapsPlacement(10, 1, 1, "Financial accounting of a sole trader: recording of cash "
                              "transactions (Petty Cash Journal)", CAPS_SRC))
