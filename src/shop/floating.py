"""Floating islands in sliced g-code: a piece of a layer with nothing printed under it.

    shop floating <file.gcode> [...]     exit 1 when a file has one, 0 when none does, 2 when one can't be read

``shop.hanging`` reads the model and Orca's own "floating regions" warning names only the object; this reads the
strokes that will be printed and says where. Each layer's strokes are drawn at their width and joined where they
touch; a joined piece with less than ``HELD`` of its area over the plastic just below is an island. "Just below"
reaches through ``GAP``, so a piece laid onto a breakaway fin or a slicer support is held. A slope, a bridge or an
overhang is joined to the piece it grows from, so it is not an island. An island is listed once, at the layer it
starts in, or where it reaches ``MIN_LENGTH``: what is printed on it has it underneath.
"""

from __future__ import annotations

import sys
from collections import defaultdict
from pathlib import Path
from typing import Iterable

from .strokes import strokes

HELD = 0.02         # a piece with less than this share of its area over plastic is an island (a guess, not a measured K2 number)
MIN_LENGTH = 2.0    # a shorter island gets no line (as hanging.MIN_LENGTH)
GAP = 0.3           # air a piece may be laid across onto what is under it, mm (RUNBOOK: Breakaway fins, 0.2; PETG 0.3)
WIDTH = 0.42        # a stroke whose region names no width
Z_TOL = 0.02


def islands(lines: Iterable[str]) -> list[dict]:
    """Every island, lowest first: ``z`` (its layer's top), ``x`` and ``y`` (min, max), ``length`` (mm, the longer side).

    Raises ValueError where the g-code has no Orca layer marks: nothing read is not nothing found."""
    import shapely

    drawn: dict[float, dict[float, list]] = defaultdict(lambda: defaultdict(list))   # layer top -> width -> paths
    heights: dict[float, float] = {}
    for s in strokes(lines):
        if s.height and s.kind != "Custom":      # not the start and end g-code's purge lines
            z = round(s.z, 3)
            heights[z] = s.height
            paths = drawn[z][s.width or WIDTH]
            if paths and paths[-1][-1] == s.points[0]:   # carries on from the last: one path, quicker to draw
                paths[-1].extend(s.points[1:])
            else:
                paths.append(list(s.points))

    if not drawn:
        raise ValueError("no printed layers found (no ;LAYER_CHANGE, ;Z: and ;HEIGHT: lines)")
    plastic = {z: shapely.union_all([shapely.MultiLineString(paths).buffer(w / 2, quad_segs=2) for w, paths in by_width.items()])
               for z, by_width in drawn.items()}
    found = []
    for z in sorted(drawn):
        floor = z - heights[z]
        if floor < Z_TOL:                        # on the bed
            continue
        below = shapely.union_all([p for b, p in plastic.items() if floor - GAP - Z_TOL <= b <= floor + Z_TOL])
        air = []
        for piece in shapely.get_parts(plastic[z]):
            if piece.intersection(below).area >= HELD * piece.area:
                continue
            x0, y0, x1, y1 = piece.bounds
            length = max(x1 - x0, y1 - y0)
            if length >= MIN_LENGTH:
                found.append({"z": z, "x": (round(x0, 1), round(x1, 1)), "y": (round(y0, 1), round(y1, 1)), "length": round(length, 1)})
            else:
                air.append(piece)                # too short for a line, and it holds nothing: what grows from it is listed
        if air:
            plastic[z] = plastic[z].difference(shapely.union_all(air))
    return found


def describe(i: dict) -> str:
    return (f"floating island at z {i['z']:g}: {i['length']} mm long with nothing printed under it, "
            f"x {i['x'][0]} to {i['x'][1]}, y {i['y'][0]} to {i['y'][1]}")


def warnings(gcode: Path | str) -> list[str]:
    """A line per island, lowest first, for the build log; one that says so where the file can't be read."""
    try:
        return _lines(gcode)
    except ValueError as e:
        return [f"floating check skipped: {e}"]


def _lines(gcode: Path | str) -> list[str]:
    with open(gcode, errors="replace") as f:
        return [describe(i) for i in islands(f)]


def main(argv: list[str]) -> int:
    if not argv or any(a.startswith("-") for a in argv):
        print("usage: shop floating <file.gcode> [...]", file=sys.stderr)
        return 2
    rc = 0
    for a in argv:
        try:
            found = _lines(a)
        except (OSError, ValueError) as e:
            print(f"{a}: {e}", file=sys.stderr)
            rc = 2
            continue
        for w in found:
            print(f"{a}: {w}")
            rc = max(rc, 1)
        if not found:
            print(f"{a}: no floating islands")
    return rc
