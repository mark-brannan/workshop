"""The no-Cartographer mount in four print poses, side by side, each sliced in ASA with Orca's own tree supports.

Writes out/k2-nozzle-cam-mount_poses.png and prints the README's table rows. The supports only show how much each
pose needs holding up; they are not the print's supports. Nothing here is a print file.
Run after `shop build`: uv run python projects/k2-nozzle-cam-mount/pose_views.py
"""

import json
import re
import tempfile
from pathlib import Path

import numpy as np
import pyvista as pv
import trimesh
from shop import footing, ledger, orcaslice, overhang, plate
from shop.render import _add

HERE = Path(__file__).parent
STL = HERE / "out" / "k2-nozzle-cam-mount_scad.stl"
OUT = HERE / "out" / "k2-nozzle-cam-mount_poses.png"
S = 2 ** -0.5
# pose -> the direction in the model's frame that points up from the bed
POSES = {"A  as used": (0, 0, 1), "B  on its side": (1, 0, 0), "C  tube upright": (0, 1, 0), "D  leaned 45": (0, S, S)}
AXIS = np.array([0, 1, 0.0775]) / np.hypot(1, 0.0775)   # the camera tube, model.scad axis_tilt
TALL = np.array([0, 0, 1.0])                            # the board plate's long side
MM3_PER_MM = np.pi / 4 * 1.75**2                        # 1.75 filament
SUPPORT = "#f08020"


def posed(up):
    mesh = trimesh.load(STL)
    turn = trimesh.geometry.align_vectors(up, [0, 0, 1])
    mesh.apply_transform(turn)
    mesh.apply_translation(-mesh.bounds[0])
    return mesh, turn[:3, :3]


def supported_profile(dest):
    s = json.loads((orcaslice.PROFILES / "asa.json").read_text(encoding="utf-8"))
    s["enable_support"], s["support_type"] = "1", "tree(auto)"
    own = s[orcaslice.OVERRIDES]   # Orca puts an unlisted value back to its preset's
    own[0] = ";".join([k for k in own[0].split(";") if k] + ["enable_support", "support_type"])
    dest.write_text(json.dumps(s))
    return dest


def read_gcode(path):
    """Support strokes as (n, 2, 3) in bed coordinates, support grams, and the XY corner of the part's outer walls."""
    pos, kind, strokes, mm, walls, density = np.zeros(3), "", [], 0.0, [], None
    for line in path.open(errors="replace"):
        if line.startswith(";TYPE:"):
            kind = line[6:].strip()
        elif line.startswith("; filament_density = "):
            density = float(line.split("=")[1].split(",")[0])
        elif line.startswith(("G0 ", "G1 ", "G2 ", "G3 ")):
            word = {k: float(v) for k, v in re.findall(r"\b([XYZE])(-?[\d.]+)", line.split(";")[0])}
            new = np.array([word.get(k, pos[i]) for i, k in enumerate("XYZ")])
            if word.get("E", 0) > 0 and ("X" in word or "Y" in word):
                if kind.startswith("Support"):
                    strokes.append((pos, new))
                    mm += word["E"]
                elif kind == "Outer wall":
                    walls += [pos[:2], new[:2]]
            pos = new
    return np.array(strokes), mm * MM3_PER_MM * density / 1000, np.min(walls, axis=0)


def main():
    p = pv.Plotter(off_screen=True, shape=(2, 2), window_size=(1800, 1500), border=True, lighting="none")
    print("| Pose | Height | Bed contact, mm² | Longest flat overhang | Support | Total | Time | Layers to tube / plate |")
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        profile = supported_profile(tmp / "asa-tree.json")
        for i, (name, up) in enumerate(POSES.items()):
            mesh, turn = posed(up)
            src = tmp / f"pose{i}.3mf"
            plate.write_3mf(plate.place([("nozzle-cam-mount-nocarto", mesh, (0.0, 0.0))]), src)
            _, gcode = orcaslice.slice_model(profile, src, tmp / f"sliced{i}")
            strokes, grams, corner = read_gcode(gcode)
            strokes[:, :, :2] -= corner   # Orca centres the part; back to the mesh's own corner
            with gcode.open(errors="replace") as f:
                quote = ledger.gcode_quote(f)
            span = max((s["span"] for s in overhang.flat_spans(mesh)), default=0)
            # 0: the length lies in the layers (strong); 90: it runs across them (a bend pulls layers apart)
            across = [np.degrees(np.arcsin(abs((turn @ v)[2]))) for v in (AXIS, TALL)]
            print(f"| {name} | {mesh.extents[2]:.0f} | {footing.first_layer(mesh).area:.0f} | {span:.0f} | {grams:.1f} g "
                  f"| {quote['grams']:.1f} g | {quote['time']} | {across[0]:.0f}° / {across[1]:.0f}° |")

            p.subplot(i // 2, i % 2)
            p.set_background("white")
            _add(p, pv.wrap(mesh))
            x, y = mesh.extents[:2]
            p.add_mesh(pv.Plane(center=(x / 2, y / 2, -0.3), i_size=110, j_size=110), color="#b8c4cc", ambient=0.6)
            lines = pv.PolyData(strokes.reshape(-1, 3), lines=np.c_[np.full(len(strokes), 2), np.arange(2 * len(strokes)).reshape(-1, 2)])
            p.add_mesh(lines, color=SUPPORT, line_width=2, lighting=False)
            p.add_text(f"{name}\nsupport {grams:.1f} g", font_size=16, color="black")
            c = np.array([x / 2, y / 2, 32])
            p.camera_position = [tuple(c + np.array([1.0, -1.0, 0.45]) * 170), tuple(c), (0, 0, 1)]
            p.enable_parallel_projection()
            p.camera.parallel_scale = 62   # one scale for all four
    p.screenshot(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
