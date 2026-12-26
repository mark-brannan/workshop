"""Reads data/materials.json: printed plastics, each value with its range, its source and its confidence."""

from __future__ import annotations

import json
from functools import cache
from pathlib import Path
from typing import NamedTuple

DATA = Path(__file__).parent / "data"
UNVERIFIED = "agent's recollection, unverified"


class Value(NamedTuple):
    value: float
    low: float
    high: float
    unit: str
    confidence: str
    source: tuple[str, ...]
    note: str = ""


@cache
def _table() -> dict:
    return json.loads((DATA / "materials.json").read_text())


def names() -> list[str]:
    return list(_table()["materials"])


def material(name: str) -> dict[str, Value]:
    """A material's values by name ("ASA", "ASA-CF", "ABS"; case does not matter)."""
    by = {k.lower(): v for k, v in _table()["materials"].items()}
    if name.lower() not in by:
        raise KeyError(f"no material {name!r}; there are {', '.join(names())}")
    return {k: Value(v["value"], *v["range"], v["unit"], v["confidence"], tuple(v["source"]), v.get("note", ""))
            for k, v in by[name.lower()].items()}
