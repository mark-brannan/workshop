"""A rotatable 3D view of a project's parts in one self-contained HTML file (three.js from a CDN).

``shop build`` writes ``out/<slug>_3d.html`` for every model: its printed bodies as they lie on the
plate, one row each, shown and see-through toggles, named by the ``// parts:`` line. A project whose
parts mate shows them assembled instead, from its ``assembly.py``, a few lines:

    from shop.viewer import Body, scad_body, write_viewer
    write_viewer(HERE / "out" / "k2-nozzle-wiper_3d.html", "wiper on the chute stand-in", [
        scad_body("wiper", HERE / "model.scad", ['part="assembly"', "with_corbels=false"], "#b9a8e0"),
        scad_body("chute stand-in", HERE / "model.scad", ['part="chute"'], "#7d858f"),
    ], views={"datum corner": ((-2, -2, 0), (-35, -30, 28))})

When ``assembly.py`` has written the file, the build leaves it alone. The file is generated, never
committed (``.gitignore``): it is redrawn on every build and runs to hundreds of kB.
"""

from __future__ import annotations

import base64
import json
import os
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import quote

import numpy as np

TEMPLATE = Path(__file__).with_name("viewer.html")
PALETTE = ["#b9a8e0", "#7fb7a4", "#e0b37a", "#8fb3e0", "#d98c8c", "#c9c97a"]
STANDIN = "#7d858f"


@dataclass
class Body:
    name: str
    mesh: object                 # anything with .vertices and .faces (a trimesh.Trimesh)
    color: str = ""
    ghost: bool = True           # start see-through (ticked); an assembly preview opens transparent
    hidden: bool = False         # start unticked in "shown"
    extra: dict = field(default_factory=dict)


def scad_body(name: str, scad: Path, defines: list[str] = (), color: str = "", ghost: bool = True) -> Body:
    """One body exported from ``scad`` with ``-D`` defines, e.g. ``['part="chute"']``."""
    import trimesh

    from .scad import OpenSCAD

    with tempfile.TemporaryDirectory() as d:
        stl = Path(d) / "body.stl"
        OpenSCAD().run(Path(scad), stl, *[a for x in defines for a in ("-D", x)])
        return Body(name, trimesh.load(stl, force="mesh"), color, ghost)


def _pack(mesh) -> dict:
    v = np.ascontiguousarray(mesh.vertices, dtype="<f4")
    f = np.ascontiguousarray(mesh.faces, dtype="<u4")
    return {"v": base64.b64encode(v.tobytes()).decode(), "f": base64.b64encode(f.tobytes()).decode()}


def write_viewer(out: Path, title: str, bodies: list[Body], *, note: str = "", views: dict | None = None,
                 start: str = "") -> Path:
    """Write the viewer. ``views``: button name -> (target xyz, camera xyz); a "whole" view is always added.
    ``start``: the view it opens on (default "whole")."""
    data = {"bodies": [{"name": b.name, "color": b.color or PALETTE[i % len(PALETTE)], "ghost": b.ghost, "hidden": b.hidden, **_pack(b.mesh)}
                       for i, b in enumerate(bodies)],
            "views": {k: [list(t), list(p)] for k, (t, p) in (views or {}).items()}, "start": start, "note": note}
    html = TEMPLATE.read_text().replace("__TITLE__", title).replace("__NOTE__", note).replace("__DATA__", json.dumps(data))
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html)
    return out


def browser_url(path: Path) -> str:
    """The address a desktop browser opens ``path`` at; from WSL, the form a Windows browser reaches."""
    p = Path(path).resolve()
    distro = os.environ.get("WSL_DISTRO_NAME")
    return f"file://wsl.localhost/{distro}{quote(p.as_posix())}" if distro else p.as_uri()


def plate_viewer(stl: Path, scad: Path | None, out: Path, title: str) -> Path:
    """The default: the bodies of a built STL as printed, named from the ``// parts:`` line."""
    from .scad import body_names, part_names, split_bodies

    parts = split_bodies(stl)
    names, _ = body_names(part_names(scad) if scad else [], len(parts), stl.stem)
    return write_viewer(out, title, [Body(n, p, ghost=False) for n, p in zip(names, parts)], note="as printed, on the plate")
