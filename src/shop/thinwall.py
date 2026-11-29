"""Thin-wall warning: where a printed part, cut level with the bed, narrows to less than one extrusion line.

The slicer drops what is narrower than a line, so the wall prints open there. The usual cause is a
rounded outside corner round a square inside corner: the wall is full thickness along both sides
and a sliver on the diagonal. The remedy is a fillet inside (outside radius minus the wall).

Reports necks (plastic with open air on two sides) and slivers (a fin longer than it is wide).
A sharp outside corner alone is not reported: the slicer rounds it and nothing opens.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

LINE = 0.45   # one extrusion line, 0.4 nozzle (AGENTS.md, Conventions)
Z_STEP = 1.0  # levels cut per mm of height: a guess; a thin spot shorter than this in Z can be missed


def section(mesh, z: float):
    """The solid cross-section of a mesh at height z, as shapely geometry (even-odd over the cut loops)."""
    import trimesh
    from shapely import unary_union
    from shapely.geometry import LineString, Polygon
    from shapely.ops import polygonize

    segs = trimesh.intersections.mesh_plane(mesh, (0, 0, 1), (0, 0, z))
    if len(segs) == 0:
        return Polygon()
    xy = np.round(segs[:, :, :2], 5)
    xy = xy[(xy[:, 0] != xy[:, 1]).any(axis=1)]
    faces = list(polygonize(unary_union([LineString(s) for s in xy])))
    shells = [Polygon(f.exterior) for f in faces]
    solid = [f for f in faces if sum(s.contains(f.representative_point()) for s in shells) % 2 == 1]
    return unary_union(solid)


def thin_spots_2d(solid, line: float = LINE) -> list[dict]:
    """Thin spots of one cross-section: [{"at": (x, y), "width": mm, "kind": "neck" | "sliver"}]."""
    from shapely.geometry import LinearRing, Point
    from shapely.ops import nearest_points

    out = []
    lim, d = line - 0.01, (line - 0.01) / 2

    def add(a, b, kind, width):
        at = ((a.x + b.x) / 2, (a.y + b.y) / 2)
        if any(np.hypot(at[0] - o["at"][0], at[1] - o["at"][1]) < 3 * line for o in out):
            return  # the same spot, already found by an earlier rule
        out.append({"at": (round((a.x + b.x) / 2, 1), round((a.y + b.y) / 2, 1)), "width": round(width, 2), "kind": kind})

    for poly in getattr(solid, "geoms", [solid]):
        if poly.is_empty:
            continue
        # a wall between two voids (a hole and the outside, or two holes): the gap between their outlines
        rings = [LinearRing(poly.exterior.coords)] + [LinearRing(i.coords) for i in poly.interiors]
        for i, a in enumerate(rings):
            for b in rings[i + 1:]:
                if a.distance(b) < lim:
                    add(*nearest_points(a, b), "neck", a.distance(b))
        core = poly.buffer(-d)
        parts = [g for g in getattr(core, "geoms", [core]) if not g.is_empty]
        # a waist in one outline: shrinking by half a line parts it
        for i, a in enumerate(parts):
            for b in parts[i + 1:]:
                if a.distance(b) < 3 * line:
                    m, n = nearest_points(a, b)
                    mid = Point((m.x + n.x) / 2, (m.y + n.y) / 2)
                    near = sorted(r.distance(mid) for r in rings)
                    add(m, n, "neck", near[0] + near[1] if len(near) > 1 else 2 * near[0])
        # a fin: what half a line of shrinking removes, when it is longer than a corner's leftover
        for p in getattr(poly.difference(core.buffer(d * 1.02)), "geoms", []):
            box = p.minimum_rotated_rectangle
            if p.area < 1e-6 or box.geom_type != "Polygon":
                continue
            x, y = box.exterior.coords.xy
            sides = sorted((np.hypot(x[1] - x[0], y[1] - y[0]), np.hypot(x[2] - x[1], y[2] - y[1])))
            if sides[1] > 3 * line:
                c = p.representative_point()
                add(c, c, "sliver", sides[0])
    return out


def thin_spots(mesh, line: float = LINE, z_step: float = Z_STEP) -> list[dict]:
    """Thin spots over the part's height, one per place: the thinnest, with the z range it runs over."""
    z0, z1 = mesh.bounds[:, 2]
    found: dict[tuple, dict] = {}
    for z in np.arange(z0 + z_step / 2, z1, z_step):
        for s in thin_spots_2d(section(mesh, float(z)), line):
            key = (round(s["at"][0]), round(s["at"][1]), s["kind"])
            f = found.setdefault(key, {**s, "z": [round(float(z), 1), round(float(z), 1)]})
            f["z"][1] = round(float(z), 1)
            if s["width"] < f["width"]:
                f["width"], f["at"] = s["width"], s["at"]
    return sorted(found.values(), key=lambda s: s["width"])


def warnings(stl: Path | str) -> list[str]:
    import trimesh

    mesh = trimesh.load(stl)
    if not hasattr(mesh, "face_normals"):
        return []
    lines = [
        f"thin {s['kind']} {s['width']} mm, under one line ({LINE}): prints open, near x {s['at'][0]} y {s['at'][1]}, z {s['z'][0]} to {s['z'][1]}"
        for s in thin_spots(mesh)
    ]
    return lines[:3] + ([f"and {len(lines) - 3} more thin spots"] if len(lines) > 3 else [])
