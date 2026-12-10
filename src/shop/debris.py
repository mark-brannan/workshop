"""Layered-revision debris: geometry nobody designed, left by a model built up one box, cut and edge break at a time.

A warning for the build log, never a failure. Each body is a closed solid, so ``shop.solid`` sees nothing; the
debris is in its form. Four kinds, each with its spot (x, y, z) and the body it is on:

- **stub**: a piece of a run cut down to a scrap, under ``STUB`` mm or under a third of the run it was cut from,
  where the cut is open to the air (a hole through a plate leaves its plate whole and is not one) and no wider than
  ``NOTCH`` times the piece (a wider gap is a slot or clearance drawn on purpose, its pieces whole).
- **mixed edge break**: on one body's top edges, or its outer verticals, square, 45° and rounded breaks mixed;
  a round that stops in a square edge is the spot given when there is one.
- **clashing curve**: a curved cut (bore, countersink, a round mask) meeting a flat or 45° face it is not square
  to, at a sharp edge: a round bite out of a corner. A bore's own mouth on the face it goes through is not one.
- **micro-step**: a flat face under ``STEP`` mm wide between a convex and a concave sharp edge: a ledge left where
  two boxes overlap, a box overruns another, or a cut plane trims a body. An upright one counts under ``RISER``.

The mesh is read as planar patches (triangles joined where flat to each other); a patch whose edges are mostly
smooth (under ``SMOOTH`` degrees), or a strip joined smoothly to two strips as wide, is a facet of a curve, and
facets joined by smooth edges are one curved patch.
Stubs come from the body filled into a grid and read along each axis. Thresholds are guesses tuned on
k2-nozzle-wiper's bare mount at 1d4f60f and the repo's built parts; a fix is a redraw, see the simplify-part skill.
"""

from __future__ import annotations

import re
from pathlib import Path

import numpy as np

FLAT = np.radians(0.5)      # triangles this close to coplanar are one face
SMOOTH = np.radians(25.0)   # under this, an edge is a facet edge of a curve ($fn 15 and up)
WALL = 2.5                  # a piece this short along the run is a wall or plate across it, not a stub
STUB = 5.0                  # a piece of a run shorter than this, or a third of the run, is a stub
STEP = 0.4                  # a flat face under a line wide (0.45) between a convex and a concave edge is a micro-step
RISER = 0.1                 # an upright one is a jog the wall's perimeter rides over, until it is a sliver this thin
NOTCH = 1.5                 # a cut's gap wider than this many times the piece it leaves is a void drawn on purpose
CUT_R = 6.0                 # a curve wider than this is a body's own corner, not a cut
ROUND_R = 3.0               # a convex curve of this radius or less turning 60 to 120 degrees is an edge round
MIX = 0.2                   # the lesser class is at least this share of the greatest, or it is a detail, not a mix
MIN_RUN = 2.0               # an edge class shorter than this in total does not count toward a mix
RUN = 2.0                   # a run is at least this many times as long as its section is wide
SAME = 0.7                  # the stub's section and its run's elsewhere agree this well (IoU): one run, cut
MIN_STUB_VOL = 15.0         # mm3: a stub smaller than this is grid noise


def _components(n: int, a: np.ndarray, b: np.ndarray) -> np.ndarray:
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components

    g = coo_matrix((np.ones(len(a)), (a, b)), shape=(n, n))
    return connected_components(g, directed=False)[1]


class _Patches:
    """Planar patches, facets and curved patches of one body."""

    def __init__(self, mesh):
        self.m = mesh
        adj = mesh.face_adjacency
        self.adj, self.ang, self.cvx = adj, mesh.face_adjacency_angles, mesh.face_adjacency_convex
        ev = mesh.vertices[mesh.face_adjacency_edges]
        self.emid, self.evec = ev.mean(1), ev[:, 1] - ev[:, 0]
        self.elen = np.linalg.norm(self.evec, axis=1)
        flat = self.ang < FLAT
        self.plane = _components(len(mesh.faces), adj[flat, 0], adj[flat, 1])
        pa, pb = self.plane[adj[:, 0]], self.plane[adj[:, 1]]
        self.border = pa != pb
        npl = self.plane.max() + 1
        smooth = self.border & (self.ang < SMOOTH)
        tot = np.bincount(pa[self.border], self.elen[self.border], npl) + np.bincount(pb[self.border], self.elen[self.border], npl)
        self.perimeter = tot
        sm = np.bincount(pa[smooth], self.elen[smooth], npl) + np.bincount(pb[smooth], self.elen[smooth], npl)
        area = mesh.area_faces
        self.parea = np.bincount(self.plane, area, npl)
        self.facet = (sm >= 0.5 * np.maximum(tot, 1e-9)) | self._strips(pa, pb, smooth, sm, npl)   # per planar patch
        nrm = np.zeros((npl, 3))
        np.add.at(nrm, self.plane, mesh.face_normals * area[:, None])
        self.pnormal = nrm / np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
        # curved patches: facets joined across smooth edges
        fa, fb = self.facet[pa], self.facet[pb]
        join = smooth & fa & fb
        self.curve = _components(npl, pa[join], pb[join])
        self.curve[~self.facet] = -1
        self.pa, self.pb = pa, pb

    def _strips(self, pa, pb, smooth, sm, npl) -> np.ndarray:
        """Facets whose smooth edges are their short sides: a short cylinder's band, a thread's flank, a facet a cut ate into.
        Each is joined smoothly to two neighbours or more as wide across as itself; a flat face beside a round is far wider."""
        across = self.parea / np.maximum(sm / 2, 1e-9)        # a strip's width between its smooth edges
        a, b = pa[smooth], pb[smooth]
        ratio = across[a] / np.maximum(across[b], 1e-12)
        alike = (ratio > 0.5) & (ratio < 2.0)
        pairs = np.unique(np.c_[np.r_[a[alike], b[alike]], np.r_[b[alike], a[alike]]], axis=0)
        return np.bincount(pairs[:, 0], minlength=npl) >= 2 if len(pairs) else np.zeros(npl, bool)

    def curves(self) -> list[dict]:
        """Each curved patch: faces, convex or not, axis, turn (deg), radius, its points."""
        out = []
        m = self.m
        for c in np.unique(self.curve[self.curve >= 0]):
            planes = np.flatnonzero(self.curve == c)
            if len(planes) < 2:
                continue
            faces = np.flatnonzero(np.isin(self.plane, planes))
            inner = np.isin(self.pa, planes) & np.isin(self.pb, planes) & self.border
            convex = self.elen[inner & self.cvx].sum() >= self.elen[inner & ~self.cvx].sum()
            n = self.pnormal[planes]
            w = self.parea[planes]
            nc = n - (n * w[:, None]).sum(0) / w.sum()
            s = np.linalg.svd(nc, full_matrices=False)
            axis = s[2][-1] if s[1][1] > 0.05 * s[1][0] else np.cross(n[np.argmin(n @ n[0])], n[0])
            twisted = len(s[1]) > 2 and s[1][2] > 0.15 * s[1][0]     # normals off one plane: a corner where rounds meet, no one axis
            axis = axis / max(np.linalg.norm(axis), 1e-12)
            u = np.cross(axis, [1, 0, 0] if abs(axis[0]) < 0.9 else [0, 1, 0])
            u /= np.linalg.norm(u)
            v = np.cross(axis, u)
            th = np.sort(np.arctan2(n @ v, n @ u))
            gaps = np.diff(np.concatenate([th, th[:1] + 2 * np.pi]))
            turn = float(np.degrees(2 * np.pi - gaps.max())) if len(th) > 1 else 0.0
            pts = m.triangles_center[faces]
            p2 = np.c_[pts @ u, pts @ v]
            A = np.c_[2 * p2, np.ones(len(p2))]
            try:
                sol = np.linalg.lstsq(A, (p2 ** 2).sum(1), rcond=None)[0]
                r = float(np.sqrt(max(sol[2] + sol[0] ** 2 + sol[1] ** 2, 0.0)))
            except np.linalg.LinAlgError:
                r = float("inf")
            verts = m.vertices[np.unique(m.faces[faces])]
            out.append({"id": int(c), "planes": planes, "faces": faces, "convex": bool(convex), "axis": axis,
                        "turn": turn, "r": r, "twisted": bool(twisted), "verts": verts, "centre": verts.mean(0)})
        return out


def _xyz(p) -> str:
    return f"({p[0]:.1f}, {p[1]:.1f}, {p[2]:.1f})"


# ---- 2. mixed edge breaks ------------------------------------------------------------------------------------

def _kind(d: np.ndarray, b: np.ndarray) -> str | None:
    if abs(d[2]) < 0.3 and b[2] > 0.3:     # top edges along one axis: a profile's ends are square across its run, not a mix
        return "top (along x)" if abs(d[0]) >= abs(d[1]) else "top (along y)"
    if abs(d[2]) > 0.9 and abs(b[2]) < 0.3:
        return "vertical"
    return None


def _on_hull(mesh, pts: np.ndarray, tol: float = 0.5) -> np.ndarray:
    """Which points lie within ``tol`` of the body's convex hull: on its outside."""
    hull = mesh.convex_hull
    nrm = hull.face_normals
    off = (hull.triangles_center * nrm).sum(1)
    d = (pts @ nrm.T - off).max(1)          # signed distance to the hull, <= 0 inside
    return d > -tol


def mixed_breaks(P: _Patches, curves: list[dict]) -> list[dict]:
    m = P.m
    keep = P.border & P.cvx & ~P.facet[P.pa] & ~P.facet[P.pb] & (P.elen > 1e-3)
    deg = np.degrees(P.ang)
    nsum = m.face_normals[P.adj[:, 0]] + m.face_normals[P.adj[:, 1]]
    bis = nsum / np.maximum(np.linalg.norm(nsum, axis=1, keepdims=True), 1e-12)
    dirs = P.evec / np.maximum(P.elen[:, None], 1e-12)
    runs: dict[str, dict[str, list]] = {}
    cand = np.flatnonzero(keep & (((deg >= 75) & (deg <= 105)) | ((deg >= 35) & (deg <= 55))))
    outer = set(cand[_on_hull(m, P.emid[cand])]) if len(cand) else set()
    for cls, lo, hi in (("square", 75, 105), ("45°", 35, 55)):
        for e in np.flatnonzero(keep & (deg >= lo) & (deg <= hi)):
            if e not in outer:      # an edge inside a hole or a notch is not one of the part's outer edges
                continue
            k = _kind(dirs[e], bis[e])
            if k:
                runs.setdefault(k, {}).setdefault(cls, []).append((P.elen[e], P.emid[e], dirs[e]))
    rounds = []
    for c in curves:
        if not c["convex"] or not 60 <= c["turn"] <= 120 or c["r"] > ROUND_R:
            continue
        b = m.face_normals[c["faces"]].mean(0)
        b /= max(np.linalg.norm(b), 1e-12)
        k = _kind(c["axis"], b)
        if k:
            span = c["verts"] @ c["axis"]
            length = float(span.max() - span.min())
            runs.setdefault(k, {}).setdefault("round", []).append((length, c["centre"], c["axis"], c))
            rounds.append((k, c))
    out = []
    for k, classes in runs.items():
        tot = {cls: sum(s[0] for s in segs) for cls, segs in classes.items()}
        top = max(tot.values())
        have = [cls for cls, t in tot.items() if t >= MIN_RUN and t >= MIX * top]
        if len(have) < 2:
            continue
        spot, what = None, None
        if "round" in have and "square" in have:     # a round that stops in a square edge on its own line
            sq = classes["square"]
            for _, c in [rc for rc in rounds if rc[0] == k]:
                for ln, mid, d in sq:
                    if abs(d @ c["axis"]) > 0.95 and np.min(np.linalg.norm(c["verts"] - mid, axis=1)) < max(1.0, ln / 2 + 0.2):
                        spot, what = mid, f"an R{c['r']:.1f} round stops in a square edge"
                        break
                if spot is not None:
                    break
        if spot is None:
            least = min(have, key=lambda cls: tot[cls])
            spot = max(classes[least], key=lambda s: s[0])[1]
            what = f"{least} among them"
        mix = ", ".join(f"{cls} {tot[cls]:.0f} mm" for cls in sorted(have, key=lambda cls: -tot[cls]))
        radii = sorted({round(s[3]["r"], 1) for s in classes.get("round", []) if s[0] >= 0.5})
        if len(radii) > 1:
            mix += f" (rounds R{', R'.join(str(r) for r in radii)})"
        out.append({"kind": k, "spot": spot, "text": f"{k} edges mix {mix}; {what} at {_xyz(spot)}", "size": sum(tot.values())})
    # one body's rounds of different radii among edges of one kind (a 1.0 round stepping to a 0.6)
    return out


# ---- 3. clashing curves -------------------------------------------------------------------------------------

def clashes(P: _Patches, curves: list[dict]) -> list[dict]:
    out = []
    sharp = P.border & (P.ang >= SMOOTH)
    for c in curves:
        if c["turn"] < 20 or c["r"] > CUT_R or c["twisted"]:   # a round is cut as much as a bore is: a round mask run into solid leaves a groove
            continue
        if c["convex"] and (c["turn"] > 120 or c["r"] > ROUND_R):   # a boss or a post, not an edge round
            continue
        inc = np.isin(P.pa, c["planes"]) | np.isin(P.pb, c["planes"])
        e = np.flatnonzero(inc & sharp)
        other = np.where(np.isin(P.pa[e], c["planes"]), P.pb[e], P.pa[e])
        flat = ~P.facet[other] & (2 * P.parea[other] / np.maximum(P.perimeter[other], 1e-9) >= STEP)   # a sliver at a thread's start is no face
        e, other = e[flat], other[flat]
        cos = np.abs(P.pnormal[other] @ c["axis"])
        bad = cos < 0.95
        if not bad.any():
            continue
        length = float(P.elen[e[bad]].sum())
        if length < 0.5:
            continue
        mid = P.emid[e[bad]][np.argmax(P.elen[e[bad]])]
        face = np.degrees(np.arccos(np.clip(np.abs(P.pnormal[other[bad]][:, 2]), 0, 1)))
        tilt = "45° " if np.any(np.abs(face - 45) < 8) else ""
        what = "round" if c["convex"] else "bore" if c["turn"] > 300 else "curved cut"
        out.append({"spot": mid, "size": length,
                    "text": f"an R{c['r']:.1f} {what} meets a {tilt}flat face at a sharp edge, {length:.1f} mm of it, at {_xyz(mid)}"})
    return out


# ---- 4. micro-steps -----------------------------------------------------------------------------------------

def micro_steps(P: _Patches, step: float = STEP) -> list[dict]:

    m = P.m
    big = np.radians(60)
    sharp = P.border & (P.ang >= big)
    npl = len(P.facet)
    cx = np.bincount(P.pa[sharp & P.cvx], minlength=npl) + np.bincount(P.pb[sharp & P.cvx], minlength=npl)
    cc = np.bincount(P.pa[sharp & ~P.cvx], minlength=npl) + np.bincount(P.pb[sharp & ~P.cvx], minlength=npl)
    out = []
    tangent = P.border & (P.ang < SMOOTH) & (P.facet[P.pa] | P.facet[P.pb])     # a slot's flat wall runs into its round ends
    tan = np.bincount(P.pa[tangent], minlength=npl) + np.bincount(P.pb[tangent], minlength=npl)
    for p in np.flatnonzero(~P.facet & (cx > 0) & (cc > 0) & (tan == 0) & (P.parea > 0.02)):
        faces = np.flatnonzero(P.plane == p)
        n = P.pnormal[p]
        w = 2 * P.parea[p] / max(P.perimeter[p], 1e-9)       # a strip's width; more than it for any other shape
        face = "ledge" if abs(n[2]) > 0.9 else "riser" if abs(n[2]) < 0.1 else "sloped step"
        if w >= (RISER if face == "riser" else step):
            continue
        length = P.perimeter[p] / 2 - w
        mid = m.triangles_center[faces].mean(0)
        if mid[2] - m.bounds[0][2] < 0.5:      # a brim's or a fin foot's edge on the bed: drawn one layer thin on purpose
            continue
        out.append({"spot": mid, "size": float(length),
                    "text": f"a {w:.2f} mm {face} {length:.1f} mm long at {_xyz(mid)}"})
    return out


# ---- 1. stubs -----------------------------------------------------------------------------------------------

def _grid(mesh, pitch: float):
    """Occupancy of the body on a grid of cell centres: (occ[x, y, z], origin)."""
    import shapely

    from .thinwall import section

    lo, hi = mesh.bounds
    xs = np.arange(lo[0] + pitch / 2, hi[0], pitch)
    ys = np.arange(lo[1] + pitch / 2, hi[1], pitch)
    zs = np.arange(lo[2] + pitch / 2, hi[2], pitch)
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    occ = np.zeros((len(xs), len(ys), len(zs)), bool)
    for k, z in enumerate(zs):
        s = section(mesh, float(z))
        if s.is_empty:
            continue
        shapely.prepare(s)
        occ[:, :, k] = shapely.contains_xy(s, X, Y)
    return occ, lo + pitch / 2


def _stub_cells(o: np.ndarray, pitch: float) -> np.ndarray:
    """Cells of short pieces along the last axis that a gap open to the air cuts from the rest of their line."""
    closed = np.zeros_like(o)        # solid somewhere before and after the cell along one cross axis: a hole, not a cut
    for c in (0, 1):
        fwd = np.maximum.accumulate(o, axis=c)
        bwd = np.flip(np.maximum.accumulate(np.flip(o, c), axis=c), c)
        closed |= fwd & bwd
    n = o.shape[-1]
    flat, cl = o.reshape(-1, n), closed.reshape(-1, n)
    lines = len(flat)
    st = flat & ~np.concatenate([np.zeros((lines, 1), bool), flat[:, :-1]], 1)
    cs = np.cumsum(st, 1)                                       # run k's cells, and the gap after it, carry k
    count = cs[:, -1]
    first = np.argmax(flat, 1)
    last = n - 1 - np.argmax(flat[:, ::-1], 1)
    k1 = count.max() + 2
    g = np.arange(lines)[:, None] * k1 + cs                     # a global id per run and per gap
    run_len = np.bincount(g[flat], minlength=lines * k1) * pitch
    idx = np.arange(n)[None, :]
    inside = ~flat & (idx > first[:, None]) & (idx < last[:, None])
    gap_cells = np.bincount(g[inside], minlength=lines * k1)
    gap_open = np.bincount(g[inside], (~cl[inside]).astype(float), minlength=lines * k1) >= 0.5 * np.maximum(gap_cells, 1)
    gap_open &= (gap_cells > 0)
    gap_len = gap_cells * pitch
    span = np.repeat(((last - first + 1) * pitch)[:, None], k1, 1).ravel()
    many = np.repeat((count >= 2)[:, None], k1, 1).ravel()
    # a cut leaves a notch no wider than twice what it leaves; pieces further apart are features of their own
    after = gap_open & (gap_len <= 2 * run_len)
    before = np.concatenate([[False], gap_open[:-1]]) & (np.concatenate([[0], gap_len[:-1]]) <= 2 * run_len)   # gap k-1 ends at run k
    short = (run_len > WALL) & ((run_len < STUB) | ((run_len < span / 3) & (run_len < 2 * STUB))) & many & (after | before)
    return (flat & short[g]).reshape(o.shape)


def _runs(line: np.ndarray):
    d = np.diff(np.concatenate([[0], line.astype(np.int8), [0]]))
    return np.flatnonzero(d == 1), np.flatnonzero(d == -1)


def _same_profile(o: np.ndarray, sl, cells: np.ndarray) -> float:
    """How alike the run's section is at the stub and at the rest of its run: IoU over a window round the stub."""
    grow = max(sl[i].stop - sl[i].start for i in (0, 1))
    win = tuple(slice(max(sl[i].start - grow, 0), sl[i].stop + grow) for i in (0, 1))
    mid = (sl[2].start + sl[2].stop) // 2
    foot = cells.any(2)
    run = o[sl[0], sl[1], :][foot].any(0)
    run[sl[2]] = False
    if not run.any():
        return 0.0
    s, e = _runs(run)
    i = np.argmax(e - s)                       # the middle of the longest other piece of the run
    a, b = o[win[0], win[1], mid], o[win[0], win[1], (s[i] + e[i]) // 2]
    return float((a & b).sum() / max((a | b).sum(), 1))


def _void_beside(o: np.ndarray, sl, cells: np.ndarray) -> bool:
    """Whether every gap beside the stub, on its middle line, is wider than NOTCH times the stub: a slot or a clearance
    drawn on purpose, with whole pieces either side, not a cut that left a scrap."""
    c = np.argwhere(cells).mean(0).round().astype(int) + [sl[0].start, sl[1].start, sl[2].start]
    s, e = _runs(o[c[0], c[1], :])
    i = np.flatnonzero((s <= c[2]) & (e > c[2]))
    if not len(i):
        return False
    i = int(i[0])
    gaps = ([s[i] - e[i - 1]] if i > 0 else []) + ([s[i + 1] - e[i]] if i + 1 < len(s) else [])
    return bool(gaps) and min(gaps) > NOTCH * (e[i] - s[i])


def stubs(mesh, pitch: float | None = None) -> list[dict]:
    from scipy import ndimage

    size = mesh.extents
    pitch = pitch or float(np.clip(size.max() / 160, 0.2, 1.0))
    occ, org = _grid(mesh, pitch)
    found = []
    for ax in range(3):
        o = np.moveaxis(occ, ax, -1)                 # the run along the last axis
        others = [a for a in range(3) if a != ax]
        stub = _stub_cells(o, pitch)
        lab, n = ndimage.label(stub)
        for k, sl in enumerate(ndimage.find_objects(lab), start=1):
            cells = lab[sl] == k
            vol = cells.sum() * pitch ** 3
            if vol < MIN_STUB_VOL:
                continue
            cross = [(sl[i].stop - sl[i].start) * pitch for i in (0, 1)]
            if min(cross) < 2 * pitch:
                continue
            length = (sl[2].stop - sl[2].start) * pitch
            idx = np.argwhere(cells).mean(0) + [sl[0].start, sl[1].start, sl[2].start]
            full = np.zeros(3)
            full[others[0]], full[others[1]], full[ax] = idx
            spot = org + full * pitch
            run = o[sl[0], sl[1], :].any((0, 1))
            parent = (np.flatnonzero(run)[-1] - np.flatnonzero(run)[0] + 1) * pitch
            if parent < RUN * max(cross):       # a wall seen through its thickness, not a run cut short
                continue
            if _same_profile(o, sl, cells) < SAME:   # pieces of different features on one line, not one run cut up
                continue
            if _void_beside(o, sl, cells):      # the finer cut of _stub_cells's 2x notch bound: only a gap under NOTCH fires
                continue
            found.append({"spot": spot, "size": float(vol), "axis": "xyz"[ax], "length": float(length), "parent": float(parent),
                          "box": (sl, ax)})
    # one stub seen along two axes: keep the first
    out = []
    for f in sorted(found, key=lambda f: -f["size"]):
        if any(np.linalg.norm(f["spot"] - g["spot"]) < 2.0 for g in out):
            continue
        out.append(f)
    for f in out:
        f["text"] = (f"a stub {f['length']:.1f} mm long along {f['axis']}, cut from a {f['parent']:.0f} mm run, "
                     f"{f['size']:.0f} mm3, at {_xyz(f['spot'])}")
    return out


# ---- the warning ---------------------------------------------------------------------------------------------

FAMILIES = (("stub", "stubs"), ("mixed", "mixed edge breaks"), ("clash", "clashing curves"), ("step", "micro-steps"))


def debris(mesh) -> dict[str, list[dict]]:
    """Every finding on one body, by family, largest first."""
    P = _Patches(mesh)
    curves = P.curves()
    found = {"stub": stubs(mesh), "mixed": mixed_breaks(P, curves), "clash": clashes(P, curves), "step": micro_steps(P)}
    return {k: sorted(v, key=lambda f: -f["size"]) for k, v in found.items()}


def _names(stl: Path, n: int) -> list[str]:
    from .scad import body_names, part_names

    stl = Path(stl)
    stem = re.sub(rf"^{re.escape(stl.parent.parent.name.removeprefix('demo-'))}_", "", stl.stem)
    scad = stl.parent.parent / ("model.scad" if stem == "scad" else f"part-{stem}.scad")
    declared = part_names(scad) if scad.exists() else []
    return body_names(declared, n, stl.stem)[0]


def warnings(stl: Path | str, names: list[str] | None = None) -> list[str]:
    import trimesh

    mesh = trimesh.load(stl, force="mesh")
    if not hasattr(mesh, "face_normals") or len(mesh.faces) == 0:
        return []
    bodies = sorted(mesh.split(only_watertight=False), key=lambda b: (round(b.bounds[0][1], 1), round(b.bounds[0][0], 1)))
    names = names or _names(Path(stl), len(bodies))
    per = {k: [] for k, _ in FAMILIES}
    for name, body in zip(names, bodies):
        if len(body.faces) < 4:
            continue
        for k, items in debris(body).items():
            per[k] += [(f["size"], f"{name}: {f['text']}") for f in items]
    lines = []
    for k, label in FAMILIES:
        items = [t for _, t in sorted(per[k], key=lambda s: -s[0])]
        lines += [f"revision debris, {label[:-1] if k != 'mixed' else 'mixed edge break'}: {t}" for t in items[:3]]
        if len(items) > 3:
            lines.append(f"and {len(items) - 3} more {label}")
    return lines
