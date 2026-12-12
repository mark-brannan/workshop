"""``shop measure``: read a mesh's sizes without opening a viewer.

    shop measure <mesh>                         bounding box, volume, whether it is closed
    shop measure <mesh> --at x|y|z=<h>          the section there: each region's size and area, holes in it
    shop measure <mesh> --holes z[=<h>,...]     hole centres and diameters seen looking along an axis, sliced at
                                                the given heights (the middle of the part by default), with the
                                                distances between hole centres
    shop measure <mesh> --between x=<a>,<b>     a distance along an axis between two planes (flat faces) of
                                                the mesh: the faces' heights nearest each value, and the gap

Meshes load through trimesh (STL, 3MF, OBJ, PLY); a STEP file loads through build123d and is tessellated. A
hole is a ring inside a section; its diameter is that of the circle through its points, and a ring that is
not round within ``ROUND`` of its radius is reported as a slot, with its size across. Sizes are mm, to the
hundredth: the mesh's own facets, not a caliper.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

from .thinwall import section

AXES = "xyz"
ROUND = 0.03   # a ring whose points stray from its mean radius by more than this fraction is a slot, not a hole
MIN_HOLE = 0.2  # mm: a ring smaller than this across is a slice's crumb


def load(path: Path | str):
    """A single trimesh mesh from a file; a STEP file is tessellated through build123d."""
    import trimesh

    p = Path(path)
    if p.suffix.lower() in (".step", ".stp"):
        from build123d import import_step

        verts, tris = import_step(str(p)).tessellate(0.01, 0.1)
        return trimesh.Trimesh([(v.X, v.Y, v.Z) for v in verts], tris)
    m = trimesh.load(p, force="mesh")
    if not hasattr(m, "faces") or len(m.faces) == 0:
        raise ValueError(f"{p}: no triangles to measure")
    return m


def bbox(mesh) -> dict:
    lo, hi = mesh.bounds
    return {
        "min": lo, "max": hi, "size": hi - lo,
        "volume": float(mesh.volume) if mesh.is_watertight else None,
        "watertight": bool(mesh.is_watertight),
    }


def _turned(mesh, axis: int):
    """The mesh with ``axis`` moved to z (x and y keep their order), so a z section is a section along ``axis``."""
    import trimesh

    keep = [i for i in range(3) if i != axis]
    return trimesh.Trimesh(mesh.vertices[:, keep + [axis]], mesh.faces, process=False), keep


def _polys(geom):
    return [g for g in getattr(geom, "geoms", [geom]) if not g.is_empty and g.geom_type == "Polygon"]


def _ring(ring) -> dict:
    """A hole's ring: centre, diameter (a circle fit) and whether it is round."""
    pts = np.array(ring.coords)[:-1]
    # algebraic least-squares circle: x² + y² = 2ax + 2by + c
    A = np.c_[2 * pts, np.ones(len(pts))]
    sol, *_ = np.linalg.lstsq(A, (pts ** 2).sum(axis=1), rcond=None)
    c = sol[:2]
    r = np.hypot(*(pts - c).T)
    rad = float(np.sqrt(max(sol[2] + c @ c, 0.0)))
    round_ = rad > 0 and float(np.ptp(r)) / rad < ROUND * 2
    x0, y0, x1, y1 = ring.bounds
    return {
        "centre": (float(c[0]), float(c[1])) if round_ else ((x0 + x1) / 2, (y0 + y1) / 2),
        "diameter": 2 * rad if round_ else None,
        "across": (x1 - x0, y1 - y0),
        "round": bool(round_),
    }


def cut(mesh, axis: str, h: float) -> list[dict]:
    """The section at ``axis`` = ``h``: one dict per region, with its size, area and holes (in the two other axes)."""
    a = AXES.index(axis)
    turned, keep = _turned(mesh, a)
    out = []
    for poly in _polys(section(turned, h)):
        x0, y0, x1, y1 = poly.bounds
        holes = [_ring(r) for r in poly.interiors if max(np.ptp(np.array(r.coords), axis=0)) >= MIN_HOLE]
        out.append({
            "axes": (AXES[keep[0]], AXES[keep[1]]),
            "min": (x0, y0), "max": (x1, y1), "size": (x1 - x0, y1 - y0),
            "area": float(poly.area), "holes": holes,
        })
    return out


def holes(mesh, axis: str, heights: list[float] | None = None) -> list[dict]:
    """Holes seen along ``axis``: each ring of each section, deduplicated across heights by centre."""
    a = AXES.index(axis)
    lo, hi = mesh.bounds[:, a]
    heights = heights or [(lo + hi) / 2]
    found: list[dict] = []
    for h in heights:
        for region in cut(mesh, axis, h):
            for hole in region["holes"]:
                hole = {**hole, "axes": region["axes"], "at": h}
                if not any(np.hypot(*np.subtract(hole["centre"], f["centre"])) < 0.05 for f in found):
                    found.append(hole)
    return sorted(found, key=lambda f: (round(f["centre"][1], 1), f["centre"][0]))


def planes(mesh, axis: str, tol: float = 1e-3) -> np.ndarray:
    """Heights along ``axis`` of the mesh's flat faces that face along it, distinct to ``tol``, ascending."""
    a = AXES.index(axis)
    flat = np.abs(mesh.face_normals[:, a]) > 0.999
    zs = np.sort(mesh.triangles_center[flat][:, a])
    if len(zs) == 0:
        return zs
    return np.array([g.mean() for g in np.split(zs, np.where(np.diff(zs) > tol)[0] + 1)])


def between(mesh, axis: str, a: float, b: float) -> dict:
    """The flat faces along ``axis`` nearest the two values, and the distance between them."""
    zs = planes(mesh, axis)
    if len(zs) < 2:
        raise ValueError(f"fewer than two flat faces face along {axis}")
    p, q = (float(zs[np.argmin(np.abs(zs - v))]) for v in (a, b))
    return {"axis": axis, "from": p, "to": q, "distance": abs(q - p)}


def _hundredth(v: float) -> str:
    return f"{v:.2f}"


def table(mesh, at: list[tuple[str, float]], hole_axes: list[tuple[str, list[float] | None]],
          gaps: list[tuple[str, float, float]]) -> str:
    b = bbox(mesh)
    lines = ["| | x | y | z |", "|---|---|---|---|"]
    for name, row in (("min", b["min"]), ("max", b["max"]), ("size", b["size"])):
        lines.append(f"| {name} | " + " | ".join(_hundredth(v) for v in row) + " |")
    s = b["size"]
    lines += ["", f"bounding box {_hundredth(s[0])} x {_hundredth(s[1])} x {_hundredth(s[2])}; "
              + (f"volume {b['volume']:.0f} mm3" if b["watertight"] else "not watertight: no volume")]
    for axis, h in at:
        regions = cut(mesh, axis, h)
        lines += ["", f"section {axis} = {h:g}: " + (f"{len(regions)} region(s)" if regions else "nothing there")]
        for i, r in enumerate(regions, 1):
            u, v = r["axes"]
            lines.append(f"  region {i}: {_hundredth(r['size'][0])} ({u}) x {_hundredth(r['size'][1])} ({v}), "
                         f"area {r['area']:.1f} mm2, {len(r['holes'])} hole(s)")
            for hole in r["holes"]:
                lines.append("    " + _hole_line(hole, (u, v)))
    for axis, heights in hole_axes:
        found = holes(mesh, axis, heights)
        lines += ["", f"holes along {axis}: {len(found)}"]
        for i, hole in enumerate(found, 1):
            lines.append(f"  {i}: " + _hole_line(hole, hole["axes"]))
        for i in range(len(found)):
            for j in range(i + 1, len(found)):
                d = np.hypot(*np.subtract(found[i]["centre"], found[j]["centre"]))
                lines.append(f"  {i + 1} to {j + 1}: {_hundredth(float(d))} between centres")
    for axis, p, q in gaps:
        g = between(mesh, axis, p, q)
        lines += ["", f"{axis}: face at {_hundredth(g['from'])} to face at {_hundredth(g['to'])}: {_hundredth(g['distance'])}"]
    return "\n".join(lines)


def _hole_line(hole: dict, axes) -> str:
    c = f"at ({axes[0]} {_hundredth(hole['centre'][0])}, {axes[1]} {_hundredth(hole['centre'][1])})"
    if hole["round"]:
        return f"hole d{_hundredth(hole['diameter'])} {c}"
    return f"slot {_hundredth(hole['across'][0])} x {_hundredth(hole['across'][1])} {c}"


def _floats(s: str) -> list[float]:
    return [float(v) for v in s.split(",") if v]


def main(args: list[str]) -> int:
    if not args or args[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0 if args else 2
    path, rest = args[0], args[1:]
    at: list[tuple[str, float]] = []
    hole_axes: list[tuple[str, list[float] | None]] = []
    gaps: list[tuple[str, float, float]] = []
    try:
        i = 0
        while i < len(rest):
            flag = rest[i]
            val = rest[i + 1] if i + 1 < len(rest) else ""
            axis, _, num = val.partition("=")
            if flag not in ("--at", "--holes", "--between") or axis not in tuple(AXES):
                raise ValueError(f"{flag} {val}".strip() + ": want --at x|y|z=<h>, --holes x|y|z[=<h>,...] or --between x|y|z=<a>,<b>")
            if flag == "--at":
                at.append((axis, float(num)))
            elif flag == "--holes":
                hole_axes.append((axis, _floats(num) or None))
            else:
                p, q = _floats(num)
                gaps.append((axis, p, q))
            i += 2
        mesh = load(path)
        print(table(mesh, at, hole_axes, gaps))
    except (OSError, ValueError) as e:
        print(f"shop measure: {e}", file=sys.stderr)
        return 2
    return 0
