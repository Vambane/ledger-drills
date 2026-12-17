"""Double-entry ledger engine. Drills build model answers with it."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal

from .accounts import CHART
from .money import money


@dataclass(frozen=True)
class JournalEntry:
    """One transaction with one debit and one credit account."""
    date: str
    debit: str          # account id
    credit: str         # account id
    amount: Decimal
    narration: str = ""

    def __post_init__(self):
        if self.debit not in CHART or self.credit not in CHART:
            raise ValueError(f"Unknown account in entry: {self.debit}/{self.credit}")
        if self.debit == self.credit:
            raise ValueError("Debit and credit accounts must differ")
        if money(self.amount) <= 0:
            raise ValueError("Amount must be positive")


class Ledger:
    """Posts entries and reports balances (debit positive)."""

    def __init__(self) -> None:
        self._balances: dict[str, Decimal] = defaultdict(lambda: Decimal("0.00"))
        self.entries: list[JournalEntry] = []

    def post(self, entry: JournalEntry) -> None:
        amount = money(entry.amount)
        self._balances[entry.debit] += amount
        self._balances[entry.credit] -= amount
        self.entries.append(entry)

    def post_all(self, entries) -> "Ledger":
        for e in entries:
            self.post(e)
        return self

    def balance(self, account_id: str) -> Decimal:
        """Debit balance positive, credit balance negative."""
        return self._balances[account_id]

    def trial_balance(self) -> dict[str, Decimal]:
        return {k: v for k, v in self._balances.items() if v != 0}

    def is_balanced(self) -> bool:
        return sum(self._balances.values(), Decimal("0")) == 0
