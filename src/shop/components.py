"""A project's ``assembly.scad`` rendered one component at a time, for its ``assembly.py``.

``parts`` maps a component's name to (colour, opacity, exploded dz), in assembly order.
"""

from __future__ import annotations

from pathlib import Path

import pyvista as pv

from .render import VIEWS, _look
from .scad import OpenSCAD


def build(scad: Path, names, tmp: Path, *defines: str) -> dict[str, pv.PolyData]:
    """One openscad run per name, ``show="<name>"`` and each ``name=value`` of ``defines`` set."""
    osc = OpenSCAD()
    meshes = {}
    for name in names:
        stl = tmp / f"{name}.stl"
        osc.run(scad, stl, *[a for kv in (f'show="{name}"', *defines) for a in ("-D", kv)])
        meshes[name] = pv.read(str(stl))
    osc.cleanup()
    return meshes


def clash_volume(meshes) -> tuple[float, tuple]:
    """Overlap volume in mm3 over every pair of components (the 1 mm3 marker removed) and where it is."""
    pts = meshes["clash"].points
    pts = pts[pts[:, 0] < 150]
    vol = meshes["clash"].volume - 1.0
    where = tuple(round(float(v), 1) for v in (*pts.min(0), *pts.max(0))) if len(pts) else ()
    return (0.0 if abs(vol) < 1e-3 else vol), where


def scene(p, parts, meshes, names, explode=False):
    for n in names:
        if n not in meshes:
            continue
        colour, alpha, dz = parts[n]
        m = meshes[n].translate((0, 0, dz), inplace=False) if explode else meshes[n]
        p.add_mesh(m, color=colour, opacity=alpha, smooth_shading=False)


def shot(path, parts, meshes, panels, size=700):
    """One row of panels, each (label, names, explode, camera): "iso" or a pyvista camera position."""
    p = pv.Plotter(off_screen=True, shape=(1, len(panels)), window_size=(size * len(panels), size), border=True)
    for i, (label, names, explode, cam) in enumerate(panels):
        p.subplot(0, i)
        scene(p, parts, meshes, names, explode)
        p.add_text(label, font_size=11)
        if cam == "iso":
            p.view_isometric()
            p.camera.azimuth = 200
        else:
            p.camera_position = cam
            p.enable_parallel_projection()
        p.reset_camera()
    p.screenshot(str(path))
    p.close()
    print(path)


def sheet(path, parts, meshes, names, explode=False, size=600):
    """The same labelled 3x3 as shop.render: top, bottom, front, back, left, right, three isos."""
    p = pv.Plotter(off_screen=True, shape=(3, 3), window_size=(size * 3, size * 3), border=True)
    for i, (label, (vec, up, ortho)) in enumerate(VIEWS.items()):
        p.subplot(i // 3, i % 3)
        scene(p, parts, meshes, names, explode)
        p.add_text(label, font_size=12)
        _look(p, vec, up, ortho)
    p.screenshot(str(path))
    p.close()
    print(path)
