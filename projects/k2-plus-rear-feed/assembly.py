"""The back of the K2 Plus as the feed would sit: the CFS buffer in the side mount on the spool holder's two
screw holes, and the Y an inch short of the rear coupling into the chamber. A picture for a decision, not a
part: every printer number is pencil, listed in README.md with its source.

Frame: looking at the back. x to the right seen from behind, y out of the printer (the panel is y 0, the
printer at y < 0 is drawn as y > 0 in the viewer's -y convention below), z up from the printer's foot.
Run: uv run python projects/k2-plus-rear-feed/assembly.py
"""

from pathlib import Path

import numpy as np
import trimesh
from shop.scad import OpenSCAD
from shop.viewer import STANDIN, Body, write_viewer

HERE = Path(__file__).parent
ROOT = HERE.parent.parent

# Printer (pencil; README: Pencil)
W, D, H = 495.0, 515.0, 640.0          # outer box
PORT_Z, PORT_X, PORT_D = 120.0, 105.0, 90.0   # rear fan grilles, centres +-PORT_X from the panel's middle
COUPLING = (330.0, 590.0)              # rear PTFE coupling into the chamber (x, z), seen from behind
COUPLING_DIR = np.array([0.0, 0.0, -1.0])  # the tube enters it going this way (downward into a top coupling)
HOLDER_HOLES = (60.0, 470.0)           # spool holder bracket's two M4 holes: x, and the lower hole's z
HOLE_PITCH = 30.0                      # their spacing, vertical: the mount's tab holes (45, 75)

# Buffer (stand-in, from the mount's clips: 35 wide inside, catch 25 up, end walls 114 apart)
BUF = (35.0, 25.0, 114.0)
GAP = 25.4                             # Y outlet fitting to the coupling: "an inch or so"
PTFE_D = 4.0
FIT_HEX, FIT_L = 12.0, 8.0             # PC4-M10 push fitting outside the thread


def cyl_between(a, b, d, sections=24):
    a, b = np.asarray(a, float), np.asarray(b, float)
    v = b - a
    m = trimesh.creation.cylinder(radius=d / 2, height=np.linalg.norm(v), sections=sections)
    m.apply_transform(trimesh.geometry.align_vectors([0, 0, 1], v / np.linalg.norm(v)))
    m.apply_translation((a + b) / 2)
    return m


def tube(points, d=PTFE_D):
    """A PTFE run through `points`, a chain of short cylinders with ball joints."""
    pts = np.asarray(points, float)
    parts = [cyl_between(p, q, d) for p, q in zip(pts[:-1], pts[1:])]
    parts += [trimesh.creation.icosphere(2, radius=d / 2).apply_translation(p) for p in pts[1:-1]]
    return trimesh.util.concatenate(parts)


def bezier(p0, t0, p1, t1, n=24, k=None):
    """Cubic from p0 leaving along t0 to p1 arriving along t1."""
    p0, p1, t0, t1 = map(lambda x: np.asarray(x, float), (p0, p1, t0, t1))
    k = k or np.linalg.norm(p1 - p0) / 2.5
    c0, c1 = p0 + t0 * k, p1 - t1 * k
    s = np.linspace(0, 1, n)[:, None]
    return (1 - s) ** 3 * p0 + 3 * (1 - s) ** 2 * s * c0 + 3 * (1 - s) * s ** 2 * c1 + s ** 3 * p1


def scad_mesh(scad, *defines):
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        stl = Path(d) / "m.stl"
        OpenSCAD().run(scad, stl, *[a for x in defines for a in ("-D", x)])
        return trimesh.load(stl, force="mesh")


def frame(m, R, t):
    """Place a mesh by a rotation matrix (columns: where its x, y, z go) and a translation. Turned, never mirrored."""
    T = np.eye(4)
    T[:3, :3] = np.column_stack(R)
    assert np.linalg.det(T[:3, :3]) > 0.99
    T[:3, 3] = t
    return m.copy().apply_transform(T)


def build():
    out = -1.0  # y away from the panel, toward the viewer behind the printer
    bodies = []
    printer = trimesh.creation.box((W, D, H))
    printer.apply_translation((W / 2, D / 2, H / 2))
    bodies.append(Body("K2 Plus (printer's, pencil size)", printer, STANDIN, ghost=True))
    for sx in (-1, 1):
        g = cyl_between((W / 2 + sx * PORT_X, 0, PORT_Z), (W / 2 + sx * PORT_X, -1.0, PORT_Z), PORT_D, 48)
        bodies.append(Body(f"rear fan grille {'right' if sx > 0 else 'left'} (printer's)", g, "#4a4f55", ghost=False))

    # Coupling into the chamber: a PC4 bulkhead stand-in on the panel's top edge
    cx, cz = COUPLING
    cpl = trimesh.util.concatenate([cyl_between((cx, -10, cz), (cx, -10, cz + 6), 14, 6),
                                    cyl_between((cx, -10, cz + 6), (cx, -10, cz + 14), 10)])
    bodies.append(Body("rear coupling into the chamber (printer's, pencil place)", cpl, "#c9c9c9", ghost=False))
    inlet = np.array([cx, -10.0, cz + 14])

    # The Y: outlet down the coupling's axis, GAP above it; the straight leg (spool) carries on up,
    # the curved leg (CFS, via the buffer) turns toward the buffer at the left.
    y_all = scad_mesh(ROOT / "projects/k2-plus-y/model.scad")
    y = min(y_all.split(only_watertight=False), key=lambda m: m.centroid[1])   # the printed-bore one, curve toward -y
    # Y frame: straight bore along +x toward the outlet at x 31, bore at z 8, curved leg toward -y.
    # Place: its +x points down the coupling axis, its -y (curved leg side) points left (-x), its z out of the panel.
    up = -COUPLING_DIR
    R = (COUPLING_DIR, np.array([1.0, 0, 0]), np.array([0, out, 0]))
    R = (R[0], np.cross(R[2], R[0]), R[2])
    if R[1][0] > 0:   # want the curved leg (-y) to the left (-x)
        R = (R[0], -R[1], -R[2])
    y_out = inlet + up * (GAP + FIT_L)            # outlet socket mouth
    t = y_out - np.column_stack(R) @ np.array([31.0, 0, 8.0])
    bodies.append(Body("Y (printed, k2-plus-y)", frame(y, R, t), "#d9c08a", ghost=False))
    M = np.column_stack(R)
    straight_in = t + M @ np.array([-67.6 + 11 - 11, 0, 8.0])
    import math
    th = math.radians(25)
    lead_end = np.array([-100 * math.sin(th) - 13.5 * math.cos(th), -(100 - 100 * math.cos(th)) - 13.5 * math.sin(th)])
    dir_c = np.array([-math.cos(th), -math.sin(th)])
    curved_mouth = t + M @ np.array([*(lead_end + 11 * dir_c), 8.0])
    curved_dir = M @ np.array([*dir_c, 0.0])
    straight_mouth = t + M @ np.array([lead_end[0] - 11, 0, 8.0])
    straight_dir = M @ np.array([-1.0, 0, 0])

    fittings = []
    for p, dvec in ((y_out, -up), (curved_mouth, curved_dir), (straight_mouth, straight_dir)):
        fittings.append(cyl_between(p, p + dvec * FIT_L, FIT_HEX, 6))
    bodies.append(Body("PC4-M10 fittings (bought)", trimesh.util.concatenate(fittings), "#3b6fb6", ghost=False))

    # Buffer and mount on the spool holder's holes: tab holes on the panel, buffer standing upright.
    hx, hz = HOLDER_HOLES
    mount = scad_mesh(ROOT / "projects/k2-clip-in-filament-buffer-side-mount/model.scad", 'part="use"')
    # mount frame: holes at (10, 45) and (10, 75); plate on XY, clips up +z. Place: its y up the panel (+z),
    # its x to the right (+x), its z out of the panel (-y).
    Rm = (np.array([1.0, 0, 0]), np.array([0, 0, 1.0]), np.array([0, out, 0]))
    tm = np.array([hx, 0, hz]) - np.column_stack(Rm) @ np.array([10.0, 45.0, 0])
    bodies.append(Body("buffer side mount (printed, k2-clip-in-filament-buffer-side-mount)", frame(mount, Rm, tm), "#7fd1c7", ghost=False))
    bx0 = tm + np.column_stack(Rm) @ np.array([22.93, 3.0, 2.5])
    buf = trimesh.creation.box(BUF)
    buf.apply_translation(BUF[0] / 2 + bx0[0], 0, 0) if False else None
    buf = trimesh.creation.box((BUF[0], BUF[1], BUF[2]))
    buf.apply_translation((bx0[0] + BUF[0] / 2, -(2.5 + BUF[1] / 2), bx0[2] + BUF[2] / 2))
    bodies.append(Body("CFS filament buffer (Creality's, stand-in box)", buf, "#9aa0a6", ghost=False))
    buf_top = np.array([bx0[0] + BUF[0] / 2, -(2.5 + BUF[1] / 2), bx0[2] + BUF[2]])
    buf_bot = buf_top - np.array([0, 0, BUF[2]])
    stubs = trimesh.util.concatenate([cyl_between(buf_top, buf_top + [0, 0, 10], 8),
                                      cyl_between(buf_bot, buf_bot - [0, 0, 10], 8)])
    bodies.append(Body("buffer ports (stand-in)", stubs, "#3b6fb6", ghost=False))

    # PTFE
    ptfe = "#f2f2f2"
    runs = {
        "PTFE: Y to the coupling (~25 mm)": [y_out - up * FIT_L, inlet],
        "PTFE: buffer to the Y's curved leg": bezier(buf_top + [0, 0, 10], [0, 0, 1], curved_mouth + curved_dir * FIT_L, -curved_dir),
        "PTFE: from the CFS, into the buffer (cut short)": bezier(buf_bot - [0, 0, 10], [0, 0, -1], buf_bot + [-60, -40, -160], [-0.6, -0.2, -0.4]),
        "PTFE: from the spool (cut short)": bezier(straight_mouth + straight_dir * FIT_L, straight_dir,
                                                   straight_mouth + straight_dir * FIT_L + up * 140 + [80, -40, 0], [0.6, -0.2, 0.6]),
    }
    for name, pts in runs.items():
        bodies.append(Body(name, tube(pts), ptfe, ghost=False))
    return bodies, (cx, cz), buf_top


def main():
    bodies, (cx, cz), buf_top = build()
    mid = ((cx + buf_top[0]) / 2, -20, (cz + buf_top[2]) / 2)
    views = {
        "from behind": ((W / 2, 0, H / 2), (W / 2 + 250, -1300, H / 2 + 350)),
        "feed, close": (mid, (mid[0] + 120, -520, mid[2] + 120)),
        "Y and coupling": ((cx, -10, cz + 60), (cx + 160, -260, cz + 160)),
        "from the left side": (mid, (-450, -300, mid[2] + 100)),
    }
    html = write_viewer(HERE / "out" / f"{HERE.name}_3d.html", "K2 Plus rear feed: buffer on the spool-holder holes, Y above the coupling",
                        bodies, note="printed parts solid; the printer is a see-through box at pencil size; PTFE ends cut short are drawn off-frame",
                        views=views, start="feed, close")
    print(html)


if __name__ == "__main__":
    main()
