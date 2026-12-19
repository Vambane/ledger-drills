"""Grade 10 Year-end procedures: pre-adjustment, post-adjustment and post-closing Trial Balance.

The learner applies the year-end adjustments to a pre-adjustment Trial Balance, totals the
post-adjustment Trial Balance, works out the net profit, and then the post-closing Trial Balance
(only Balance Sheet accounts remain, and Capital includes the profit less drawings).
"""
from __future__ import annotations

import random
from decimal import Decimal

from ..curriculum import CapsPlacement, place
from ..money import money
from . import register
from ._g10 import BUSINESSES, MTG_SRC, SOURCE_MTG, FieldsDrill, Num, rands, val

# account name -> side ("dr" or "cr") and whether it is a nominal (Income Statement) account
TB_ORDER = ["Capital", "Drawings", "Equipment", "Accumulated depreciation on equipment",
            "Trading stock", "Debtors control", "Bank", "Creditors control", "Sales",
            "Cost of sales", "Rent income", "Salaries and wages", "Insurance", "Telephone",
            "Stationery"]
CREDIT = {"Capital", "Accumulated depreciation on equipment", "Creditors control", "Sales",
          "Rent income", "Income received in advance", "Accrued expenses"}
NOMINAL = {"Sales", "Cost of sales", "Rent income", "Salaries and wages", "Insurance",
           "Telephone", "Stationery", "Depreciation", "Trading stock deficit"}


def _debit_total(bal: dict[str, Decimal]) -> Decimal:
    return sum((a for k, a in bal.items() if k not in CREDIT), Decimal(0))


class PostAdjustmentTrialBalanceDrill(FieldsDrill):
    id = "g10-post-adjustment-trial-balance"
    topic = "Year-end adjustments"
    title = "Post-adjustment and post-closing Trial Balance"

    def build(self, seed: int):
        rng = random.Random(seed)
        _, business, town = rng.choice(BUSINESSES)
        r = lambda lo, hi, step: Decimal(rng.randrange(lo, hi, step))  # noqa: E731
        b = {"Drawings": r(30000, 90000, 100), "Equipment": r(80000, 250000, 1000),
             "Accumulated depreciation on equipment": r(20000, 60000, 10),
             "Trading stock": r(60000, 160000, 10), "Debtors control": r(20000, 70000, 10),
             "Creditors control": r(20000, 60000, 10),
             "Sales": r(700000, 1400000, 100), "Rent income": Decimal(rng.randrange(3000, 7000,
                                                                                   100) * 13),
             "Telephone": r(6000, 15000, 10),
             "Stationery": r(3000, 9000, 10)}
        b["Cost of sales"] = (b["Sales"] * rng.randrange(55, 66) / 100).quantize(Decimal(10))
        b["Salaries and wages"] = (b["Sales"] * rng.randrange(12, 19) / 100).quantize(Decimal(10))
        months_prepaid = rng.choice([2, 3, 4])
        monthly_premium = Decimal(rng.randrange(800, 2000, 20))
        b["Insurance"] = monthly_premium * (12 + months_prepaid)
        b["Capital"] = r(100000, 300000, 1000)
        b["Bank"] = Decimal(0)
        b["Bank"] = sum(b[k] for k in CREDIT if k in b) - _debit_total(b)   # balances the TB
        if b["Bank"] < 5000:          # no overdraft: the owner brought in more capital
            b["Capital"] += 5000 - b["Bank"]
            b["Bank"] = Decimal(5000)
        pre = dict(b)
        rate = rng.choice([10, 15, 20])
        dep = money((b["Equipment"] - b["Accumulated depreciation on equipment"]) * rate / 100)
        prepaid = monthly_premium * months_prepaid
        phone = r(500, 2000, 5)
        rent_month = b["Rent income"] / 13
        deficit = r(300, 3000, 10)
        stores = r(200, 1500, 10)
        post = dict(pre)
        post["Depreciation"] = dep
        post["Accumulated depreciation on equipment"] += dep
        post["Insurance"] -= prepaid
        post["Expenses prepaid"] = prepaid
        post["Telephone"] += phone
        post["Accrued expenses"] = phone
        post["Rent income"] -= rent_month
        post["Income received in advance"] = rent_month
        post["Trading stock"] -= deficit
        post["Trading stock deficit"] = deficit
        post["Stationery"] -= stores
        post["Consumable stores on hand"] = stores
        post_total = _debit_total(post)
        income = post["Sales"] + post["Rent income"]
        expenses = sum(post[k] for k in NOMINAL if k not in ("Sales", "Rent income"))
        profit = income - expenses
        closing_capital = post["Capital"] + profit - post["Drawings"]
        closing_total = sum(a for k, a in post.items()
                            if k not in CREDIT and k not in NOMINAL and k != "Drawings")
        items = [
            Num("dep", "Depreciation on equipment for the year", dep),
            Num("stock", "Trading stock in the post-adjustment Trial Balance", post["Trading stock"]),
            Num("insurance", "Insurance in the post-adjustment Trial Balance", post["Insurance"]),
            Num("phone", "Telephone in the post-adjustment Trial Balance", post["Telephone"]),
            Num("rent", "Rent income in the post-adjustment Trial Balance", post["Rent income"]),
            Num("post_total", "Post-adjustment Trial Balance: total of the debit column",
                post_total, marks=2,
                compute=lambda v: _debit_total(pre) + val(v, "dep", dep) + phone),
            Num("profit", "Net profit for the year", profit, marks=2),
            Num("capital", "Capital in the post-closing Trial Balance", closing_capital, marks=2,
                compute=lambda v: pre["Capital"] + val(v, "profit", profit) - pre["Drawings"]),
            Num("closing_total", "Post-closing Trial Balance: total of the debit column",
                closing_total, marks=2),
        ]
        adjustments = [
            f"Depreciation on equipment: {rate}% p.a. on the diminishing balance",
            f"Insurance includes the premiums for {months_prepaid} months of the next financial "
            "year; the monthly premium did not change",
            f"The telephone account for February 2027, {rands(phone)}, is unpaid",
            "Rent income includes the rent for March 2027 (the rent did not change during the "
            "year)",
            f"The stock count shows a trading stock deficit of {rands(deficit)}",
            f"Stationery on hand at year end: {rands(stores)}",
        ]
        facts = [("Business", f"{business}, {town}"), ("Year end", "28 February 2027")]
        facts += [(f"{k} ({'Cr' if k in CREDIT else 'Dr'})", rands(pre[k])) for k in TB_ORDER]
        facts += [(f"Adjustment {i + 1}", t) for i, t in enumerate(adjustments)]
        notes = ("An adjustment that only moves an amount between existing debit accounts (prepaid "
                 "insurance, stock deficit, stationery on hand) leaves the debit total unchanged. "
                 "Depreciation and accrued expenses add a new debit and a new credit, so the total "
                 "grows by those amounts. Income received in advance moves an amount from Rent "
                 "income to a liability, both credits. Net profit = income - expenses after all "
                 "adjustments. After closing, the nominal accounts and Drawings are nil; Capital = "
                 "opening capital + net profit - drawings.")
        q = self.question(seed, f"The pre-adjustment Trial Balance of {business} on 28 February "
                          "2027 and the year-end adjustments are given. Answer the questions.",
                          facts, items, notes, SOURCE_MTG)
        return q, items


DRILL = register(PostAdjustmentTrialBalanceDrill())
place(DRILL.id, CapsPlacement(10, 3, 1, "Year-end accounting procedures: pre-adjustment and "
                              "post-adjustment Trial Balance, final accounts and post-closing "
                              "Trial Balance", MTG_SRC))
