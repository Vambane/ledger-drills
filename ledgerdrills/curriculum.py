"""CAPS placement and source of truth for every drill.

Every drill must have a placement. New drill modules call place() themselves. `checked` stays False until a teacher has
checked the drill's accounting against the DBE sources listed in SOURCES.md.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CapsPlacement:
    grade: int
    term: int
    paper: int
    caps_topic: str      # wording from the CAPS Annual Teaching Plan
    sources: tuple[str, ...]  # keys into SOURCES.md
    checked: bool = False


CAPS: dict[str, CapsPlacement] = {
    "g10-general-journal": CapsPlacement(
        10, 1, 1, "Financial Accounting of a sole trader: General Journal (bad debts, interest on "
        "overdue accounts, correction of errors and other non-cash transactions)",
        ("caps-accounting-fet", "atp-accounting-gr10-2023")),
    "g11-partnership-appropriation": CapsPlacement(
        11, 1, 1, "Financial Accounting of partnerships: salaries to partners, interest on capital, "
        "appropriation of profit", ("caps-accounting-fet",)),
    "g12-inventory-valuation": CapsPlacement(
        12, 2, 2, "Inventory systems: FIFO and weighted average",
        ("caps-accounting-fet", "mtg-accounting-gr12", "exam-guidelines-gr12-2021",
         "atp-accounting-gr12-2021", "nsc-2024-nov-p2-mg")),
}


def place(drill_id: str, placement: CapsPlacement) -> CapsPlacement:
    """Record a drill's CAPS placement. Called by each drill module at import."""
    if drill_id in CAPS and CAPS[drill_id] != placement:
        raise ValueError(f"conflicting CAPS placement for {drill_id}")
    CAPS[drill_id] = placement
    return placement
