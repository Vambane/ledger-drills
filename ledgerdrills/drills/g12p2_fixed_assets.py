"""Grade 12 Paper 2: fixed assets (asset register, depreciation, disposal, fixed asset note)."""
from __future__ import annotations

import random

from ..accounts import CHART, Account, Kind, add_accounts
from ..curriculum import CapsPlacement, place
from ..engine import JournalEntry
from ..marking import FieldSpec
from ..money import fmt, money
from . import register
from ._g12p2_common import BASE_SOURCES, BUSINESSES, PEOPLE, SOURCE, D, P2Drill, Built, Pick, val
from .base import Question

add_accounts(
    Account("acc_dep_vehicles", "Accumulated depreciation on vehicles", Kind.ASSET),
    Account("asset_disposal", "Asset disposal", Kind.ASSET),
    Account("loss_on_sale_of_asset", "Loss on sale of asset", Kind.EXPENSE),
    Account("profit_on_sale_of_asset", "Profit on sale of asset", Kind.INCOME),
)

CAPS_TOPIC = ("Fixed assets: recording and control including additions, depreciation, "
              "asset disposal and the fixed asset note")
MONTHS = ["March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December", "January", "February"]
LAST_DAY = {"March": 31, "April": 30, "May": 31, "June": 30, "July": 31, "August": 31,
            "September": 30, "October": 31, "November": 30, "December": 31, "January": 31}
CALENDAR = ["January", "February", "March", "April", "May", "June", "July", "August",
            "September", "October", "November", "December"]


def _sale_date(idx: int) -> str:
    """idx 0 = March 2026 ... 10 = January 2027."""
    m = MONTHS[idx]
    return f"{LAST_DAY[m]} {m} {2027 if idx >= 10 else 2026}"


class AssetDisposalDrill(P2Drill):
    id = "g12p2-asset-disposal"
    topic = "Fixed assets"
    title = "Disposal of a vehicle: General Journal"

    def build(self, seed):
        rng = random.Random(seed)
        cost = D(rng.randrange(20, 101) * 6000)
        sale_idx = rng.randrange(0, 11)
        m = sale_idx + 1                      # months of depreciation this year
        k = rng.randrange(6, 59 - m)          # months owned before 1 March 2026
        start = 2026 * 12 + 2 - k             # zero-based month count of purchase
        bought = f"1 {CALENDAR[start % 12]} {start // 12}"
        acc_open = cost * k / 60
        dep_now = cost * m / 60
        cv = cost - acc_open - dep_now
        diff = D(rng.randrange(1, 41) * 500) * rng.choice([1, -1])
        price = max(cv + diff, D(1000))
        if price == cv:
            price += 500
        on_credit = rng.random() < 0.35
        buyer = rng.choice(PEOPLE)
        date = _sale_date(sale_idx)
        cash_acc = "debtors_control" if on_credit else "bank"
        journal = [
            JournalEntry(date, "depreciation", "acc_dep_vehicles", money(dep_now)),
            JournalEntry(date, "asset_disposal", "vehicles", money(cost)),
            JournalEntry(date, "acc_dep_vehicles", "asset_disposal", money(acc_open + dep_now)),
            JournalEntry(date, cash_acc, "asset_disposal", money(price)),
        ]
        if price < cv:
            journal.append(JournalEntry(date, "loss_on_sale_of_asset", "asset_disposal",
                                        money(cv - price)))
        else:
            journal.append(JournalEntry(date, "asset_disposal", "profit_on_sale_of_asset",
                                        money(price - cv)))
        how = f"on credit to {buyer}" if on_credit else "for cash, received by EFT"
        transactions = [
            "Record depreciation on the vehicle up to the date of sale.",
            "Transfer the cost of the vehicle to the Asset disposal account.",
            "Transfer the accumulated depreciation on the vehicle to the Asset disposal account.",
            f"Record the sale of the vehicle {how}.",
            "Close off the Asset disposal account (profit or loss on sale).",
        ]
        accounts = ["bank", "debtors_control", "vehicles", "equipment", "acc_dep_vehicles",
                    "asset_disposal", "depreciation", "loss_on_sale_of_asset",
                    "profit_on_sale_of_asset", "capital"]
        q = Question(
            drill_id=self.id, seed=seed, title=self.title, grade=12, paper=2, topic=self.topic,
            instructions=(f"{rng.choice(BUSINESSES)} Couriers sold a delivery vehicle on {date} "
                          f"{how}. Journalise the disposal in the General Journal. The financial "
                          "year runs from 1 March 2026 to 28 February 2027."),
            facts=[("Asset register: delivery vehicle bought on", bought),
                   ("Cost", fmt(cost)),
                   ("Depreciation policy", "20% p.a. on cost (straight-line)"),
                   ("Accumulated depreciation on 1 March 2026", fmt(money(acc_open))),
                   ("Selling price", fmt(price))],
            form="journal", transactions=transactions, accounts=accounts,
            model_answer=[(t, f"Dr {CHART[e.debit].name} / Cr {CHART[e.credit].name} "
                                f"{fmt(e.amount)}")
                          for t, e in zip(transactions, journal)],
            notes=("Bring depreciation up to the date of sale first: cost x 20% x months used "
                   "this year / 12. Then move the cost into Asset disposal (debit) and the total "
                   "accumulated depreciation out of the contra account (credit Asset disposal). "
                   "The selling price is credited to Asset disposal. What is left is the carrying "
                   "value compared with the price: a debit balance left over is a loss, a credit "
                   "balance a profit."),
            source=SOURCE)
        return Built(q, journal=journal,
                     check=dict(carrying_value=money(cv), price=price))

    def model(self, seed):
        return self.build(seed).journal


class FixedAssetNoteDrill(P2Drill):
    id = "g12p2-fixed-asset-note"
    topic = "Fixed assets"
    title = "Fixed asset note: equipment"

    def build(self, seed):
        rng = random.Random(seed)
        rate = D(rng.choice([10, 15, 20, 25])) / 100
        c0 = D(rng.randrange(300, 901) * 1000)
        a0 = D(rng.randrange(25, 61)) * c0 / 100
        cs = D(rng.randrange(30, 121) * 1000)
        as_ = D(rng.randrange(25, 61)) * cs / 100
        new = D(rng.randrange(20, 151) * 1000)
        sold_idx, new_idx = rng.randrange(0, 11), rng.randrange(1, 11)
        ms = sold_idx + 1
        mn = 12 - new_idx
        dep_s = money((cs - as_) * rate * ms / 12)
        dep_n = money(new * rate * mn / 12)
        dep_o = money(((c0 - cs) - (a0 - as_)) * rate)
        dep_t = dep_s + dep_n + dep_o
        cv_open = c0 - a0
        disp = cs - as_ - dep_s
        cv_close = cv_open + new - disp - dep_t
        cost_close = c0 + new - cs
        acc_close = a0 + dep_t - as_ - dep_s

        def c_disp(v):
            return cs - as_ - val(v, "dep_sold", dep_s)

        def c_total(v):
            return (val(v, "dep_sold", dep_s) + val(v, "dep_new", dep_n)
                    + val(v, "dep_old", dep_o))

        def c_cv(v):
            return (val(v, "cv_open", cv_open) + val(v, "additions", new)
                    - val(v, "disposals", disp) - val(v, "dep_total", dep_t))

        def c_acc(v):
            return a0 + val(v, "dep_total", dep_t) - as_ - val(v, "dep_sold", dep_s)
        tol = D("1.00")
        items = [
            FieldSpec("cv_open", "Carrying value at the beginning of the year", cv_open),
            FieldSpec("additions", "Additions (at cost)", new),
            FieldSpec("dep_sold", "Depreciation on the equipment sold, up to the date of sale",
                      dep_s, marks=2, tolerance=tol),
            FieldSpec("disposals", "Disposals (at carrying value)", disp, marks=2,
                      compute=c_disp, tolerance=tol),
            FieldSpec("dep_new", "Depreciation on the new equipment", dep_n, marks=2,
                      tolerance=tol),
            FieldSpec("dep_old", "Depreciation on the remaining old equipment", dep_o, marks=2,
                      tolerance=tol),
            FieldSpec("dep_total", "Total depreciation for the year", dep_t, compute=c_total,
                      tolerance=tol),
            FieldSpec("cv_close", "Carrying value at the end of the year", cv_close, marks=2,
                      compute=c_cv, tolerance=tol),
            FieldSpec("cost_close", "Cost at the end of the year", cost_close),
            FieldSpec("acc_close", "Accumulated depreciation at the end of the year", acc_close,
                      compute=c_acc, tolerance=tol),
        ]
        facts = [
            ("Equipment at cost, 1 March 2026", fmt(c0)),
            ("Accumulated depreciation on equipment, 1 March 2026", fmt(a0)),
            ("Depreciation policy", f"{int(rate * 100)}% p.a. on the diminishing-balance method"),
            (f"Old equipment sold on {_sale_date(sold_idx)}",
             f"cost {fmt(cs)}; accumulated depreciation on 1 March 2026 {fmt(as_)}"),
            (f"New equipment bought on 1 {MONTHS[new_idx]} "
             f"{2027 if new_idx >= 10 else 2026}", fmt(new)),
        ]
        notes = ("Work asset by asset. The equipment sold is depreciated on its own carrying "
                 "value for the months it was used; its carrying value on the day of sale is the "
                 "disposal figure. New equipment is depreciated on cost for the months owned. "
                 "The rest of the old equipment (cost and accumulated depreciation both reduced "
                 "by the asset sold) gets a full year on its carrying value. The note then runs: "
                 "opening carrying value + additions - disposals - depreciation = closing "
                 "carrying value, which must equal closing cost less closing accumulated "
                 "depreciation.")
        return self.fields_question(
            seed, f"{rng.choice(BUSINESSES)} Engineering is preparing the equipment column of "
            "its fixed asset note for the year ended 28 February 2027. Round to the nearest cent.",
            facts, items, notes, rng,
            check=dict(cv_close=cv_close, cost_close=cost_close, acc_close=acc_close))


class DepreciationDrill(P2Drill):
    id = "g12p2-depreciation"
    topic = "Fixed assets"
    title = "Depreciation: straight-line, diminishing balance and the R1 rule"

    def build(self, seed):
        rng = random.Random(seed)
        ra = D(rng.choice([10, 15, 20])) / 100
        ca = D(rng.randrange(12, 120) * 1000)
        idx = rng.randrange(1, 11)
        ma = 12 - idx
        rb = D(rng.choice([15, 20, 25])) / 100
        cb = D(rng.randrange(150, 700) * 1000)
        ab = D(rng.randrange(20, 60)) * cb / 100
        rc = D(rng.choice([20, 25]))
        cc = D(rng.randrange(40, 200) * 1000)
        cv_c = D(rng.randrange(5, int(rc) - 1)) * cc / 100      # less than one year's charge
        ac = cc - cv_c
        dep_a = money(ca * ra * ma / 12)
        dep_b = money((cb - ab) * rb)
        dep_c = cv_c - 1
        items = [
            FieldSpec("dep_a", "(a) Depreciation on the new office furniture", dep_a, marks=2,
                      tolerance=D("1.00")),
            FieldSpec("dep_b", "(b) Depreciation on the vehicles", dep_b, marks=2,
                      tolerance=D("1.00")),
            FieldSpec("cv_c", "(c) Carrying value of the computers on 1 March 2026", cv_c),
            FieldSpec("dep_c", "(c) Depreciation on the computers for the year", dep_c, marks=2,
                      compute=lambda v: val(v, "cv_c", cv_c) - 1),
            Pick("why_r1", "(c) Why is the depreciation limited in this way?",
                 "To keep the asset in the records at R1 while it is still in use",
                 ["To keep the asset in the records at R1 while it is still in use",
                  "To reduce the tax payable by the business",
                  "Because computers are depreciated by R1 a year",
                  "To make the carrying value equal to the market value"]),
        ]
        facts = [
            ("(a) Office furniture bought", f"1 {MONTHS[idx]} {2027 if idx >= 10 else 2026}, "
             f"cost {fmt(ca)}, {int(ra * 100)}% p.a. on cost"),
            ("(b) Vehicles", f"cost {fmt(cb)}; accumulated depreciation on 1 March 2026 "
             f"{fmt(ab)}; {int(rb * 100)}% p.a. on the diminishing-balance method"),
            ("(c) Computers", f"cost {fmt(cc)}; accumulated depreciation on 1 March 2026 "
             f"{fmt(ac)}; {int(rc)}% p.a. on cost; still in use"),
        ]
        notes = ("(a) On cost, time-apportioned: cost x rate x months owned / 12. (b) On the "
                 "diminishing balance: (cost - accumulated depreciation) x rate for the full "
                 "year. (c) A full year on cost would be more than the carrying value left, so "
                 "write off everything except R1, which keeps the asset in the register and "
                 "ledger until it is disposed of.")
        return self.fields_question(
            seed, f"{rng.choice(BUSINESSES)} Logistics' financial year ended 28 February 2027. "
            "Calculate depreciation for the year on each asset. Round to the nearest cent.",
            facts, items, notes, rng)


DISPOSAL = register(AssetDisposalDrill())
NOTE = register(FixedAssetNoteDrill())
DEPRECIATION = register(DepreciationDrill())
_SRC = BASE_SOURCES + ("nsc-2021-nov-p2-mg",)
for _d in (DISPOSAL, NOTE, DEPRECIATION):
    place(_d.id, CapsPlacement(12, 2, 2, CAPS_TOPIC, _SRC))
