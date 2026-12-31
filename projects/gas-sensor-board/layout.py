"""Draws the proposed layout, out/layout.png. A picture for talking over, not a model to print:
the MQ and ADS1115 module sizes are typical listing sizes (pencil), not measured.

Run: uv run python projects/gas-sensor-board/layout.py
"""

from pathlib import Path

import numpy as np
import pyvista as pv
from build123d import Align, Box, Cylinder, Pos, Rot

OUT = Path(__file__).parent / "out"
BG, INK = "#14171c", "#e8e8e8"
PITCH = 21.0  # between modules, proposed
CARRIER = (53.0, 15.0, 1.6)
MOD_W, MOD_H = 20.0, 32.0  # MQ module, one listing
CAN_D, CAN_H = 18.0, 15.0
LIFT = 11.0  # socket 8.5 plus the pin header's plastic 2.5
WALL_Y = -14.0  # outer face of the vented wall
BOT = (Align.CENTER, Align.CENTER, Align.MIN)


def box(x, y, z, w, d, h):
    """Box centred on x, y, standing on z."""
    return Pos(x, y, z) * Box(w, d, h, align=BOT)


def cyl_y(x, y, z, dia, length):
    """Cylinder from y toward the front (-Y)."""
    return Pos(x, y - length / 2, z) * Rot(90, 0, 0) * Cylinder(dia / 2, length)


def mesh(shape):
    v, t = shape.tessellate(0.1, 0.2)
    pts = np.array([(p.X, p.Y, p.Z) for p in v])
    return pv.PolyData(pts, np.hstack([[3, *f] for f in t]))


def parts():
    """(shape, colour, opacity)"""
    top = CARRIER[2]
    out = [(box(0, 7.5, 0, *CARRIER), "#6a3fb5", 1)]
    for x in (-PITCH, 0, PITCH):
        out.append((box(x, 2.5, top, 10.2, 2.5, 8.5), "#30343a", 1))  # 1x4 socket
        z = top + LIFT
        board = box(x, 2.5, z, MOD_W, 1.6, MOD_H)
        for sx in (-1, 1):
            for zz in (z + 2.5, z + MOD_H - 2.5):
                board -= cyl_y(x + sx * 7.5, 4, zz, 3, 4)
        out.append((board, "#2f6fd0", 1))
        out.append((cyl_y(x, 1.7, z + 19, CAN_D, CAN_H), "#c9cdd2", 1))
        out.append((box(x + 4, 5.3, z + 14, 6, 4, 6), "#1b4fa0", 1))  # trimmer on the back
    out.append((box(0, 10, top, 25.4, 2.5, 8.5), "#30343a", 1))  # 1x10 socket
    out.append((box(0, 17, top + LIFT, 28, 17, 1.6), "#2e9e5b", 1))  # ADS1115 module
    out.append((box(0, 18, top + LIFT + 1.6, 3, 3, 1), "#222222", 1))
    out.append((box(-20.5, 10.5, top, 10.2, 8, 10), "#3fae7a", 1))  # 5 V screw terminal
    for x in (16.8, 23):
        out.append((box(x, 12, top, 6, 5, 3), "#efe9d8", 1))  # Qwiic sockets
    wall = box(0, WALL_Y + 1, -6, 72, 2, 58)
    for x in (-PITCH, 0, PITCH):
        wall -= cyl_y(x, WALL_Y + 4, top + LIFT + 19, CAN_D + 1, 8)
    shell = box(0, 9, -6, 72, 48, 58) - box(0, 10, -4, 68, 46, 54)
    shell -= box(0, WALL_Y + 1, -7, 80, 2.02, 60)
    out += [(wall, "#d8cdf0", 0.55), (shell, "#d8cdf0", 0.10)]
    out.append((box(80, 12, -6, 40, 40, 20), "#e0a94a", 0.6))  # BME688 housing, size not chosen
    return out


LABELS = {
    "front": [
        ((-PITCH, -14, 31), "MQ-2"), ((0, -14, 31), "MQ-7"), ((PITCH, -14, 31), "MQ-135"),
        ((0, -14, 50), "vented wall, modules screw to it"), ((74, -8, 8), "BME688, own housing"),
        ((44, 20, 6), "Qwiic cable"),
    ],
    "back": [
        ((0, 21, 15), "ADS1115, flat over the carrier"), ((-10, 15, 0), "carrier, 53 x 15"),
        ((-20.5, 14.5, 8), "5 V in"), ((20, 14.5, 4), "2 Qwiic"),
        ((0, 3.5, 42), "three MQ modules, standing"),
    ],
}


def cable():
    pts = np.array([(23, 15, 3), (30, 22, 2), (45, 20, 2), (60, 12, 4)], float)
    return pv.Spline(pts, 60).tube(radius=1.2)


def panel(p, name, view):
    """One 3D panel; the back view leaves out the box so the carrier shows."""
    p.set_background(BG)
    items = parts()
    for shape, colour, alpha in items if name == "front" else items[:-3]:
        m = mesh(shape)
        p.add_mesh(m, color=colour, opacity=alpha, ambient=0.35)
        p.add_mesh(m.extract_feature_edges(30), color="#0b0d10" if alpha == 1 else "#8d86a0", line_width=1.5)
    if name == "front":
        p.add_mesh(cable(), color="#e05555")
    pts, text = zip(*LABELS[name])
    p.add_point_labels(np.array(pts, float), list(text), font_size=22, text_color=INK, shape_color="#000000",
                       shape_opacity=0.65, show_points=False, always_visible=True, margin=5)
    p.view_vector(view, viewup=(0, 0, 1))
    p.reset_camera()
    p.camera.zoom(1.05 if name == "front" else 1.25)


def readings(p):
    """Face-on module with the lines to measure."""
    p.set_background(BG)
    board = box(0, 0, 0, MOD_W, 1.6, MOD_H)
    for sx in (-1, 1):
        for zz in (2.5, MOD_H - 2.5):
            board -= cyl_y(sx * 7.5, 2, zz, 3, 4)
    pins = [box(x, 0, -6, 0.64, 0.64, 6) for x in (-3.81, -1.27, 1.27, 3.81)]
    for shape, colour in [(board, "#2f6fd0"), (cyl_y(0, -0.8, 19, CAN_D, 1), "#c9cdd2"), *((q, "#e0c060") for q in pins)]:
        m = mesh(shape)
        p.add_mesh(m, color=colour, ambient=0.5)
        p.add_mesh(m.extract_feature_edges(30), color="#0b0d10", line_width=1.5)
    y, top = -3, MOD_H
    dims = [((-10, y, top + 6), (10, y, top + 6), "W  board width"),
            ((-7.5, y, top + 2), (7.5, y, top + 2), "A  hole to hole, across"),
            ((14, y, 2.5), (14, y, top - 2.5), "B  hole to hole, down")]
    for a, b, text in dims:
        p.add_mesh(pv.Line(a, b), color="#ffb347", line_width=4)
        mid = [(i + j) / 2 for i, j in zip(a, b)]
        mid[2] += 1.3
        mid[0] += 1 if a[0] == b[0] else -6
        p.add_point_labels(np.array([mid]), [text], font_size=22, text_color="#ffb347", shape=None,
                           show_points=False, always_visible=True)
    p.add_point_labels(np.array([(-13.0, y, -9.5)]), ["printed pin names, left to right:  ?  ?  ?  ?"], font_size=22,
                       text_color="#ffb347", shape=None, show_points=False, always_visible=True)
    p.view_vector((0, -1, 0), viewup=(0, 0, 1))
    p.enable_parallel_projection()
    p.camera.focal_point = (3, 0, 15)
    p.camera.position = (3, -200, 15)
    p.camera.parallel_scale = 29


def main():
    OUT.mkdir(exist_ok=True)
    p = pv.Plotter(off_screen=True, shape=(1, 3), window_size=(2700, 900), border=False)
    p.subplot(0, 0)
    panel(p, "front", (0.55, -1, 0.55))
    p.subplot(0, 1)
    panel(p, "back", (-0.5, 1, 0.75))
    p.subplot(0, 2)
    readings(p)
    p.screenshot(str(OUT / "layout.png"))


if __name__ == "__main__":
    main()
