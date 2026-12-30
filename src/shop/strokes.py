"""The plastic in sliced g-code, one stroke at a time: what ``shop.bridges`` and ``shop.floating`` both read.

A stroke is one ``G1``, ``G2`` or ``G3`` that moves in XY and pushes filament; travel, retraction and wipes are left out.
In absolute-extrusion g-code (``M82``) any move that names an E counts, since Orca writes relative (``M83``).
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from typing import Iterable, Iterator

ARC_STEP = math.radians(15)   # an arc is drawn as chords of at most this turn

_WORD = re.compile(r"([XYZEIJ])(-?\d*\.?\d+)")


@dataclass(frozen=True, slots=True)
class Stroke:
    z: float                              # the layer's ``;Z:``, its top
    height: float                         # the layer's own ``;HEIGHT:``, 0 before the first layer
    kind: str                             # Orca's ``;TYPE:``
    region: int                           # counts the ``;TYPE:`` lines: one region, one number
    width: float                          # Orca's ``;WIDTH:``, 0 where it gave none
    points: tuple[tuple[float, float], ...]
    length: float                         # mm along the path


def strokes(lines: Iterable[str]) -> Iterator[Stroke]:
    """Every stroke, in print order."""
    x = y = z = height = width = 0.0
    kind, region = "", 0
    rel_e = new_layer = False
    for raw in lines:
        line = raw.strip()
        if line.startswith(";"):
            if line == ";LAYER_CHANGE":
                new_layer = True
            elif line.startswith(";Z:"):
                z = float(line[3:])
            elif line.startswith(";HEIGHT:") and new_layer:   # later ones in a layer are single regions', a thick bridge's say
                height, new_layer = float(line[8:]), False
            elif line.startswith(";WIDTH:"):
                width = float(line[7:])
            elif line.startswith(";TYPE:"):
                kind, region = line[6:], region + 1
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
        if op in ("G2", "G3") and ("I" in w or "J" in w):   # an arc may end where it began: a full circle
            if extruding:
                points, length = _arc(x, y, nx, ny, w.get("I", 0.0), w.get("J", 0.0), op == "G2")
                yield Stroke(z, height, kind, region, width, points, length)
        elif extruding and (nx, ny) != (x, y):
            yield Stroke(z, height, kind, region, width, ((x, y), (nx, ny)), math.hypot(nx - x, ny - y))
        x, y = nx, ny


def _arc(x0, y0, x1, y1, i, j, cw) -> tuple[tuple[tuple[float, float], ...], float]:
    cx, cy = x0 + i, y0 + j
    r = math.hypot(i, j)
    a0, a1 = math.atan2(y0 - cy, x0 - cx), math.atan2(y1 - cy, x1 - cx)
    sweep = ((a0 - a1) if cw else (a1 - a0)) % (2 * math.pi) or 2 * math.pi
    n = max(1, math.ceil(sweep / ARC_STEP))
    turn = -sweep if cw else sweep
    mid = tuple((cx + r * math.cos(a0 + turn * k / n), cy + r * math.sin(a0 + turn * k / n)) for k in range(1, n))
    return ((x0, y0), *mid, (x1, y1)), r * sweep
