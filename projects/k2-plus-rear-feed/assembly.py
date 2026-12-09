"""The back of the K2 Plus as the feed would sit: the CFS buffer tilted 45° in the side mount, fed from a CFS on top,
and the Y 10 mm short of the push-fit union on the tube into the chamber. A picture for a
decision, not a part: every printer number is pencil, listed in README.md with its source.

Frame: seen from behind. x to the right from the printer's outer side (its right side seen from the front),
y out of the panel toward the viewer is negative, z up from the feet. Turned, never mirrored.
Run: uv run python projects/k2-plus-rear-feed/assembly.py
"""

import math
from pathlib import Path
import tempfile

import numpy as np
import trimesh
from shop.scad import OpenSCAD
from shop.viewer import STANDIN, Body, write_viewer

HERE = Path(__file__).parent
ROOT = HERE.parent.parent

# Printer (README: Pencil)
W, D, H = 495.0, 515.0, 640.0
PANEL = (23.0, 472.0, 36.0, 612.0)        # black back panel inside the corner posts: x0, x1, z0, z1
GRILLES = [(142.5, 329.0), (247.5, 329.0), (352.5, 329.0)]
GRILLE_D = 90.0
CHUTE = (247.5 + 17.5, 247.5 + 63.5, 371.0, 413.0)
POWER = (429.0, 111.0, 34.0, 62.0)
SLOT = (200.0, 612.0, 38.0)               # rubber inlet slot on the panel's top edge: centre x, z, length
UNION_X = (158.0, 183.0)                  # push-fit union hanging on the tube outside the slot
TUBE_Y = -12.0                            # tube centre off the panel
HOLES_X, HOLES_Z = 37.0, (384.0, 414.0)   # spool bracket screws (two of the panel's edge screws)
STOCK_BUF = (182.0, 302.0, 455.0)         # where the buffer ships, lying flat: x0, x1, centre z

BUF = (35.0, 25.0, 114.0)                 # buffer stand-in: across, off the panel, long
GAP = 10.0                                # Y outlet fitting to the union: shortened from an inch for a wider bend (README)
PTFE_D = 4.0
FIT_HEX, FIT_L = 12.0, 8.0                # PC4-M10 fitting outside its thread
BUF_C = (55.0, 392.0)                     # buffer centre x, z: in and down from upright on the screws
TILT = 45.0                               # buffer's top end leans outboard, CFS inlet at the low inboard end
CFS = (57.5, 437.5, 60.0, 350.0, 250.0)   # CFS on top: x0, x1, y0, y1, height (guessed, README)
DROP_X, LOOP_R = 230.0, 70.0              # CFS tube comes down at this x, clear of the slot and the chute, and turns at this radius


def cyl(a, b, d, sections=24):
    a, b = np.asarray(a, float), np.asarray(b, float)
    v = b - a
    m = trimesh.creation.cylinder(radius=d / 2, height=np.linalg.norm(v), sections=sections)
    m.apply_transform(trimesh.geometry.align_vectors([0, 0, 1], v / np.linalg.norm(v)))
    m.apply_translation((a + b) / 2)
    return m


def box(x0, x1, y0, y1, z0, z1):
    m = trimesh.creation.box((x1 - x0, y1 - y0, z1 - z0))
    return m.apply_translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))


def tube(points, d=PTFE_D):
    pts = np.asarray(points, float)
    parts = [cyl(p, q, d, 16) for p, q in zip(pts[:-1], pts[1:])]
    parts += [trimesh.creation.icosphere(1, radius=d / 2).apply_translation(p) for p in pts[1:-1]]
    return trimesh.util.concatenate(parts)


def bezier(p0, t0, p1, t1, k0, k1, n=40):
    """Cubic leaving p0 along t0 and arriving at p1 along t1; k0, k1 are the handle lengths."""
    p0, p1, t0, t1 = (np.asarray(x, float) for x in (p0, p1, t0, t1))
    c0, c1 = p0 + t0 * k0, p1 - t1 * k1
    s = np.linspace(0, 1, n)[:, None]
    return (1 - s) ** 3 * p0 + 3 * (1 - s) ** 2 * s * c0 + 3 * (1 - s) * s ** 2 * c1 + s ** 3 * p1


def min_radius(pts):
    """Smallest bend radius along a polyline, from each three points' circumscribed circle."""
    r = np.inf
    for a, b, c in zip(pts[:-2], pts[1:-1], pts[2:]):
        ab, bc, ca = np.linalg.norm(b - a), np.linalg.norm(c - b), np.linalg.norm(a - c)
        area2 = np.linalg.norm(np.cross(b - a, c - a))
        if area2 > 1e-9:
            r = min(r, ab * bc * ca / (2 * area2))
    return r


def smooth(p0, t0, p1, t1, name="buffer to Y"):
    """The cubic from p0 to p1 with the given end directions whose tightest bend is widest."""
    L = np.linalg.norm(np.asarray(p1) - p0)
    best = max(((min_radius(bezier(p0, t0, p1, t1, a * L, c * L, 80)), a, c)
                for a in np.linspace(0.1, 1.2, 23) for c in np.linspace(0.1, 1.2, 23)))
    print(f"   {name}: tightest bend radius {best[0]:.0f} mm over a {L:.0f} mm chord")
    return bezier(p0, t0, p1, t1, best[1] * L, best[2] * L, 60)


def cfs_loop(port, up, cfs_back):
    """CFS outlet over the back edge, straight down at DROP_X, one arc of LOOP_R, then straight up the buffer's axis."""
    u, p = np.array([up[0], up[2]]), np.array([port[0], port[2]])
    k = np.array([-u[1], u[0]])                       # from the arc's centre to its end, where the heading is u
    # The arc turns clockwise (seen from behind) from heading down; its end lies on the port's axis, s short of the port.
    s = (DROP_X - LOOP_R + LOOP_R * k[0] - p[0]) / -u[0]
    assert s >= 0, "loop does not reach the port's axis"
    zc = p[1] - s * u[1] - LOOP_R * k[1]
    a1 = math.atan2(k[1], k[0])
    a1 = a1 - 2 * math.pi if a1 > 0 else a1
    arc = [np.array([DROP_X - LOOP_R + LOOP_R * math.cos(t), port[1], zc + LOOP_R * math.sin(t)]) for t in np.linspace(0, a1, 40)]
    over = smooth(np.array([DROP_X, cfs_back, H + 60]), np.array([0, -1, 0]), np.array([DROP_X, port[1], H - 40]), np.array([0, 0, -1]), "CFS over the back edge")
    print(f"   CFS to buffer: tightest bend radius {min(min_radius(over), LOOP_R):.0f} mm (loop {LOOP_R:.0f}, over the edge "
          f"{min_radius(over):.0f}); lowest point z {zc - LOOP_R:.0f}; over the edge at y 0, z {np.interp(0, over[::-1, 1], over[::-1, 2]):.0f}")
    return np.vstack([over, arc, [port]])


def scad_mesh(scad, *defines):
    with tempfile.TemporaryDirectory() as d:
        stl = Path(d) / "m.stl"
        OpenSCAD().run(scad, stl, *[a for x in defines for a in ("-D", x)])
        return trimesh.load(stl, force="mesh")


def place(m, cols, t):
    """Columns: where the mesh's x, y, z axes go. A turn: the determinant is +1."""
    T = np.eye(4)
    T[:3, :3] = np.column_stack(cols)
    assert abs(np.linalg.det(T[:3, :3]) - 1) < 1e-6, "mirrored"
    T[:3, 3] = t
    return m.copy().apply_transform(T), T


def build():
    X, Y, Z = np.eye(3)
    b = []
    shell = box(0, W, 0, D, 0, H)
    b.append(Body("K2 Plus outline, 495 x 515 x 640 (printer's)", shell, STANDIN, ghost=True))
    x0, x1, z0, z1 = PANEL
    b.append(Body("back panel (printer's)", box(x0, x1, -1, 0, z0, z1), "#2b2e31", ghost=False))
    grilles = [cyl((gx, -1, gz), (gx, -2, gz), GRILLE_D, 48) for gx, gz in GRILLES]
    b.append(Body("rear grilles: fans outside, heater fan middle (printer's)", trimesh.util.concatenate(grilles), "#55595e", ghost=False))
    cx0, cx1, cz0, cz1 = CHUTE
    b.append(Body("purge chute hole (printer's)", box(cx0, cx1, -2, -1, cz0, cz1), "#111111", ghost=False))
    px, pz, pw, ph = POWER
    b.append(Body("power socket and switch (printer's)", box(px - pw / 2, px + pw / 2, -8, -1, pz - ph / 2, pz + ph / 2), "#1a1a1a", ghost=False))
    sx, sz, sl = SLOT
    b.append(Body("rubber tube inlet slot (printer's)", box(sx - sl / 2, sx + sl / 2, -16, -1, sz - 4, sz + 4), "#1a1a1a", ghost=False))
    ux0, ux1 = UNION_X
    union = trimesh.util.concatenate([cyl((ux0, TUBE_Y, sz), (ux1, TUBE_Y, sz), 9.5), cyl((ux0 + 4, TUBE_Y, sz), (ux0 + 7, TUBE_Y, sz), 11),
                                      cyl((ux1 - 7, TUBE_Y, sz), (ux1 - 4, TUBE_Y, sz), 11)])
    b.append(Body("push-fit union into the chamber (printer's)", union, "#c9c9c9", ghost=False))
    s0 = b[-1]
    stock = box(STOCK_BUF[0], STOCK_BUF[1], -26, -1, STOCK_BUF[2] - 17.5, STOCK_BUF[2] + 17.5)
    sb = Body("where the buffer ships (moved away)", stock, "#9aa0a6", ghost=True)
    sb.hidden = True
    b.append(sb)

    # The Y along the top edge: outlet toward the union (+x), curved leg (mesh -y) down toward the buffer (-z),
    # flat face toward the panel. Mesh: straight bore on x at z 8, outlet mouth at x 31.
    y_all = scad_mesh(ROOT / "projects/k2-plus-y/model.scad")
    ymesh = min(y_all.split(only_watertight=False), key=lambda m: m.centroid[1])
    cols = (X, Z, -Y)
    out_mouth = np.array([ux0 - GAP - FIT_L, TUBE_Y, sz])
    t = out_mouth - np.column_stack(cols) @ np.array([31.0, 0, 8.0])
    yb, T = place(ymesh, cols, t)
    b.append(Body("Y (printed, k2-plus-y)", yb, "#d9c08a", ghost=False))
    M = T[:3, :3]
    th = math.radians(25)
    lead_end = np.array([-100 * math.sin(th) - 13.5 * math.cos(th), -(100 - 100 * math.cos(th)) - 13.5 * math.sin(th)])
    dir_c = np.array([-math.cos(th), -math.sin(th)])
    def w(p2, zz=8.0):
        return t + M @ np.array([p2[0], p2[1], zz])
    curved_mouth, curved_dir = w(lead_end + 11 * dir_c), M @ np.array([*dir_c, 0])
    straight_mouth, straight_dir = w((lead_end[0] - 11, 0)), -X
    fits = [cyl(p, p + d * FIT_L, FIT_HEX, 6) for p, d in ((out_mouth, X), (curved_mouth, curved_dir), (straight_mouth, straight_dir))]
    b.append(Body("PC4-M10 fittings (bought)", trimesh.util.concatenate(fits), "#3b6fb6", ghost=False))

    # The mount on the spool bracket's screws: tab holes (mesh 10, 45 and 10, 75) on the screws, plate on the
    # panel, clips out toward the viewer, turned 180 about the panel's normal so the buffer sits outboard of the
    # screws, toward the printer's side.
    mount = scad_mesh(ROOT / "projects/k2-clip-in-filament-buffer-side-mount/model.scad", 'part="use"')
    mcols = (-X, -Z, -Y)
    tm = np.array([HOLES_X, 0, HOLES_Z[1]]) - np.column_stack(mcols) @ np.array([10.0, 45.0, 0])
    mb, Tm = place(mount, mcols, tm)
    bx = tm[0] - 57.93
    bz = tm[2] - 117.0
    by = -2.5
    buf = box(bx, bx + BUF[0], by - BUF[1], by, bz, bz + BUF[2])
    top = np.array([bx + BUF[0] / 2, by - BUF[1] / 2, bz + BUF[2]])
    bot = top - BUF[2] * Z
    ports = trimesh.util.concatenate([cyl(top, top + 9 * Z, 9), cyl(bot, bot - 9 * Z, 9)])
    # Mount and buffer turn together about the panel's normal, then slide to BUF_C: a new hole pair is needed.
    a = math.radians(TILT)
    up = np.array([-math.sin(a), 0, math.cos(a)])
    c0 = (top + bot) / 2
    cen = np.array([BUF_C[0], c0[1], BUF_C[1]])
    turned = []
    for m in (mb, buf, ports):
        mm, _ = place(m.copy().apply_translation(-c0), (np.array([math.cos(a), 0, math.sin(a)]), Y, up), cen)
        turned.append(mm)
    mb, buf, ports = turned
    top, bot = cen + up * BUF[2] / 2, cen - up * BUF[2] / 2
    b.append(Body(f"buffer side mount at {TILT:.0f} deg (printed; needs new holes or an adapter)", mb, "#7fd1c7", ghost=False))
    b.append(Body("CFS filament buffer (Creality's; stand-in box)", buf, "#9aa0a6", ghost=False))
    b.append(Body("buffer push-fits (stand-in)", ports, "#3b6fb6", ghost=False))
    screws = [cyl((HOLES_X, -1, hz), (HOLES_X, -4, hz), 7, 16) for hz in HOLES_Z]
    b.append(Body("spool bracket screws, where the mount was (printer's)", trimesh.util.concatenate(screws), "#e0b040", ghost=False))
    cx0, cx1, cy0, cy1, ch = CFS
    b.append(Body("CFS on top (size and outlet guessed)", box(cx0, cx1, cy0, cy1, H, H + ch), "#9aa0a6", ghost=True))

    ptfe = "#eeeeee"
    c_end = curved_mouth + curved_dir * FIT_L
    s_end = straight_mouth + straight_dir * FIT_L
    runs = {
        "PTFE: Y to the union, 10 mm": [out_mouth + X * FIT_L, np.array([ux0, TUBE_Y, sz])],
        "PTFE: the union into the slot (printer's)": [np.array([ux1, TUBE_Y, sz]), np.array([sx - sl / 2 + 6, TUBE_Y, sz])],
        "PTFE: buffer up to the Y's curved leg": smooth(top + 9 * up, up, c_end, -curved_dir),
        "PTFE: from the CFS on top, down and round into the buffer": cfs_loop(bot - 9 * up, up, cy0),
        "PTFE: from the spool on the wall (cut short)": bezier(s_end, -X, s_end + np.array([-90, -40, 40]), np.array([-0.8, -0.3, 0.3]), 40, 30),
    }
    for name, pts in runs.items():
        b.append(Body(name, tube(pts), ptfe, ghost=False))
    return b, dict(top=top, curved=c_end, union=np.array([ux0, TUBE_Y, sz]), mount=np.array([BUF_C[0], 0, BUF_C[1]]))


def main():
    bodies, p = build()
    feed = (p["mount"] + p["union"]) / 2 + np.array([50, 0, -40])
    views = {
        "whole back": ((W / 2, 0, H / 2 + 80), (W / 2 + 300, -1350, H / 2 + 380)),
        "feed, close": (feed, feed + np.array([220, -760, 120])),
        "Y and union": (p["union"] - np.array([50, 0, 10]), p["union"] + np.array([60, -230, 110])),
        "from the side": (feed, feed + np.array([-560, -330, 60])),
    }
    html = write_viewer(HERE / "out" / f"{HERE.name}_3d.html", "K2 Plus rear feed: buffer at 45°, CFS on top, Y 10 mm before the chamber union",
                        bodies, note="printed parts solid; printer to published size, panel features from Creality's drawing (pencil); spool tube cut short, CFS size guessed",
                        views=views, start="feed, close")
    print(html)
    return bodies, views


def render_png(bodies, views, out):
    import pyvista as pv
    pv.OFF_SCREEN = True
    shots = ["whole back", "feed, close", "Y and union", "from the side"]
    pl = pv.Plotter(off_screen=True, shape=(2, 2), window_size=(1800, 1400))
    for i, name in enumerate(shots):
        pl.subplot(i // 2, i % 2)
        pl.set_background("#1d1f21")
        for bd in bodies:
            if bd.hidden:
                continue
            m = pv.wrap(bd.mesh)
            pl.add_mesh(m, color=bd.color or "#cccccc", opacity=0.12 if bd.ghost else 1.0, smooth_shading=False)
        tgt, cam = views[name]
        pl.camera_position = [tuple(cam), tuple(tgt), (0, 0, 1)]
        pl.add_text(name, font_size=11, color="white")
    pl.screenshot(str(out))


if __name__ == "__main__":
    bodies, views = main()
    render_png(bodies, views, HERE / "out" / "rear-feed.png")
