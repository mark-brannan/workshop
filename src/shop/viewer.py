"""A rotatable 3D view of a project's parts in one self-contained HTML file (three.js from a CDN).

``shop build`` writes ``out/<slug>_3d.html`` for every model: its printed bodies as they lie on the
plate, one row each, shown and see-through toggles (every part opens see-through), named by the ``// parts:`` line. A project whose
parts mate shows them assembled instead, from its ``assembly.py``, a few lines:

    from shop.viewer import Body, scad_body, write_viewer
    write_viewer(HERE / "out" / "k2-nozzle-wiper_3d.html", "wiper on the chute stand-in", [
        scad_body("wiper", HERE / "model.scad", ['part="assembly"', "with_corbels=false"], "#b9a8e0"),
        scad_body("chute stand-in", HERE / "model.scad", ['part="chute"'], "#7d858f"),
    ], views={"datum corner": ((-2, -2, 0), (-35, -30, 28))})

Alternatives (two depths, two joints, a design drawn beside today's) go one per tab, each a ``Scene``
at its own origin with its own views, never side by side in one scene:

    write_viewer(out, "k2-rear-exhaust", scenes=[Scene("56 deep", [shell, door, panel]),
                                                 Scene("29 deep, brackets", [thin, thin_door, panel])])

A body that moves takes the joint ``shop.travel`` checks it on, and gets a slider through that range:

    Body("flap", flap, joint=Hinge((12, 0, 30), (0, 1, 0), 0, 95))

When ``assembly.py`` has written the file, the build leaves it alone. The file is generated, never
committed (``.gitignore``): it is redrawn on every build and runs to hundreds of kB.
"""

from __future__ import annotations

import base64
import json
import os
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import quote

import numpy as np

TEMPLATE = Path(__file__).with_name("viewer.html")
SCRIPT = Path(__file__).with_name("viewer.js")
PALETTE = ["#b9a8e0", "#7fb7a4", "#e0b37a", "#8fb3e0", "#d98c8c", "#c9c97a"]
STANDIN = "#7d858f"


@dataclass
class Body:
    name: str
    mesh: object                 # anything with .vertices and .faces (a trimesh.Trimesh)
    color: str = ""
    ghost: bool = True           # start see-through (ticked): every part, every view. False only where the owner asked
                                 # for that part opaque, marked on its line `# opaque: owner, <date>` (tests/test_viewer.py)
    hidden: bool = False         # start unticked in "shown"
    joint: object = None         # a shop.travel Hinge or Slide: a slider moves the body through its range; the mesh is drawn seated, at 0
    extra: dict = field(default_factory=dict)


@dataclass
class Scene:
    """One tab: a design (or one alternative of it) with the stand-ins it is seen against."""
    name: str
    bodies: list[Body]
    views: dict | None = None    # button name -> (target xyz, camera xyz); a "whole" view is always added
    note: str = ""
    start: str = ""              # the view the page opens on when this is the first tab (default "whole")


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


def _joint(j) -> dict:
    """What viewer.js needs to move a body: {"joint": ...}, or nothing for a body that stays put."""
    if j is None:
        return {}
    turns = hasattr(j, "axis")
    return {"joint": {"name": j.name, "unit": j.unit, "lo": j.lo, "hi": j.hi, "turns": turns,
                      "along": list(j.axis if turns else j.direction), "point": list(j.point) if turns else [0, 0, 0]}}


def write_viewer(out: Path, title: str, bodies: list[Body] | None = None, *, note: str = "",
                 views: dict | None = None, start: str = "", scenes: list[Scene] | None = None) -> Path:
    """Write the viewer: ``bodies`` (with ``note``, ``views``, ``start``) for one scene, or ``scenes``, one tab
    each. A mesh shared between tabs (a stand-in) is stored once."""
    if (bodies is None) == (scenes is None):
        raise TypeError("write_viewer takes bodies or scenes, not both")
    scenes = scenes if scenes is not None else [Scene(title, bodies, views, note, start)]
    meshes, index = [], {}

    def mesh(m) -> int:
        if id(m) not in index:
            index[id(m)] = len(meshes)
            meshes.append(_pack(m))
        return index[id(m)]

    data = {"meshes": meshes, "scenes": [
        {"name": S.name, "note": S.note, "start": S.start,
         "views": {k: [list(t), list(p)] for k, (t, p) in (S.views or {}).items()},
         "bodies": [{"name": b.name, "color": b.color or PALETTE[i % len(PALETTE)], "ghost": b.ghost, "hidden": b.hidden,
                     "mesh": mesh(b.mesh), **_joint(b.joint)} for i, b in enumerate(S.bodies)]}
        for S in scenes]}
    html = (TEMPLATE.read_text().replace("__TITLE__", title).replace("__VIEWER_JS__", SCRIPT.read_text())
            .replace("__DATA__", json.dumps(data)))
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html)
    return out


def browser_url(path: Path) -> str:
    """The address a desktop browser opens ``path`` at, as a link the chat makes clickable.

    A project's ``out/`` file is served at ``http://localhost`` (``shop.serve``, started here when it is
    not running). Anything else, or a server that will not start, gets the ``file://`` form; from WSL,
    the form a Windows browser reaches, which opens when pasted but is not clickable in the chat.
    """
    from . import serve

    p = Path(path).resolve()
    if serve.servable(p):
        try:
            serve.ensure()
            return serve.url(p)
        except (RuntimeError, OSError) as e:
            print(f"warning: no clickable link: {e}", file=sys.stderr)
    distro = os.environ.get("WSL_DISTRO_NAME")
    return f"file://wsl.localhost/{distro}{quote(p.as_posix())}" if distro else p.as_uri()


def plate_viewer(stl: Path, scad: Path | None, out: Path, title: str) -> Path:
    """The default: the bodies of a built STL as printed, named from the ``// parts:`` line."""
    from .scad import body_names, part_names, split_bodies

    parts = split_bodies(stl)
    names, _ = body_names(part_names(scad) if scad else [], len(parts), stl.stem)
    return write_viewer(out, title, [Body(n, p) for n, p in zip(names, parts)], note="as printed, on the plate")
