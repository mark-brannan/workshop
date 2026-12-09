"""Slivers, hairlines and chips: what cuts that land a hair apart leave on a model. Warnings, never failures.

Two cuts that nearly coincide (a bore whose edge lands a fraction of a millimetre from a slot's, a foot that
overhangs a countersink by half a line) leave geometry no one drew: a strip thinner than the nozzle prints,
a wall or step a few hundredths thick, a stub chopped off a strip, edges and faces too small to see. The slicer
drops some of it, prints some as blobs, and the viewer shades it as scratches. Four checks look for it:

- thin: a slice of the part loses area under a morphological opening (shrink by half of ``WIDTH``, grow back);
  what is lost is narrower than two lines. Slices run across each axis of the mesh as built, so a print-pose
  mesh is read in its layers and a model-frame mesh in its own frame.
- chip: a region of a slice far smaller than the largest in that slice: a strip chopped short, a stub.
- close faces: two exactly parallel faces nearer than ``GAP``: a wall, a slot or a step that thin.
- tiny: an edge shorter than ``EDGE`` on a crease, or a face smaller than ``FACE`` that is a flat of its own.

A drawn shape has these too, so the checks keep only what a drawing rarely holds. A thin or chipped piece
longer than ``LONG`` runs along a drawn edge (a 45° crest, a chamfer's foot) and is left out; a thin wall that
long is ``shop.thinwall``'s in the layers. Edges and faces inside a curve's tessellation are left out: an edge
must part faces at more than ``CREASE``, a face must be a flat of its own. A print clearance (0.2 and up) is
drawn, so ``GAP`` stops short of it.

Even so each check alone fires on drawn shapes, so the build log prints a place only where ``AGREE`` checks fire
together (a hairline that is also a chip, a lip with a hair-short edge at its root), the worst first, a repeated
cut once; every other place is counted in one line.

Thresholds are pencil, tuned 2026-12-09 on the k2-nozzle-wiper mount and brush holder and run over every project.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

from .thinwall import section

WIDTH = 0.8         # two lines of a 0.4 nozzle: narrower than this prints as one wobbly line or not at all
THIN_AREA = 0.02    # mm²: a lost piece smaller than this is a corner's crumb, not a feature
LONG = (0.8, 3.0)   # mm: a lost piece shorter than WIDTH is a corner; longer than 3 runs along a drawn edge
CHIP = 0.5          # mm²: a slice region under this, beside one CHIP_RATIO times larger, is a chip
CHIP_RATIO = 20
GAP = 0.15          # parallel faces nearer than this are a sliver wall, slot or step; a drawn print clearance is 0.2 or more
GAP_FLOOR = 0.005   # nearer than this is a tessellation's rounding, not a cut
STEP_FACES = 1.0    # mm²: a step counts between flats at least this big (a curve's facets are not flats)
EDGE = 0.06         # an edge on a crease shorter than this is the trace of two cuts nearly meeting
FACE = 0.001        # mm²: a flat of its own smaller than this, likewise
CREASE = np.radians(30)
LEVEL = 0.02        # slice levels nearer than this along an axis are one
MAX_LEVELS = 60     # per axis; past this the levels are thinned evenly
NEAR = 1.0          # findings of one check within this of each other are one
PLACE = 1.5         # findings of any checks within this of each other are one place
SHOW = 4            # places printed per mesh, worst first; the rest are counted
AGREE = 2           # checks that must fire at one place before it is printed

AXES = "xyz"


def _levels(coords: np.ndarray) -> np.ndarray:
    """Midpoints between the distinct vertex levels along one axis: between two, a slice changes only smoothly."""
    u = np.unique(np.round(coords, 4))
    keep = [u[0]]
    for c in u[1:]:
        if c - keep[-1] >= LEVEL:
            keep.append(c)
    u = np.array(keep)
    mids = (u[:-1] + u[1:]) / 2
    if len(mids) > MAX_LEVELS:
        mids = mids[np.linspace(0, len(mids) - 1, MAX_LEVELS).round().astype(int)]
    return mids


def _turned(mesh, axis: int):
    """The mesh with ``axis`` turned to Z (a cyclic swap of axes, so a turn, never a mirror) and the map back."""
    perm = [(axis + 1) % 3, (axis + 2) % 3, axis]
    m = mesh.copy()
    m.vertices = mesh.vertices[:, perm]
    return m, np.argsort(perm)


def _sides(poly) -> tuple[float, float]:
    box = poly.minimum_rotated_rectangle
    if box.geom_type != "Polygon":
        return 0.0, float(poly.length) / 2
    x, y = box.exterior.coords.xy
    a, b = np.hypot(x[1] - x[0], y[1] - y[0]), np.hypot(x[2] - x[1], y[2] - y[1])
    return float(min(a, b)), float(max(a, b))


def _pieces(m, z: float, width: float):
    """One slice's regions, the largest region's area, and what an opening of ``width`` loses from each region."""
    s = section(m, z)
    regions = [g for g in getattr(s, "geoms", [s]) if not g.is_empty and g.area > 1e-6]
    biggest = max((r.area for r in regions), default=0.0)
    chips = [r for r in regions if r.area < CHIP and biggest >= CHIP_RATIO * r.area]
    thin = []
    for r in regions:
        kept = r.buffer(-width / 2, join_style="mitre").buffer(width / 2, join_style="mitre")
        lost = r.difference(kept.buffer(1e-3, join_style="mitre"))
        thin += [p for p in getattr(lost, "geoms", [lost]) if not p.is_empty and p.area >= THIN_AREA]
    return chips, thin


def slice_findings(mesh, width: float = WIDTH) -> list[dict]:
    """Thin pieces and chips in slices across X, Y and Z: {"kind", "axis", "at", "size", "long"}.

    A piece longer than ``LONG`` runs along a drawn edge and is left out; a thin piece shorter than it is a corner.
    """
    import shapely

    out = []
    for axis in range(3):
        m, back = _turned(mesh, axis)
        for z in _levels(m.vertices[:, 2]):
            chips, thin = _pieces(m, float(z), width)
            for kind, ps in (("chip", chips), ("thin", thin)):
                for p in ps:
                    long_ = _sides(p)[1]
                    if long_ > LONG[1] or (kind == "thin" and long_ < LONG[0]):
                        continue
                    c = p.representative_point()
                    size = float(p.area) if kind == "chip" else 2 * float(shapely.maximum_inscribed_circle(p, 0.005).length)
                    out.append({"kind": kind, "axis": axis, "at": np.array([c.x, c.y, z])[back], "size": size,
                                "long": long_})
    return out


def _planes(mesh):
    """Faces grouped by the plane they lie in, exact parallels only: [(unit normal, offset, face indices)]."""
    n = mesh.face_normals
    d = np.einsum("ij,ij->i", n, mesh.triangles[:, 0])
    _, inv = np.unique(np.c_[np.round(n, 5), np.round(d, 4)], axis=0, return_inverse=True)
    groups: dict[int, list[int]] = {}
    for i, g in enumerate(inv.ravel()):
        groups.setdefault(int(g), []).append(i)
    return [(n[f[0]], float(np.mean(d[f])), np.array(f)) for f in groups.values()]


def _flat(mesh, faces, normal):
    """The faces projected into their plane as one shapely shape, and the plane's two in-plane axes."""
    from shapely import union_all
    from shapely.geometry import Polygon

    u = np.cross(normal, [1, 0, 0] if abs(normal[0]) < 0.9 else [0, 1, 0])
    u /= np.linalg.norm(u)
    v = np.cross(normal, u)
    tris = mesh.triangles[faces]
    uv = np.stack([tris @ u, tris @ v], axis=-1)
    e1, e2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
    keep = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) > 1e-12
    return union_all([Polygon(t) for t in uv[keep]]), u, v


def close_faces(mesh, gap: float = GAP) -> list[dict]:
    """Exactly parallel faces nearer than ``gap``: {"kind": "wall" | "slot" | "step", "size": apart, "at"}.

    wall: looking away from each other, plastic between, overlapping; slot: looking at each other, air between,
    overlapping; step: looking the same way, side by side, both flats of at least STEP_FACES.
    """
    planes = [p for p in _planes(mesh) if mesh.area_faces[p[2]].sum() > 1e-3]
    area = [float(mesh.area_faces[p[2]].sum()) for p in planes]
    buckets: dict[tuple, list[int]] = {}
    for i, (n, _, _) in enumerate(planes):
        buckets.setdefault(tuple(np.round(n, 3) + 0.0), []).append(i)
    out, seen = [], set()
    for key, idx in buckets.items():
        for other, opposed in ((tuple(-np.array(key) + 0.0), True), (key, False)):
            for i in idx:
                n1, d1, f1 = planes[i]
                for j in buckets.get(other, []):
                    if i == j or (min(i, j), max(i, j)) in seen:
                        continue
                    n2, d2, f2 = planes[j]
                    if np.dot(n1, n2) * (-1 if opposed else 1) < 1 - 1e-6:
                        continue
                    sep = d1 + d2 if opposed else d1 - d2        # opposed: plastic between when > 0
                    if not GAP_FLOOR <= abs(sep) < gap:
                        continue
                    if not opposed and min(area[i], area[j]) < STEP_FACES:
                        continue
                    seen.add((min(i, j), max(i, j)))
                    a, u, v = _flat(mesh, f1, n1)
                    b, _, _ = _flat(mesh, f2, n1)
                    if opposed:
                        meet = a.intersection(b)
                        if meet.area < 1e-3:
                            continue
                        kind = "wall" if sep > 0 else "slot"
                    else:
                        if a.distance(b) > 1e-3 or a.intersection(b).area > 1e-3:
                            continue
                        meet = a.buffer(gap).intersection(b.buffer(gap))
                        kind = "step"
                    c = meet.representative_point()
                    out.append({"kind": kind, "size": abs(sep), "at": c.x * u + c.y * v + n1 * (d1 - sep / 2)})
    return out


def tiny_bits(mesh) -> list[dict]:
    """Edges on a crease shorter than EDGE, and flats of their own smaller than FACE: {"kind", "size", "at"}."""
    import trimesh

    out = []
    v = mesh.vertices
    sharp = mesh.face_adjacency_angles > CREASE
    edges = mesh.face_adjacency_edges[sharp]
    length = np.linalg.norm(v[edges[:, 0]] - v[edges[:, 1]], axis=1)
    for (a, b), L in zip(edges, length):
        if 1e-4 < L < EDGE:
            out.append({"kind": "edge", "size": float(L), "at": (v[a] + v[b]) / 2})
    flat = mesh.face_adjacency[mesh.face_adjacency_angles < 1e-3]
    labels = trimesh.graph.connected_component_labels(flat, node_count=len(mesh.faces))
    area = np.bincount(labels, weights=mesh.area_faces)
    for lab in np.flatnonzero((area > 1e-6) & (area < FACE)):
        out.append({"kind": "face", "size": float(area[lab]), "at": mesh.triangles_center[labels == lab].mean(0)})
    return out


FAMILY = {"thin": "thin", "chip": "chip", "wall": "close", "slot": "close", "step": "close", "edge": "tiny", "face": "tiny"}


def findings(mesh) -> list[dict]:
    """Every finding, one per place and check, smallest first: {"kind", "size", "at", ...}.

    ``size`` is the thing's measure: across (thin), mm² (chip, face), apart (wall, slot, step), long (edge).
    """
    raw = slice_findings(mesh) + close_faces(mesh) + tiny_bits(mesh)
    kept: list[dict] = []
    for f in sorted(raw, key=lambda f: f["size"] / LIMIT[FAMILY[f["kind"]] if FAMILY[f["kind"]] != "tiny" else f["kind"]]):
        f = {**f, "at": np.asarray(f["at"], dtype=float)}
        if not any(FAMILY[k["kind"]] == FAMILY[f["kind"]] and np.linalg.norm(k["at"] - f["at"]) < NEAR for k in kept):
            kept.append(f)
    return kept


LIMIT = {"thin": WIDTH, "chip": CHIP, "close": GAP, "edge": EDGE, "face": FACE}


def places(fs: list[dict]) -> list[list[dict]]:
    """Findings gathered into places (within PLACE of the place's first), worst first.

    A place where more checks agree ranks higher; among equals, the one whose worst finding is furthest under
    its threshold.
    """
    out: list[list[dict]] = []
    for f in fs:
        for p in out:
            if np.linalg.norm(p[0]["at"] - f["at"]) < PLACE:
                p.append(f)
                break
        else:
            out.append([f])

    def rank(p):
        checks = {FAMILY[f["kind"]] for f in p}
        worst = min(f["size"] / LIMIT[FAMILY[f["kind"]] if FAMILY[f["kind"]] != "tiny" else f["kind"]] for f in p)
        return (-len(checks), worst)

    return sorted(out, key=rank)


def _where(at) -> str:
    x, y, z = (round(float(c), 1) + 0.0 for c in at)
    return f"near x {x} y {y} z {z}"


def _part(f) -> str:
    k, s = f["kind"], f["size"]
    if k == "thin":
        return f"{s:.2f} mm thin over {f['long']:.1f} mm in the slice across {AXES[f['axis']]} (under two lines, {WIDTH})"
    if k == "chip":
        return f"a {s:.2f} mm² chip in the slice across {AXES[f['axis']]}"
    if k in ("wall", "slot", "step"):
        return f"a {k} {s:.3f} mm thin between parallel faces"
    if k == "edge":
        return f"a {s:.4f} mm edge"
    return f"a {s:.2g} mm² face"


def lines(fs: list[dict]) -> list[str]:
    """Warning lines: the SHOW worst places where AGREE checks fired, each naming them, then a count of the rest.

    A place where one check fired alone is counted, never printed, and a mesh with no place where checks agree
    prints nothing: each check alone also fires on drawn shapes, and a build log that cries wolf is not read.
    """
    ps = places(fs)
    alike: dict[str, list[list[dict]]] = {}           # one line for a cut repeated (a row of holes, a mirrored pair)
    for p in ps:
        worst: dict[str, dict] = {}
        for f in p:
            worst.setdefault(FAMILY[f["kind"]], f)      # a place's findings are smallest first
        if len(worst) >= AGREE:
            what = "; ".join(_part(worst[c]) for c in ("thin", "chip", "close", "tiny") if c in worst)
            alike.setdefault(what, []).append(p)
    shown = list(alike.items())[:SHOW]
    if not shown:
        return []
    out = []
    for what, group in shown:
        more = f" (and {len(group) - 1} more alike)" if len(group) > 1 else ""
        out.append(f"sliver {_where(group[0][0]['at'])}{more}, where cuts nearly meet: {what}")
    told = {id(p) for _, group in shown for p in group}
    rest = [p for p in ps if id(p) not in told]
    if rest:
        agreed = sum(len({FAMILY[f["kind"]] for f in p}) >= AGREE for p in rest)
        n = {c: sum(FAMILY[f["kind"]] == c for p in rest for f in p) for c in ("thin", "chip", "close", "tiny")}
        names = {"thin": "thin", "chip": "chips", "close": "near faces", "tiny": "tiny edges or faces"}
        out.append(f"and {len(rest)} more sliver places ({agreed} where checks agree; "
                   + ", ".join(f"{names[c]} {v}" for c, v in n.items() if v) + ")")
    return out


def warnings(stl: Path | str) -> list[str]:
    import trimesh

    mesh = trimesh.load(stl)
    if not hasattr(mesh, "face_normals") or len(mesh.faces) == 0:
        return []
    try:
        return lines(findings(mesh))
    except Exception as e:  # noqa: BLE001 -- a check never fails the build: an odd mesh (not a closed solid) costs one line
        return [f"sliver check skipped: {type(e).__name__}: {e}"]

