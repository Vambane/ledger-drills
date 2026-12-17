"""Drill registry.

Every module in this package except base is imported automatically, so a new
drill only needs its own module: define the drill, call register(), and call
ledgerdrills.curriculum.place() with its CAPS placement. No shared file to edit.
"""
from __future__ import annotations

import importlib
import pkgutil

from .base import Drill, Question  # noqa: F401

DRILLS: dict[str, Drill] = {}


def register(drill: Drill) -> Drill:
    if drill.id in DRILLS and DRILLS[drill.id] is not drill:
        raise ValueError(f"duplicate drill id {drill.id}")
    DRILLS[drill.id] = drill
    return drill


for _mod in sorted(m.name for m in pkgutil.iter_modules(__path__)):
    if _mod != "base" and not _mod.startswith("_"):
        importlib.import_module(f"{__name__}.{_mod}")
