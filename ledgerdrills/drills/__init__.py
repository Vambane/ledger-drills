"""Drill registry. The drills agent adds one module per drill and registers it here."""
from __future__ import annotations

from .base import Drill, Question  # noqa: F401

DRILLS: dict[str, Drill] = {}


def register(drill: Drill) -> Drill:
    DRILLS[drill.id] = drill
    return drill

from . import g10_general_journal  # noqa: E402,F401
from . import g11_partnership_appropriation  # noqa: E402,F401
from . import g12_inventory_valuation  # noqa: E402,F401
