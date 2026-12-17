"""Drill registry. The drills agent adds one module per drill and registers it here."""
from __future__ import annotations

from .base import Drill, Question  # noqa: F401

DRILLS: dict[str, Drill] = {}


def register(drill: Drill) -> Drill:
    DRILLS[drill.id] = drill
    return drill
