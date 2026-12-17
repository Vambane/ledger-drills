"""Chart of accounts used by the drills (CAPS names)."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Kind(str, Enum):
    ASSET = "asset"
    LIABILITY = "liability"
    EQUITY = "equity"
    INCOME = "income"
    EXPENSE = "expense"


DEBIT_NORMAL = {Kind.ASSET, Kind.EXPENSE}


@dataclass(frozen=True)
class Account:
    id: str
    name: str
    kind: Kind

    @property
    def normal_side(self) -> str:
        """'debit' or 'credit'. Drawings is equity but debit-normal."""
        if self.kind in DEBIT_NORMAL or self.id == "drawings":
            return "debit"
        return "credit"


_ACCOUNTS = [
    Account("bank", "Bank", Kind.ASSET),
    Account("trading_stock", "Trading stock", Kind.ASSET),
    Account("debtors_control", "Debtors control", Kind.ASSET),
    Account("equipment", "Equipment", Kind.ASSET),
    Account("vehicles", "Vehicles", Kind.ASSET),
    Account("fixed_deposit", "Fixed deposit", Kind.ASSET),
    Account("acc_dep_equipment", "Accumulated depreciation on equipment", Kind.ASSET),
    Account("creditors_control", "Creditors control", Kind.LIABILITY),
    Account("loan", "Loan", Kind.LIABILITY),
    Account("capital", "Capital", Kind.EQUITY),
    Account("drawings", "Drawings", Kind.EQUITY),
    Account("sales", "Sales", Kind.INCOME),
    Account("interest_income", "Interest income", Kind.INCOME),
    Account("rent_income", "Rent income", Kind.INCOME),
    Account("cost_of_sales", "Cost of sales", Kind.EXPENSE),
    Account("bad_debts", "Bad debts", Kind.EXPENSE),
    Account("depreciation", "Depreciation", Kind.EXPENSE),
    Account("interest_expense", "Interest on overdue accounts", Kind.EXPENSE),
    Account("donations", "Donations", Kind.EXPENSE),
    Account("salaries", "Salaries and wages", Kind.EXPENSE),
]

CHART: dict[str, Account] = {a.id: a for a in _ACCOUNTS}


def get(account_id: str) -> Account:
    return CHART[account_id]
