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
RISER_LAP, RISER_TOP = 30.0, 700.0        # risers: slid down over the outlet, top end (guessed)
SPOOL_C, SPOOL_D, SPOOL_W = (-150.0, -60.0, 430.0), 200.0, 70.0   # spool on the beam beside the printer: centre, across, wide (guessed)
BEAM = (-280.0, -240.0, 0.0, 90.0)        # the structural beam/stud: x0, x1, y0, y1 (guessed)
PORT485 = (92.5, 96.0)                    # RS-485 port, x and z (dimensions: photo, ±5)
BUF_DX = -30.0   # the mount's other hole column on the screws: buffer 30 outboard, over the corner post (owner, 2026-12-11)
BUF_ROW = 3   # mount hole row (1-3 from the buffer's low end) on the lower screw
CABLE_X = 82.0                            # the 485 cable's drop, between the buffer and the left riser
CFS_Y, LOOP_TOP = -40.0, 470.0            # CFS tube runs down 40 off the panel, clear of the shell, then loops
CFS = (57.5, 437.5, 60.0, 350.0, 250.0)   # CFS on top: x0, x1, y0, y1, height (guessed, README)
DROP_X = 230.0                            # CFS tube comes down at this x, between the risers, clear of the chute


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
    pts = pts[np.r_[True, np.linalg.norm(np.diff(pts, axis=0), axis=1) > 1e-6]]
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
    b.append(Body("K2 Plus outline, 495 x 515 x 640 (printer's)", shell, STANDIN, extra={"faint": True}))
    x0, x1, z0, z1 = PANEL
    b.append(Body("back panel (printer's)", box(x0, x1, -1, 0, z0, z1), "#2b2e31"))
    grilles = [cyl((gx, -1, gz), (gx, -2, gz), GRILLE_D, 48) for gx, gz in GRILLES]
    b.append(Body("rear grilles: fans outside, heater fan middle (printer's)", trimesh.util.concatenate(grilles), "#55595e"))
    cx0, cx1, cz0, cz1 = CHUTE
    b.append(Body("purge chute hole (printer's)", box(cx0, cx1, -2, -1, cz0, cz1), "#111111"))
    px, pz, pw, ph = POWER
    b.append(Body("power socket and switch (printer's)", box(px - pw / 2, px + pw / 2, -8, -1, pz - ph / 2, pz + ph / 2), "#1a1a1a"))
    sx, sz, sl = SLOT
    b.append(Body("rubber tube inlet slot (printer's)", box(sx - sl / 2, sx + sl / 2, -16, -1, sz - 4, sz + 4), "#1a1a1a"))
    ux0, ux1 = UNION_X
    union = trimesh.util.concatenate([cyl((ux0, TUBE_Y, sz), (ux1, TUBE_Y, sz), 9.5), cyl((ux0 + 4, TUBE_Y, sz), (ux0 + 7, TUBE_Y, sz), 11),
                                      cyl((ux1 - 7, TUBE_Y, sz), (ux1 - 4, TUBE_Y, sz), 11)])
    b.append(Body("push-fit union into the chamber (printer's)", union, "#c9c9c9"))
    s0 = b[-1]
    stock = box(STOCK_BUF[0], STOCK_BUF[1], -26, -1, STOCK_BUF[2] - 17.5, STOCK_BUF[2] + 17.5)
    sb = Body("where the buffer ships (moved away)", stock, "#9aa0a6", extra={"faint": True})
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
    b.append(Body("Y (printed, k2-plus-y)", yb, "#d9c08a"))
    M = T[:3, :3]
    th = math.radians(25)
    lead_end = np.array([-100 * math.sin(th) - 13.5 * math.cos(th), -(100 - 100 * math.cos(th)) - 13.5 * math.sin(th)])
    dir_c = np.array([-math.cos(th), -math.sin(th)])
    def w(p2, zz=8.0):
        return t + M @ np.array([p2[0], p2[1], zz])
    curved_mouth, curved_dir = w(lead_end + 11 * dir_c), M @ np.array([*dir_c, 0])
    straight_mouth, straight_dir = w((lead_end[0] - 11, 0)), -X
    fits = [cyl(p, p + d * FIT_L, FIT_HEX, 6) for p, d in ((out_mouth, X), (curved_mouth, curved_dir), (straight_mouth, straight_dir))]
    b.append(Body("PC4-M10 fittings (bought)", trimesh.util.concatenate(fits), "#3b6fb6"))

    # The mount with its holes behind the buffer (part-under.scad), upright, left of the exhaust shell: the left column
    # of holes, rows 2 and 3, on the bracket's two screws. Mesh: plate on XY, length along y, clips up +z.
    mount = scad_mesh(ROOT / "projects/k2-clip-in-filament-buffer-side-mount/model.scad", 'part="use"', 'mount_holes="under"')
    mb, _ = place(mount, (X, Z, -Y), np.array([HOLES_X + BUF_DX - 25.43, 0, HOLES_Z[0] - (17.5 + 30 * (BUF_ROW - 1))]))
    bx0, bz0 = HOLES_X + BUF_DX - 25.43 + 22.93, HOLES_Z[0] - (17.5 + 30 * (BUF_ROW - 1)) + 60 - BUF[2] / 2
    buf = box(bx0, bx0 + BUF[0], -4 - BUF[1], -4, bz0, bz0 + BUF[2])
    top = np.array([bx0 + BUF[0] / 2, -4 - BUF[1] / 2, bz0 + BUF[2]])
    bot = top - BUF[2] * Z
    up = Z
    ports = trimesh.util.concatenate([cyl(top, top + 9 * Z, 9), cyl(bot, bot - 9 * Z, 9)])
    b.append(Body("buffer mount, holes behind the buffer (printed; part-under.scad)", mb, "#7fd1c7"))
    b.append(Body("CFS filament buffer, upright (Creality's; stand-in box)", buf, "#9aa0a6"))
    b.append(Body("buffer push-fits (stand-in)", ports, "#3b6fb6"))
    screws = [cyl((HOLES_X, -1, hz), (HOLES_X, -4, hz), 7, 16) for hz in HOLES_Z]
    b.append(Body("spool bracket screws, now holding the mount (printer's)", trimesh.util.concatenate(screws), "#e0b040"))
    cx0, cx1, cy0, cy1, ch = CFS
    b.append(Body("CFS on top (size and outlet guessed)", box(cx0, cx1, cy0, cy1, H, H + ch), "#6b7075"))

    # Exhaust shell and its two outlet brackets (k2-rear-exhaust), in its frame: origin on the middle grille, mounted.
    ex = ROOT / "projects/k2-rear-exhaust/model.scad"
    shift = np.array([GRILLES[1][0], 0, GRILLES[1][1]])
    exhaust = []
    for name, part, col in (("exhaust shell (printed, k2-rear-exhaust)", "shell_mounted", "#d9c08a"),
                            ("exhaust slide door (printed)", "door_mounted", "#7fd1c7"),
                            ("exhaust outlet bracket, left (printed)", "bracket_left", "#7fd1c7"),
                            ("exhaust outlet bracket, right (printed)", "bracket_right", "#7fd1c7")):
        m = scad_mesh(ex, f'part="{part}"').apply_translation(shift)
        exhaust.append(m)
        b.append(Body(name, m, col))
    # Risers: sleeves over each outlet (63 x 48 outside, 4 to 52 off the panel, mouth 80 above the grilles), straight up,
    # then a 100 mm Y above the printer into the 4 in duct. Sleeve wall, overlap and the Y's height are guessed.
    risers = []
    for gx in (GRILLES[0][0], GRILLES[2][0]):
        rx = shift[0] + (gx - shift[0]) / abs(gx - shift[0]) * 105
        r = box(rx - 33.5, rx + 33.5, -54, -2, shift[2] + 80 - RISER_LAP, RISER_TOP)
        risers.append(r)
        b.append(Body(f"riser, {'left' if gx < shift[0] else 'right'} (owner's, slides over the outlet)", r, "#b9c3cc"))
    yc = np.array([shift[0], -28, RISER_TOP + 130])
    duct = [cyl((rx, -28, RISER_TOP - 1), (rx, -28, RISER_TOP + 40), 100, 32) for rx in (shift[0] - 105, shift[0] + 105)]
    duct += [cyl((rx, -28, RISER_TOP + 40), yc, 100, 32) for rx in (shift[0] - 105, shift[0] + 105)]
    duct += [cyl(yc, yc + np.array([0, 0, 220]), 102, 32)]
    b.append(Body("100 mm Y and 4 in duct out of the shop (owner's; drawn where guessed)", trimesh.util.concatenate(duct), "#b9c3cc", extra={"faint": True}))

    # The old spool holder screwed to a beam beside the printer, turned 90 degrees so its spindle points back, out of
    # the shop's frame of the printer (owner, 2026-12-11: "technically it is upside down now"). Place guessed.
    sp = np.array(SPOOL_C)
    spool = cyl(sp + np.array([0, SPOOL_W / 2, 0]), sp - np.array([0, SPOOL_W / 2, 0]), SPOOL_D, 64)
    bx0_, bx1_, by0_, by1_ = BEAM
    beam = box(bx0_, bx1_, by0_, by1_, 0, H + 300)
    arm = trimesh.util.concatenate([box(bx1_, bx1_ + 6, by0_, by0_ + 60, sp[2] - 50, sp[2] + 50),
                                    box(bx1_, sp[0] + 15, by0_ - 6, by0_, sp[2] - 30, sp[2] + 30),
                                    cyl((sp[0], 0, sp[2]), (sp[0], sp[1] - SPOOL_W / 2 - 10, sp[2]), 30)])
    b.append(Body("beam beside the printer (the shop's; place guessed)", beam, "#8a6d4b"))
    b.append(Body("spool, 1 kg (stand-in)", spool, "#c44d3a"))
    b.append(Body("old spool holder on the beam, turned 90 deg (stand-in)", arm, "#55595e"))

    ptfe = "#eeeeee"
    c_end = curved_mouth + curved_dir * FIT_L
    s_end = straight_mouth + straight_dir * FIT_L
    spool_out = sp + np.array([SPOOL_D / 2 * 0.7, 0, SPOOL_D / 2 * 0.7])
    cfs_out = np.array([DROP_X, cy0, H + 60])
    runs = {
        "PTFE: Y to the union, 10 mm": [out_mouth + X * FIT_L, np.array([ux0, TUBE_Y, sz])],
        "PTFE: the union into the slot (printer's)": [np.array([ux1, TUBE_Y, sz]), np.array([sx - sl / 2 + 6, TUBE_Y, sz])],
        "PTFE: buffer up to the Y's curved leg": smooth(top + 9 * up, up, c_end, -curved_dir),
        "PTFE: CFS over the back edge and down": smooth(cfs_out, -Y, np.array([DROP_X, CFS_Y, H - 80]), -Z, "CFS over the edge"),
        "PTFE: down past the exhaust and round up into the buffer": np.vstack([
            [np.array([DROP_X, CFS_Y, H - 80])],
            smooth(np.array([DROP_X, CFS_Y, LOOP_TOP]), -Z, bot - 9 * up, up, "CFS loop into the buffer")]),
        "PTFE: from the spool on the beam into the Y": smooth(spool_out, X, s_end, X, "spool to the Y"),
    }
    for name, pts in runs.items():
        b.append(Body(name, tube(pts), ptfe))
    # Two 485 cables (manual p. 11): the long one CFS to the printer's port, the short one CFS to the buffer.
    port = np.array([PORT485[0], -2, PORT485[1]])
    cable = smooth(np.array([CABLE_X, cy0, H + 30]), -Y, np.array([CABLE_X, -10, H - 60]), -Z, "485 cable over the edge")
    cable = np.vstack([cable, smooth(np.array([CABLE_X, -10, H - 60]), -Z, port + np.array([0, -20, 0]), Y, "485 cable into its port"), [port]])
    b.append(Body("485 cable, long: CFS to the printer's port (Creality's)", tube(cable, 5), "#1a1a1a"))
    sock = np.array([bx0 + BUF[0] / 2, -4 - BUF[1], bz0 + 20])      # buffer's socket: its outer face, near the CFS end (guessed)
    b.append(Body("buffer's 485 socket (guessed)", box(sock[0] - 6, sock[0] + 6, sock[1] - 8, sock[1], sock[2] - 6, sock[2] + 6), "#1a1a1a"))
    short = smooth(np.array([CABLE_X + 12, cy0, H + 30]), -Y, np.array([CABLE_X + 12, -45, H - 80]), -Z, "short 485 over the edge")
    short = np.vstack([short, smooth(np.array([CABLE_X + 12, -45, H - 80]), -Z, sock - np.array([0, 8, 0]), Y, "short 485 into the buffer")])
    b.append(Body("485 cable, short: CFS to the buffer (Creality's)", tube(short, 5), "#2a2a2a"))
    cable = np.vstack([cable, short])

    # What touches what, by bounding box (pencil numbers, so a report, not a test).
    def gap(pts, m, r=0.0):
        lo, hi = m.bounds
        d = np.maximum(np.maximum(lo - pts, pts - hi), 0)
        return np.min(np.linalg.norm(d, axis=1)) - r
    named = {"left riser": risers[0], "right riser": risers[1], **{f"exhaust part {i}": m for i, m in enumerate(exhaust)}}
    for rn, pts in list(runs.items())[2:] + [("      485 cables", cable)]:
        for nn, m in named.items():
            g = gap(np.asarray(pts), m, PTFE_D / 2)
            if g < 15:
                print(f"   {rn[6:]} vs {nn}: {'INSIDE its box' if g <= 0 else f'{g:.0f} clear of its box'}")
    for nn, obj in (("union", union), ("Y", yb), ("buffer", buf), ("mount", mb)):
        for i, r in enumerate(risers):
            g = gap(obj.vertices, r)
            print(f"   {nn} vs {('left', 'right')[i]} riser: {'overlaps' if g <= 0 else f'{g:.0f} clear'}")
    return b, dict(top=top, curved=c_end, union=np.array([ux0, TUBE_Y, sz]), mount=(top + bot) / 2)


def main():
    bodies, p = build()
    feed = (p["mount"] + p["union"]) / 2 + np.array([50, 0, -40])
    views = {
        "whole back": ((W / 2 - 80, 0, H / 2 + 200), (W / 2 + 200, -1900, H / 2 + 600)),
        "square on": ((W / 2 - 80, 0, H / 2 + 200), (W / 2 - 80, -2400, H / 2 + 200)),
        "feed, close": (feed + np.array([0, 0, 80]), feed + np.array([260, -1100, 260])),
        "Y and union": (p["union"] - np.array([50, 0, 10]), p["union"] + np.array([60, -230, 110])),
        "from the side": (feed + np.array([0, 0, 120]), feed + np.array([-900, -620, 200])),
    }
    html = write_viewer(HERE / "out" / f"{HERE.name}_3d.html", "K2 Plus, the back: buffer upright, exhaust and risers, spool to the side, CFS on top",
                        bodies, note="printer to published size, panel features from Creality's drawing (pencil); CFS size, spool place, risers above the outlets and the duct Y guessed",
                        views=views, start="whole back")
    print(html)
    return bodies, views


def render_png(bodies, views, out):
    import pyvista as pv
    pv.OFF_SCREEN = True
    shots = ["square on", "whole back", "feed, close", "from the side"]
    pl = pv.Plotter(off_screen=True, shape=(2, 2), window_size=(1800, 1400))
    for i, name in enumerate(shots):
        pl.subplot(i // 2, i % 2)
        pl.set_background("#1d1f21")
        for bd in bodies:
            if bd.hidden:
                continue
            m = pv.wrap(bd.mesh)
            pl.add_mesh(m, color=bd.color or "#cccccc", opacity=0.12 if bd.extra.get("faint") else 1.0, smooth_shading=False)
        tgt, cam = views[name]
        pl.camera_position = [tuple(cam), tuple(tgt), (0, 0, 1)]
        pl.add_text(name, font_size=11, color="white")
    pl.screenshot(str(out))


if __name__ == "__main__":
    bodies, views = main()
    render_png(bodies, views, HERE / "out" / "rear-feed.png")
