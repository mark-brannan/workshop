"""Two shallower shells side by side, outlets standing proud as on 1503481, each cut beside 1503481's own stack.

    uv run python projects/k2-rear-exhaust/depths.py <folder holding 1503481's 3MFs>

1503481 (Printables, CC BY-NC-SA) is not kept in this public repo: download it and point this at the folder.
Writes out/shell-depths.png (renders and sections) and out/shell-depths_3d.html (both shells and 1503481, as mounted).
The depths are the two 1503481 sets by its chute: its body (29) and its falling chute (46 inside, plus our 2.4 face).
"""

import sys
import tempfile
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET  # our own downloaded 3MFs, read once

import matplotlib
import numpy as np
import trimesh

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from PIL import Image  # noqa: E402
from shop.scad import OpenSCAD  # noqa: E402
from shop.viewer import STANDIN, Body, write_viewer  # noqa: E402

HERE = Path(__file__).parent
DEPTHS = [(29, "29: as 1503481's body"), (48.4, "48.4: 1503481's falling chute (46) plus the face")]
OLD = ["exhaust-main-body", "chute-cover", "exhaust-lh-duct", "exhaust-rh-duct"]
SEAL = 2.0          # 1503481's seal face is its z -2; ours is the panel, z 0
BG, INK, SAND, OLDC = "#1d1f21", "#f2f2f2", "#d9c08a", "#7fd1c7"
TURN = trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0])
TURN_BACK = np.linalg.inv(TURN)
CUTS = [(40.5, "through the chute, x 40.5"), (-105, "through the left port, x -105")]


def load_3mf(path):
    """Every mesh in a 3MF, in its own coordinates: a plain reader, no lxml."""
    out = []
    z = zipfile.ZipFile(path)
    for n in z.namelist():
        if n.endswith(".model"):
            for m in ET.fromstring(z.read(n)).iter():
                if m.tag.endswith("}mesh"):
                    v = [[float(a.get(k)) for k in "xyz"] for a in m.iter() if a.tag.endswith("}vertex")]
                    f = [[int(a.get(k)) for k in ("v1", "v2", "v3")] for a in m.iter() if a.tag.endswith("}triangle")]
                    out.append(trimesh.Trimesh(np.array(v), np.array(f), process=False))
    return trimesh.util.concatenate(out)


def build(osc, tmp, d, part):
    stl = Path(tmp) / f"{part}-{d}.stl"
    osc.run(HERE / "model.scad", stl, "-D", f"D={d}", "-D", 'outlets="proud"', "-D", "posts_on=false", "-D", f'part="{part}"')
    m = trimesh.load(stl, force="mesh")
    m.apply_transform(TURN_BACK)   # the mounted part is the model turned 90 about x; turn it back
    return m


def render(osc, tmp, d):
    png = Path(tmp) / f"r{d}.png"
    osc.run(HERE / "model.scad", png, "--render", "--imgsize=1000,620", "--colorscheme=Tomorrow Night", "--viewall",
            "--camera=260,-480,260,0,-40,10", "-D", f"D={d}", "-D", 'outlets="proud"', "-D", "posts_on=false",
            "-D", 'part="mounted"')
    return Image.open(png).convert("RGB")


def outline(ax, mesh, x, color, lw, ls="-"):
    s = mesh.section(plane_origin=[x, 0, 0], plane_normal=[1, 0, 0])
    if s is None:
        return
    for e in s.entities:
        v = s.vertices[e.points]
        ax.plot(v[:, 2], v[:, 1], color=color, lw=lw, ls=ls)


def main(src: Path):
    osc = OpenSCAD()
    old = {n: load_3mf(src / f"{n}.3mf") for n in OLD}
    for m in old.values():
        m.apply_translation([0, 0, SEAL])
    with tempfile.TemporaryDirectory() as tmp:
        shells = {d: build(osc, tmp, d, "shell_mounted") for d, _ in DEPTHS}
        doors = {d: build(osc, tmp, d, "door_mounted") for d, _ in DEPTHS}
        pics = {d: render(osc, tmp, d) for d, _ in DEPTHS}
    plt.rcParams.update({"text.color": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
                         "axes.edgecolor": "#555", "font.size": 11})
    fig = plt.figure(figsize=(20, 22), facecolor=BG)
    for c, (d, label) in enumerate(DEPTHS):
        ax = fig.add_axes([0.02 + 0.5 * c, 0.66, 0.46, 0.3])
        ax.imshow(pics[d])
        ax.axis("off")
        ax.set_title(f"Shell {label}\nas mounted, seen from behind and above; posts left off", color=INK, fontsize=14)
        for r, (x, cut) in enumerate(CUTS):
            ax = fig.add_axes([0.05 + 0.5 * c, 0.35 - 0.31 * r, 0.42, 0.27], facecolor=BG)
            for m in old.values():
                outline(ax, m, x, OLDC, 1.4, "--")
            outline(ax, shells[d], x, SAND, 2.0)
            outline(ax, doors[d], x, "#e08a8a", 1.4)
            ax.axvline(0, color="#888", lw=3)
            ax.set_title(f"{cut}: gold ours, teal dashed 1503481 (body, chute cover, ducts); grey line the panel",
                         color=INK, fontsize=11)
            ax.set_xlim(-5, 110)
            ax.set_ylim(-90, 92)
            ax.set_aspect("equal")
            ax.grid(alpha=0.2)
            ax.set_xlabel("out from the panel, mm")
            ax.set_ylabel("up, mm")
    out = HERE / "out" / "shell-depths.png"
    fig.savefig(out, dpi=70, facecolor=BG)
    bodies = []
    for i, (d, label) in enumerate(DEPTHS):
        b = Body(f"shell {label}", shells[d].copy().apply_transform(TURN), SAND, ghost=False)
        b.hidden = i > 0
        bodies += [b, Body(f"door, shell {d}", doors[d].copy().apply_transform(TURN), "#7fd1c7", ghost=False)]
        bodies[-1].hidden = i > 0
    bodies += [Body(f"1503481 {n} (old, not printed)", m.copy().apply_transform(TURN), STANDIN, ghost=True) for n, m in old.items()]
    html = write_viewer(HERE / "out" / "shell-depths_3d.html", "k2-rear-exhaust: two depths against 1503481", bodies,
                        note="tick one shell at a time; 1503481 see-through, never printed")
    print(f"   {out}\n   {html}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
