"""One build plate from many parts: ``shop plate plates/<name>.plate``.

A ``.plate`` file lists STL paths (repo-relative, one per line, ``#`` comments). Each part keeps its
print orientation, may turn 90° about Z, and is shelf-packed onto the K2 Plus bed. Writes
``plates/out/<name>.3mf`` (one object per body, named from its model's ``// parts:`` line, so the
slicer and the printer's EXCLUDE_OBJECT can move or drop each one), a merged ``.stl`` and PNGs. A
listed STL is one model: its bodies move together and keep their places relative to each other. ``shop build`` of a part's project rebuilds every plate that lists it; a plate whose parts have not changed is left alone, slicer settings and all.

A line may end ``at X Y``: the part's footprint centre, mm from the bed centre, print orientation kept
(no turn). Then every line needs one and nothing is packed; the same STL may be listed more than once.
"""

from __future__ import annotations

import sys
import zipfile
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path

import numpy as np
import trimesh

from . import slicer3mf
from .build import ROOT

BED = (350.0, 350.0, 350.0)  # K2 Plus
MARGIN = 5.0  # bed edge to part
GAP = 8.0  # part to part


@dataclass
class Placed:
    name: str
    mesh: trimesh.Trimesh  # moved into bed coordinates


def read_plate(path: Path) -> list[tuple[Path, tuple[float, float] | None]]:
    lines = (ln.split("#", 1)[0].split() for ln in path.read_text().splitlines())
    return [(ROOT / ln[0], (float(ln[2]), float(ln[3])) if len(ln) == 4 and ln[1] == "at" else None) for ln in lines if ln]


def place(parts: list[tuple[str, trimesh.Trimesh, tuple[float, float]]], bed=BED, margin=MARGIN) -> list[Placed]:
    """Put each part's footprint centre at its (x, y) from the bed centre; raises ValueError off the bed."""
    placed = []
    for name, m, (x, y) in parts:
        m = m.copy()
        c = m.bounds.mean(axis=0)
        m.apply_translation((bed[0] / 2 + x - c[0], bed[1] / 2 + y - c[1], -m.bounds[0][2]))
        lo, hi = m.bounds
        if lo[0] < margin or lo[1] < margin or hi[0] > bed[0] - margin or hi[1] > bed[1] - margin:
            raise ValueError(f"{name}: off the bed at ({x:g}, {y:g})")
        placed.append(Placed(name, m))
    return placed


def pack(parts: list[tuple[str, trimesh.Trimesh]], bed=BED, margin=MARGIN, gap=GAP) -> list[Placed]:
    """Shelf-pack footprints, deepest first. Raises ValueError if a part won't fit."""
    prepped = []
    for name, m in parts:
        m = m.copy()
        ex = m.extents
        if ex[1] > ex[0]:  # long side along X
            m.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, (0, 0, 1)))
        m.apply_translation(-m.bounds[0])
        if m.extents[2] > bed[2]:
            raise ValueError(f"{name}: {m.extents[2]:.0f} mm tall, bed height {bed[2]:.0f}")
        prepped.append((name, m))
    prepped.sort(key=lambda nm: -nm[1].extents[1])

    placed, x, y, shelf = [], margin, margin, 0.0
    for name, m in prepped:
        w, d = m.extents[:2]
        if w > bed[0] - 2 * margin:
            raise ValueError(f"{name}: {w:.0f} mm wide, bed {bed[0]:.0f}")
        if x + w > bed[0] - margin:  # next shelf
            x, y, shelf = margin, y + shelf + gap, 0.0
        if y + d > bed[1] - margin:
            raise ValueError(f"{name}: plate full at y {y:.0f} mm; split the plate")
        m.apply_translation((x, y, 0))
        placed.append(Placed(name, m))
        x, shelf = x + w + gap, max(shelf, d)
    return placed


FLOAT = 0.05  # mm: a body whose bottom is this far above the lowest body's does not start on the bed


def riders(placed: list[Placed]) -> dict[int, int]:
    """Bodies that start above the bed and rest on another (a breakaway fin standing on the part): index -> host index.

    Orca refuses an object whose first layer is empty, so such a body rides in its host's object as a second part,
    still a mesh of its own: the slicer unions the two only where they touch, as two objects would.
    The host is the largest body on the bed whose box meets the rider's, and larger than the rider. Only a model that stands on z 0, as a print
    pose does, has a bed to judge by; any other is left one object per body.
    """
    if not placed:
        return {}
    z0 = min(float(p.mesh.bounds[0][2]) for p in placed)
    if abs(z0) > 1e-3:
        return {}
    on_bed = [i for i, p in enumerate(placed) if p.mesh.bounds[0][2] <= z0 + FLOAT]
    out = {}
    for i, p in enumerate(placed):
        if i in on_bed:
            continue
        lo, hi = p.mesh.bounds[0] - 0.1, p.mesh.bounds[1] + 0.1
        meets = [j for j in on_bed if (placed[j].mesh.bounds[0] <= hi).all() and (placed[j].mesh.bounds[1] >= lo).all()]
        host = max(meets, key=lambda j: placed[j].mesh.volume) if meets else None
        if host is not None and placed[host].mesh.volume > p.mesh.volume:   # a support rides on its part, not a part on its fin
            out[i] = host
    return out


def write_3mf(placed: list[Placed], path: Path, on_bed: bool = False) -> None:
    """One object per body, named; a body resting on another rides in its object as a part (``riders``).

    ``on_bed``: the meshes sit in bed coordinates, so each item says so and ``shop slice`` keeps it there."""
    def mesh(p: Placed) -> str:
        v = "".join(f'<vertex x="{a:.4f}" y="{b:.4f}" z="{c:.4f}"/>' for a, b, c in p.mesh.vertices)
        t = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in p.mesh.faces)
        return f"<mesh><vertices>{v}</vertices><triangles>{t}</triangles></mesh>"

    ride = riders(placed)
    objs, items = [], []
    for i, p in enumerate(placed, start=1):
        objs.append(f'<object id="{i}" name="{p.name}" type="model">{mesh(p)}</object>')
    n = len(placed)
    for i, p in enumerate(placed):
        if i in ride:
            continue
        oid = i + 1
        mine = [j for j, h in ride.items() if h == i]
        if mine:  # an assembly: the host's mesh and each rider's, as components, under the host's name
            n += 1
            oid = n
            parts = "".join(f'<component objectid="{k + 1}"/>' for k in [i] + mine)
            objs.append(f'<object id="{oid}" name="{p.name}" type="model"><components>{parts}</components></object>')
        items.append(f'<item objectid="{oid}"' + (' transform="1 0 0 0 1 0 0 0 1 0 0 0"' if on_bed else "") + "/>")
    model = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" '
             'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
             f'<resources>{"".join(objs)}</resources><build>{"".join(items)}</build></model>')
    types = ('<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/'
             'content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
             '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
    rels = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/'
            'relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" '
            'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", types)
        z.writestr("_rels/.rels", rels)
        z.writestr("3D/3dmodel.model", model)


def scad_for(stl: Path) -> Path:
    """The model an ``out/<slug>_<stem>.stl`` was built from (``shop build``'s naming)."""
    proj = stl.parent.parent
    stem = stl.stem.removeprefix(proj.name.removeprefix("demo-") + "_")
    return proj / ("model.scad" if stem == "scad" else f"part-{stem}.scad")


def named_bodies(stl: Path) -> list[tuple[str, trimesh.Trimesh]]:
    """The STL's bodies with the names ``shop build`` gives them in its own 3MF."""
    from .scad import body_names, part_names, split_bodies

    bodies = split_bodies(stl)
    scad = scad_for(stl)
    names, warning = body_names(part_names(scad) if scad.exists() else [], len(bodies), stl.stem.removesuffix("_scad"))
    if warning:
        print(f"   WARNING {stl.name}: {warning}")
    return list(zip(names, bodies))


def lay_out(entries: list[tuple[Path, tuple[float, float] | None]]) -> list[Placed]:
    """Place each listed model whole (packed, or at its ``at X Y``), then one Placed per body."""
    models = {p: named_bodies(p) for p, _ in entries}
    groups = [(f"{p.stem}-{i}" if sum(q == p for q, _ in entries) > 1 else p.stem, p, at) for i, (p, at) in enumerate(entries, 1)]
    whole = [(label, trimesh.util.concatenate([b for _, b in models[p]])) for label, p, _ in groups]
    if entries and all(at for _, at in entries):
        placed = place([(label, m, at) for (label, m), (_, _, at) in zip(whole, groups)])
    elif any(at for _, at in entries):
        raise ValueError("give every part an `at X Y`, or none")
    else:
        placed = pack(whole)
    seen: dict[str, int] = {}
    bodies = []
    stl_of = {label: p for label, p, _ in groups}
    for g in placed:  # pack and place move a copy whole, so its faces keep the order concatenate gave them
        start = 0
        for name, b in models[stl_of[g.name]]:
            n = len(b.faces)
            m = g.mesh.submesh([np.arange(start, start + n)], append=True)
            start += n
            seen[name] = seen.get(name, 0) + 1
            bodies.append(Placed(name if seen[name] == 1 else f"{name}-{seen[name]}", m))
        assert start == len(g.mesh.faces), f"{g.name}: faces reordered while placing"
    return bodies


SAME = 0.005  # mm: well over what rounding and a new triangulation move a surface (under 0.0005), a tenth of the finest fit step (0.05)


def same_solid(a: trimesh.Trimesh, b: trimesh.Trimesh, tol: float = SAME) -> bool:
    """The two meshes bound the same solid, however each is cut into triangles.

    Bounds, volume and body count first, being cheap; a moved hole can leave all three equal, so then each surface is
    held against the other. Corners alone would miss that hole, its corners lying on the faces it goes through, so
    the middle of every triangle and edge is held too.
    """
    import pyvista as pv

    from .scad import bodies

    if not len(a.faces) or not len(b.faces) or np.abs(a.bounds - b.bounds).max() > tol:
        return False
    if abs(a.volume - b.volume) > tol * max(a.area, b.area) or len(bodies(a)) != len(bodies(b)):
        return False

    def strays(m: trimesh.Trimesh, other: trimesh.Trimesh) -> bool:
        t = m.triangles
        points = np.vstack([m.vertices, t.mean(axis=1), m.vertices[m.edges_unique].mean(axis=1)])
        # zero-area triangles add no surface; a signed distance (vtkImplicitPolyDataDistance) crashes on them
        surface = pv.PolyData.from_regular_faces(other.vertices, other.faces[other.area_faces > 0])
        _, nearest = surface.find_closest_cell(points, return_closest_point=True)
        return not (np.linalg.norm(nearest - points, axis=1) <= tol).all()

    return not strays(a, b) and not strays(b, a)


def unchanged(stl: Path, merged: bytes) -> bool:
    """The plate's STL on disk holds the same solid as the fresh one."""
    old = stl.read_bytes()
    if old == merged:
        return True
    try:
        a, b = (trimesh.load(BytesIO(d), file_type="stl", force="mesh") for d in (old, merged))
    except Exception:   # a truncated or LFS-pointer STL on disk: rebuild, as a byte mismatch always did
        return False
    if not same_solid(a, b):
        return False
    stl.write_bytes(merged)   # so the next build short-circuits on bytes; the 3MF is untouched
    return True


def build(plate: Path) -> Path:
    from .render import render_png

    try:
        placed = lay_out(read_plate(plate))
    except ValueError as e:
        raise SystemExit(f"{plate.name}: {e}") from None
    out = plate.parent / "out"
    out.mkdir(exist_ok=True)
    tmf, stl = out / f"{plate.stem}.3mf", out / f"{plate.stem}.stl"
    merged = trimesh.util.concatenate([p.mesh for p in placed]).export(file_type="stl")
    if tmf.exists() and stl.exists() and unchanged(stl, merged):   # its parts have not changed: slicer settings and all stay
        print(f"{plate.name}: parts unchanged, {tmf.relative_to(ROOT)} kept")
        return tmf
    prior, before = slicer3mf.read_prior(tmf), slicer3mf.read_existing(tmf)
    write_3mf(placed, tmf, on_bed=True)
    if prior is not None:   # a part changed under a sliced plate: the plate follows the part, the slicer project is kept aside
        print(f"   {slicer3mf.archive(prior, tmf)}; a part changed, so the plate is rebuilt without its slicer settings: slice it again")
    else:
        slicer3mf.keep_if_unchanged(before, tmf)
    stl.write_bytes(merged)
    render_png(stl, out / f"{plate.stem}.png")
    vol = sum(p.mesh.volume for p in placed) / 1000
    for p in placed:
        (x0, y0, _), (x1, y1, z1) = p.mesh.bounds
        print(f"{p.name:36s} x {x0:5.0f}-{x1:5.0f}  y {y0:5.0f}-{y1:5.0f}  h {z1:4.0f}")
    print(f"{len(placed)} parts, {vol:.0f} cm³ -> {tmf.relative_to(ROOT)}")
    return tmf


def main(args: list[str]) -> int:
    if not args:
        print("shop plate plates/<name>.plate ...")
        return 2
    for a in args:
        build(Path(a).resolve())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
