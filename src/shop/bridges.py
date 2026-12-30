"""Bridges in sliced g-code: where the slicer lays plastic across air, and how far each line spans.

A warning, never a failure. The mesh checks (``shop.overhang``, ``shop.hanging``) read the model; this
reads what the slicer actually decided to do with it. Each ``;TYPE:Bridge`` region is one entry: its
layer Z, its x/y extent, its length (the longer side of that extent) and its stroke, the longest single
bridge line in it. A region long in one direction is flagged even when Orca crosses it the short way:
a 57 mm strip laid in 2.4 mm strokes still hangs its whole length in air. Orca's "Internal Bridge"
(over sparse infill, inside the part) is not listed.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Iterable

from .strokes import strokes

MAX_LENGTH = 10.0   # a bridge region longer than this gets a warning line (a guess, not a measured K2 number)


def bridges(lines: Iterable[str]) -> list[dict]:
    """One entry per ``;TYPE:Bridge`` region, in print order.

    Each: ``z`` (the layer's ``;Z:``), ``x`` and ``y`` (min, max of the strokes), ``length`` (mm, the extent's
    longer side), ``span`` (mm, longest stroke), ``strokes`` (how many).
    """
    out: list[dict] = []
    region = None
    for s in strokes(lines):
        if s.kind != "Bridge":
            continue
        if s.region != region:
            region = s.region
            out.append({"z": s.z, "x": [math.inf, -math.inf], "y": [math.inf, -math.inf], "span": 0.0, "strokes": 0})
        cur = out[-1]
        cur["span"] = max(cur["span"], s.length)
        cur["strokes"] += 1
        for px, py in (s.points[0], s.points[-1]):
            cur["x"] = [min(cur["x"][0], px), max(cur["x"][1], px)]
            cur["y"] = [min(cur["y"][0], py), max(cur["y"][1], py)]
    for b in out:
        b["x"] = (round(b["x"][0], 1), round(b["x"][1], 1))
        b["y"] = (round(b["y"][0], 1), round(b["y"][1], 1))
        b["length"] = round(max(b["x"][1] - b["x"][0], b["y"][1] - b["y"][0]), 1)
        b["span"] = round(b["span"], 1)
        b["z"] = round(b["z"], 2)
    return out


def describe(b: dict) -> str:
    return (f"bridge at z {b['z']}: {b['length']} mm long, x {b['x'][0]} to {b['x'][1]}, "
            f"y {b['y'][0]} to {b['y'][1]}, strokes up to {b['span']} mm")


def listing(gcode: Path | str) -> list[str]:
    """Every bridge region, one line each, longest first."""
    with open(gcode, errors="replace") as f:
        found = bridges(f)
    return [describe(b) for b in sorted(found, key=lambda b: -b["length"])]


def warnings(gcode: Path | str, max_length: float = MAX_LENGTH) -> list[str]:
    """A line per bridge region longer than ``max_length``, longest first."""
    with open(gcode, errors="replace") as f:
        found = bridges(f)
    long = sorted((b for b in found if b["length"] > max_length), key=lambda b: -b["length"])
    return [f"long {describe(b)}: over {max_length:g} mm of plastic laid on air"
            for b in long]
