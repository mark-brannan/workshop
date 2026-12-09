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
import re
from pathlib import Path
from typing import Iterable

MAX_LENGTH = 10.0   # a bridge region longer than this gets a warning line (a guess, not a measured K2 number)

_WORD = re.compile(r"([XYZEIJ])(-?\d*\.?\d+)")


def bridges(lines: Iterable[str]) -> list[dict]:
    """One entry per ``;TYPE:Bridge`` region, in print order.

    Each: ``z`` (the layer's ``;Z:``), ``x`` and ``y`` (min, max of the strokes), ``length`` (mm, the extent's
    longer side), ``span`` (mm, longest stroke), ``strokes`` (how many).
    """
    out: list[dict] = []
    x = y = 0.0
    z = 0.0
    rel_e = False
    cur: dict | None = None
    for raw in lines:
        line = raw.strip()
        if line.startswith(";"):
            if line.startswith(";Z:"):
                z = float(line[3:])
            elif line.startswith(";TYPE:"):
                cur = None
                if line == ";TYPE:Bridge":
                    cur = {"z": z, "x": [math.inf, -math.inf], "y": [math.inf, -math.inf], "span": 0.0, "strokes": 0}
                    out.append(cur)
            continue
        code = line.split(";", 1)[0].split()
        if not code:
            continue
        op = code[0]
        if op == "M83":
            rel_e = True
        elif op == "M82":
            rel_e = False
        if op not in ("G0", "G1", "G2", "G3"):
            continue
        w = {k: float(v) for k, v in _WORD.findall(" ".join(code[1:]))}
        nx, ny = w.get("X", x), w.get("Y", y)
        extruding = "E" in w and (w["E"] > 0 if rel_e else True) and op != "G0"
        if cur is not None and extruding and (nx, ny) != (x, y):
            d = math.hypot(nx - x, ny - y)
            if op in ("G2", "G3") and ("I" in w or "J" in w):
                d = _arc(x, y, nx, ny, w.get("I", 0.0), w.get("J", 0.0), op == "G2")
            cur["span"] = max(cur["span"], d)
            cur["strokes"] += 1
            for px, py in ((x, y), (nx, ny)):
                cur["x"] = [min(cur["x"][0], px), max(cur["x"][1], px)]
                cur["y"] = [min(cur["y"][0], py), max(cur["y"][1], py)]
        x, y = nx, ny
    for b in out:
        b["x"] = (round(b["x"][0], 1), round(b["x"][1], 1)) if b["strokes"] else (0.0, 0.0)
        b["y"] = (round(b["y"][0], 1), round(b["y"][1], 1)) if b["strokes"] else (0.0, 0.0)
        b["length"] = round(max(b["x"][1] - b["x"][0], b["y"][1] - b["y"][0]), 1)
        b["span"] = round(b["span"], 1)
        b["z"] = round(b["z"], 2)
    return [b for b in out if b["strokes"]]


def _arc(x0, y0, x1, y1, i, j, cw) -> float:
    cx, cy = x0 + i, y0 + j
    r = math.hypot(i, j)
    a0, a1 = math.atan2(y0 - cy, x0 - cx), math.atan2(y1 - cy, x1 - cx)
    sweep = (a0 - a1) if cw else (a1 - a0)
    sweep %= 2 * math.pi
    return r * (sweep or 2 * math.pi)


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
