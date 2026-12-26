"""Section properties: area, centroid and second moment of area, in plain Python.

Sources
  WIKI-I  "Second moment of area", section "Any polygon", Wikipedia, https://en.wikipedia.org/wiki/Second_moment_of_area
  WIKI-C  "Centroid", section "Of a polygon", Wikipedia, https://en.wikipedia.org/wiki/Centroid
"""

from __future__ import annotations

from typing import NamedTuple


class Section(NamedTuple):
    """area mm2; cx, cy the centroid; ix resists bending in y, iy bending in x, both about the centroid, mm4."""

    area: float
    cx: float
    cy: float
    ix: float
    iy: float


def rectangle(width: float, height: float) -> Section:
    """A rectangle centred on the origin, ``width`` along x and ``height`` along y: ix = width * height^3 / 12.

    Source: WIKI-I, "Rectangle with centroid at the origin". Units: mm. Exact.
    """
    return Section(width * height, 0.0, 0.0, width * height**3 / 12, height * width**3 / 12)


def polygon(points, holes=()) -> Section:
    """Any simple polygon, less its ``holes``: rings of (x, y), either way round, closed or not.

    Source: WIKI-I and WIKI-C, the shoelace sums; moved to the centroid by the parallel axis theorem.
    Units: mm. Assumes: no ring crosses itself, holes lie inside and do not overlap. Exact.
    """
    a = mx = my = ix = iy = 0.0
    for k, ring in enumerate([points, *holes]):
        ring = [(float(p[0]), float(p[1])) for p in ring]
        ra = rx = ry = rix = riy = 0.0
        for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1]):
            cr = x0 * y1 - x1 * y0
            ra += cr / 2
            rx += (x0 + x1) * cr / 6
            ry += (y0 + y1) * cr / 6
            rix += (y0 * y0 + y0 * y1 + y1 * y1) * cr / 12
            riy += (x0 * x0 + x0 * x1 + x1 * x1) * cr / 12
        s = (1 if ra >= 0 else -1) * (1 if k == 0 else -1)
        a, mx, my, ix, iy = a + s * ra, mx + s * rx, my + s * ry, ix + s * rix, iy + s * riy
    if a <= 0:
        raise ValueError("a section needs some area")
    cx, cy = mx / a, my / a
    return Section(a, cx, cy, ix - a * cy * cy, iy - a * cx * cx)
