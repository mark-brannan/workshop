"""How two printed meshes meet: the shared volume, and how far one travels before it touches the other.

The engine under ``shop.held`` and ``shop.travel``. It runs in-process on manifold3d, the kernel OpenSCAD
itself uses, where ``shop.testing.seated_overlap`` starts one OpenSCAD per question.

``first_contact`` (a straight move) does not march. In a straight move every point of the part keeps its own line, so the
distance to contact is read off the faces: each face looking forward against each fixed face looking back,
over the patch where the two line up. The nearest is the answer, exact to the mesh, and no wall is thin
enough to be stepped past.

``first_touch`` (a turn) does march, since each point then moves its own way. While the part is clear by a gap
it advances by that gap, which cannot reach anything; closer than ``march`` it advances by ``march`` at the
point that moves most. So all it can step past is a part and a wall that together are thinner than ``march``,
0.1 mm unless told otherwise, a quarter of a printed line.
"""

from __future__ import annotations

from dataclasses import dataclass

import manifold3d as m3
import numpy as np

OVERLAP = 0.001   # mm3: less shared volume than this is mesh rounding, as the projects' own fit tests take it
SLIVER = 0.005    # mm: a contact patch narrower than this is mesh rounding, two faces sliding along each other
MARCH = 0.1       # mm of arc at the part's farthest point: the smallest advance of a turn
FLAT = 1.0        # mm2: less than this facing one way is a facet of a round, not a flat
BLOCK = 4000      # face pairs worked at once


@dataclass
class Solid:
    name: str
    body: m3.Manifold
    tri: np.ndarray      # (n, 3, 3) corners
    normal: np.ndarray   # (n, 3) outward, unit
    flat: np.ndarray     # (n,) whether the face belongs to a flat of FLAT mm2 or more, not to a round

    def moved(self, matrix) -> "Solid":
        matrix = np.asarray(matrix, float)
        turn, shift = matrix[:3, :3], matrix[:3, 3]
        return Solid(self.name, self.body.transform(matrix[:3]), self.tri @ turn.T + shift, self.normal @ turn.T, self.flat)

    def shifted(self, by) -> "Solid":
        by = np.asarray(by, float)
        return Solid(self.name, self.body.translate(tuple(by)), self.tri + by, self.normal, self.flat)


def pose_matrix(pose) -> np.ndarray:
    """``pose`` as a 4 x 4 matrix; refused unless it is a move a hand can make: a turn and a shift."""
    if pose is None:
        return np.eye(4)
    m = np.asarray(pose, float)
    if m.shape != (4, 4):
        raise ValueError(f"a pose is a 4 x 4 matrix, not {m.shape}")
    if not np.allclose(m[:3, :3] @ m[:3, :3].T, np.eye(3), atol=1e-6) or np.linalg.det(m[:3, :3]) < 0:
        raise ValueError("a pose is a hand's move, a turn and a shift; this one mirrors or scales")
    return m


def as_solid(name: str, mesh, pose=None) -> Solid:
    """``mesh`` (anything with .vertices and .faces) as a solid; a ValueError naming ``name`` if it is not closed."""
    v, f = np.asarray(mesh.vertices, float), np.asarray(mesh.faces)
    try:
        body = m3.Manifold(m3.Mesh64(vert_properties=v, tri_verts=f.astype(np.uint64)))
    except m3.ManifoldError as e:
        raise ValueError(f"{name} is not a closed solid ({e}): an edge without two faces, or corners not merged") from e
    if body.volume() <= 0:
        raise ValueError(f"{name} is not a closed solid: it is empty or inside out")
    body = body.simplify(1e-4)   # drops the flat faces' extra triangles, not shape
    out = body.to_mesh64()
    tri = np.asarray(out.vert_properties)[:, :3][np.asarray(out.tri_verts).astype(int)]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    size = np.linalg.norm(n, axis=1)
    keep = size > 1e-12
    tri, n, size = tri[keep], n[keep] / size[keep, None], size[keep]
    _, same = np.unique(np.round(n, 3) + 0.0, axis=0, return_inverse=True)
    s = Solid(name, body, tri, n, np.bincount(same.ravel(), size / 2)[same.ravel()] >= FLAT)
    return s if pose is None else s.moved(pose_matrix(pose))


def as_solids(meshes: dict) -> list[Solid]:
    if not meshes:
        raise ValueError("nothing fixed to check against")
    return [as_solid(n, m) for n, m in meshes.items()]


def overlap(a: Solid, b: Solid) -> float:
    """Shared volume, mm3."""
    return max(0.0, (a.body ^ b.body).volume())


@dataclass(frozen=True)
class Contact:
    distance: float                 # mm of travel, 0 when the faces already touch
    body: str
    normals: tuple                  # outward normals of the two faces that meet, the flat ones only
    width: float                    # mm: the narrow side of the patch that meets; moved over by more, it may miss


def _frame(d):
    a = np.eye(3)[np.argmin(np.abs(d))]
    u = np.cross(d, a)
    u /= np.linalg.norm(u)
    return u, np.cross(d, u)


def _cross2(a, b):
    return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]


def _facing(s: Solid, d, uv, sign):
    """The faces of ``s`` that look along ``sign * d``: corners seen down ``d`` (counterclockwise), and their depths, and which
    faces they are."""
    keep = sign * (s.normal @ d) > 1e-7
    tri = s.tri[keep] if sign > 0 else s.tri[keep][:, ::-1]
    p = np.stack([tri @ uv[0], tri @ uv[1]], axis=-1)
    edge = np.roll(p, -1, axis=1) - p
    area2 = _cross2(edge[:, 0], edge[:, 1])
    wide = area2 > SLIVER * np.linalg.norm(edge, axis=2).max(axis=1)   # its height over its longest edge
    return p[wide], (tri @ d)[wide], np.flatnonzero(keep)[wide]


def _depth_plane(p, z):
    """(gradient, offset) of the depth over the view plane, for each face."""
    e1, e2 = p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]
    z1, z2 = z[:, 1] - z[:, 0], z[:, 2] - z[:, 0]
    det = _cross2(e1, e2)
    g = np.stack([(z1 * e2[:, 1] - z2 * e1[:, 1]) / det, (z2 * e1[:, 0] - z1 * e2[:, 0]) / det], axis=-1)
    return g, z[:, 0] - np.einsum("ij,ij->i", g, p[:, 0])


def _patches(p, q):
    """Where triangles p[i] and q[i] overlap: the overlap's corners (k, 15, 2), which of them are real, its width."""
    def inside(pt, t):
        e = np.roll(t, -1, axis=1) - t
        side = _cross2(e[:, None], pt[:, :, None] - t[:, None])
        return (side >= -1e-9 * np.linalg.norm(e, axis=2)[:, None]).all(axis=2)
    ep, eq = np.roll(p, -1, axis=1) - p, np.roll(q, -1, axis=1) - q
    den = _cross2(ep[:, :, None], eq[:, None])
    ok = np.abs(den) > 1e-12
    safe = np.where(ok, den, 1.0)
    gap = q[:, None] - p[:, :, None]
    s, t = _cross2(gap, eq[:, None]) / safe, _cross2(gap, ep[:, :, None]) / safe
    hit = ok & (s >= 0) & (s <= 1) & (t >= 0) & (t <= 1)
    cross = p[:, :, None] + s[..., None] * ep[:, :, None]
    pts = np.concatenate([p, q, cross.reshape(len(p), 9, 2)], axis=1)
    real = np.concatenate([inside(p, q), inside(q, p), hit.reshape(len(p), 9)], axis=1)
    # a convex shape is narrowest square to one of its own edges, and each of those is an edge of p or q
    e = np.concatenate([ep, eq], axis=1)
    e = e / np.linalg.norm(e, axis=2)[..., None]
    off = _cross2(e[:, :, None], pts[:, None])
    wide = np.where(real[:, None], off, -np.inf).max(axis=2) - np.where(real[:, None], off, np.inf).min(axis=2)
    return pts, real, np.where(real.any(axis=1), wide.min(axis=1), 0.0)


def _lined_up(plo, phi, pz, qlo, qhi, qz):
    """Pairs (part face, fixed face) whose boxes line up along the travel with the fixed one not yet passed, nearest first."""
    ia, ib, least = [], [], []
    for at in range(0, len(plo), 1024):
        lo, hi, z = plo[at:at + 1024, None], phi[at:at + 1024, None], pz[at:at + 1024]
        pair = qz.max(axis=1)[None] >= z.min(axis=1)[:, None] - SLIVER
        for k in (0, 1):
            pair &= np.minimum(hi[..., k], qhi[None, :, k]) - np.maximum(lo[..., k], qlo[None, :, k]) > SLIVER
        a, b = np.nonzero(pair)
        ia.append(a + at), ib.append(b), least.append(qz.min(axis=1)[b] - z.max(axis=1)[a])
    ia, ib, least = (np.concatenate(x) if x else np.zeros(0, int) for x in (ia, ib, least))
    order = np.argsort(least)
    return ia[order], ib[order], least[order]


def first_contact(part: Solid, fixed: list[Solid], direction) -> Contact | None:
    """The first fixed body ``part`` meets, moving straight along ``direction``; None when it never meets one."""
    d = np.asarray(direction, float)
    d = d / np.linalg.norm(d)
    uv = _frame(d)
    best = None
    P, PZ, PN = _facing(part, d, uv, +1)
    for body in fixed:
        if best is not None and best.distance <= 0:
            break                                 # touching already: nothing is nearer
        q, qz, qn = _facing(body, d, uv, -1)
        if not len(q) or not len(P):
            continue
        near = _in_view(P, PZ, q, qz, +1)
        p, pz, pn = P[near], PZ[near], PN[near]
        if not len(p):
            continue
        near = _in_view(q, qz, p, pz, -1)
        q, qz, qn = q[near], qz[near], qn[near]
        pg, po = _depth_plane(p, pz)
        qg, qo = _depth_plane(q, qz)
        a, b, least = _lined_up(p.min(axis=1), p.max(axis=1), pz, q.min(axis=1), q.max(axis=1), qz)
        for at in range(0, len(a), BLOCK):
            if best is not None and max(least[at], 0) >= best.distance:
                break                             # every pair left is farther apart than the contact in hand
            ia, ib = a[at:at + BLOCK], b[at:at + BLOCK]
            pts, real, width = _patches(p[ia], q[ib])
            w = width > SLIVER
            if not w.any():
                continue
            ia, ib, pts, real, width = ia[w], ib[w], pts[w], real[w], width[w]
            gap = np.einsum("kij,kj->ki", pts, qg[ib] - pg[ia]) + (qo[ib] - po[ia])[:, None]
            middle = np.where(real, gap, 0).sum(axis=1) / real.sum(axis=1)
            gap = np.where(real, gap, np.inf).min(axis=1)
            gap = np.where(middle >= -SLIVER, np.maximum(gap, 0), np.inf)   # a fixed face behind the part's is passed already
            j = int(np.argmax(np.where(gap <= gap.min() + 1e-6, width, -1)))   # of equals, the widest
            if np.isfinite(gap[j]) and (best is None or gap[j] < best.distance):
                faces = ((body, qn[ib[j]]), (part, pn[ia[j]]))
                best = Contact(float(gap[j]), body.name, tuple(tuple(s.normal[f]) for s, f in faces if s.flat[f]), float(width[j]))
    return best


def _in_view(p, pz, q, qz, ahead):
    """Which faces of ``p`` line up with any part of ``q``'s box, ``q`` lying ahead (+1) or behind (-1)."""
    lo, hi = q.min(axis=(0, 1)), q.max(axis=(0, 1))
    seen = (np.minimum(p.max(axis=1), hi) - np.maximum(p.min(axis=1), lo) > SLIVER).all(axis=1)
    return seen & ((pz.min(axis=1) <= qz.max() + SLIVER) if ahead > 0 else (pz.max(axis=1) >= qz.min() - SLIVER))


def turned(point, axis, degrees: float) -> np.ndarray:
    """The 4 x 4 move that turns by ``degrees``, right-handed, about ``axis`` through ``point``."""
    k = np.asarray(axis, float)
    k = k / np.linalg.norm(k)
    a, p = np.radians(degrees), np.asarray(point, float)
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    m = np.eye(4)
    m[:3, :3] = np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * (K @ K)
    m[:3, 3] = p - m[:3, :3] @ p
    return m


def first_touch(part: Solid, fixed: list[Solid], point, axis, lo: float, hi: float, march: float = MARCH) -> tuple[float, str] | None:
    """(degrees, body): the first fixed body ``part`` meets while it turns from ``lo`` to ``hi``; None when it meets none."""
    k = np.asarray(axis, float) / np.linalg.norm(axis)
    reach = np.linalg.norm(np.cross(part.tri.reshape(-1, 3) - np.asarray(point, float), k), axis=1).max()
    way = 1 if hi >= lo else -1
    best = None

    def hits(body, at):
        return (part.body.transform(turned(point, k, at)[:3]) ^ body.body).volume() > OVERLAP

    for body in fixed:
        end = hi if best is None else best[0]
        at = before = lo
        while not hits(body, at):
            if (end - at) * way <= 1e-9:
                break
            gap = body.body.min_gap(part.body.transform(turned(point, k, at)[:3]), 2.0)
            before, at = at, at + way * np.degrees(max(gap, march) / reach)
            if (at - end) * way > 0:
                at = end
        else:
            while abs(at - before) > 1e-3:
                mid = (at + before) / 2
                before, at = (before, mid) if hits(body, mid) else (mid, at)
            if best is None or (best[0] - at) * way > 1e-3:
                best = (float(at), body.name)
    return best
