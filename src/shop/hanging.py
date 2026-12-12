"""Geometry that begins in mid-air: a layer's plastic with less than one line of the layer below under it.

A warning for the build log, never a failure. ``shop.overhang`` finds flat faces looking down; this finds
what has no flat face to flag: a downward-pointing edge or tip, a wedge whose lowest edge hangs below its
neighbour, an island. The mesh is cut into layers as the slicer would, and each layer compared with the
one below it, grown by one line width: what is left over, lies more than ``reach`` from anything below,
and meets the layer below along less than a quarter of its outline, starts on air. A slope or a curved
underside steps out along its whole edge each layer, however far, so it is not reported; the first layer
of a hanging tip meets the layer below only at its ends, and an island not at all.
Flat downward faces are left to ``shop.overhang``, which knows about breakaway fins, unless the whole
piece stands on nothing (an island), which that check does not report.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

from .thinwall import LINE, section

LAYER = 0.2            # layer height, mm (the K2 profiles' default)
REACH = 2 * LINE       # beyond this from the layer below, plastic is laid on air (a guess, not a measured K2 number)
MIN_LENGTH = 2.0       # a hanging region shorter than this gets no line (as overhang.MIN_SPAN)
HELD = 0.25            # a region whose outline meets the layer below for this share or more steps off it, not hangs


def _flat_down(mesh, z_lo: float, z_hi: float):
    """XY footprint of the flat faces looking down with their level in (z_lo, z_hi]."""
    from shapely import unary_union
    from shapely.geometry import Polygon

    tri = mesh.triangles
    z = tri[:, :, 2].mean(1)
    keep = (mesh.face_normals[:, 2] < -0.999) & (z > z_lo) & (z <= z_hi)
    polys = [Polygon(t[:, :2]) for t in tri[keep]]
    return unary_union([p.buffer(0.01) for p in polys if p.area > 1e-9])


def _reach(region, below) -> float:
    """How far the region gets from the layer below: the largest distance from its outline's points."""
    from shapely.geometry import MultiPoint

    if below.is_empty:
        return float("inf")
    ring = region.exterior.segmentize(LAYER)
    return max(below.distance(p) for p in MultiPoint(list(ring.coords)).geoms)


def _held(region, grown) -> float:
    """Share of the region's outline that runs along the layer below (grown by a line)."""
    edge = region.exterior
    return edge.intersection(grown.buffer(0.02)).length / edge.length if edge.length else 0.0


def hanging(mesh, line: float = LINE, layer: float = LAYER, reach: float = REACH) -> list[dict]:
    """Regions that begin in mid-air, merged up the layers they run through, lowest first.

    Each: ``z`` (print height of the first layer it shows in, the layer's top), ``z_to`` (the last),
    ``x`` and ``y`` (min, max over its layers), ``length`` (mm, the longer side of its first region's
    smallest box), ``reach`` (mm, the furthest it gets from the layer below).
    """
    z0, z1 = (float(v) for v in mesh.bounds[:, 2])
    heights = np.arange(z0 + layer / 2, z1, layer)
    found: list[dict] = []
    below = section(mesh, float(heights[0])) if len(heights) else None
    for k, z in enumerate(heights[1:], start=1):
        cur = section(mesh, float(z))
        if cur.is_empty:
            below = cur
            continue
        grown = below.buffer(line)
        pieces = list(getattr(cur, "geoms", [cur]))
        islands = [c for c in pieces if not c.intersects(grown)]         # flat-bottomed or not, nothing holds them
        new = cur.difference(grown)
        if not new.is_empty:
            new = new.difference(_flat_down(mesh, float(z - layer), float(z)).buffer(line))
        for r in islands + [g for g in getattr(new, "geoms", [new]) if not any(g.intersects(i) for i in islands)]:
            if r.is_empty or r.geom_type != "Polygon" or r.area < 1e-4:
                continue
            far = _reach(r, below)
            if far <= reach or _held(r, grown) >= HELD:
                continue
            box = r.minimum_rotated_rectangle
            bx, by = box.exterior.coords.xy if box.geom_type == "Polygon" else ([0], [0])
            length = max(np.hypot(bx[1] - bx[0], by[1] - by[0]), np.hypot(bx[2] - bx[1], by[2] - by[1])) if len(bx) > 2 else 0.0
            lo_x, lo_y, hi_x, hi_y = r.bounds
            top = float(z - z0 + layer / 2)      # print height: the bed at 0, the layer's top
            hit = next((f for f in found if f["z_to"] >= top - 1.5 * layer and
                        lo_x <= f["x"][1] + line and hi_x >= f["x"][0] - line and
                        lo_y <= f["y"][1] + line and hi_y >= f["y"][0] - line), None)
            if hit:
                hit["z_to"] = top
                hit["x"] = [min(hit["x"][0], lo_x), max(hit["x"][1], hi_x)]
                hit["y"] = [min(hit["y"][0], lo_y), max(hit["y"][1], hi_y)]
                hit["reach"] = max(hit["reach"], far)
            else:
                found.append({"z": top, "z_to": top, "x": [lo_x, hi_x], "y": [lo_y, hi_y], "length": float(length), "reach": far})
        below = cur
    out = []
    for f in found:
        if f["length"] < MIN_LENGTH and max(f["x"][1] - f["x"][0], f["y"][1] - f["y"][0]) < MIN_LENGTH:
            continue
        out.append({"z": round(f["z"], 2), "z_to": round(f["z_to"], 2),
                    "x": (round(f["x"][0], 1), round(f["x"][1], 1)), "y": (round(f["y"][0], 1), round(f["y"][1], 1)),
                    "length": round(f["length"], 1), "reach": round(min(f["reach"], 999.0), 1)})
    return out


def describe(h: dict) -> str:
    rise = f" (to z {h['z_to']})" if h["z_to"] > h["z"] else ""
    return (f"starts in mid-air at z {h['z']}{rise}: {h['length']} mm long, {h['reach']} mm from the layer below, "
            f"x {h['x'][0]} to {h['x'][1]}, y {h['y'][0]} to {h['y'][1]}")


def warnings(stl: Path | str, line: float = LINE) -> list[str]:
    import trimesh

    mesh = trimesh.load(stl)
    if not hasattr(mesh, "face_normals"):
        return []
    found = sorted(hanging(mesh, line), key=lambda h: -h["length"])
    lines = [describe(h) for h in found]
    return lines[:3] + ([f"and {len(lines) - 3} more places that start in mid-air, shorter"] if len(lines) > 3 else [])
