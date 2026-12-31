"""Three concepts for a louder alarm box, a study beside the current model (model.scad), which this leaves alone.

    uv run python projects/halmet-piezo-pod/concepts.py            the 3D view, one tab per concept, and the numbers
    uv run python projects/halmet-piezo-pod/concepts.py pictures   the PNGs as well

X across, Y up the bulkhead, Z out from it; ``hang()`` stands that upright for the view. Every part is a closed
solid; ``Part.down`` is the side that lies on the bed, so a print pose is the part turned, never mirrored.
"""
from __future__ import annotations

import math
import sys
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import trimesh
from build123d import Axis, Box, Circle, Cylinder, Plane, Polygon, Pos, Rectangle, Rot, Vector, chamfer, extrude, fillet, make_hull

from shop.viewer import Body, Scene, write_viewer

HERE = Path(__file__).parent
OUT = HERE / "out"
VIEW = OUT / "halmet-piezo-pod_concepts_3d.html"


@dataclass
class P:
    # trigger board, from parts.md and the README
    mod_l: float = 33.8          # caliper
    mod_w: float = 16.7          # caliper
    mod_h: float = 12.0          # pencil: seller listings
    board_t: float = 1.1         # caliper, ~1.1
    pin_out: float = 2.6         # caliper
    pocket_w: float = 11.7       # caliper 11.2, with the README's relief
    pocket_l: float = 6.6        # caliper 6.1, with the README's relief
    pocket_c: float = 6.05       # caliper: pocket centre to the terminal end
    hole_pitch: float = 13.2     # pencil: scaled off a photo
    hole_e: float = 1.4          # caliper: hole centre to the far end
    # buzzer, from parts.md and the README
    bz_d: float = 29.0           # caliper
    bz_h: float = 15.0           # pencil: by eye
    ear_t: float = 4.5           # caliper
    ear_span: float = 47.4       # caliper
    ear_pitch: float = 40.0      # pencil: by eye
    ear_r: float = 3.5           # pencil: by eye
    # construction, as the current model has it
    floor: float = 2.4
    wall: float = 2.0
    plinth: float = 3.0
    rim_h: float = 1.5
    rim_t: float = 1.2
    fit: float = 0.3
    gap: float = 0.3             # cover to base, each side: pencil, loose
    pilot: float = 2.2           # M2.5 self-tapping
    ins_d: float = 4.0           # M3 x 4 heat-set insert
    ins_depth: float = 4.8
    ins_under: float = 1.4
    m3: float = 3.4
    mount_d: float = 4.5         # #8 or M4
    cable_d: float = 6.0         # pencil: no cable is on record
    # compartment shared by A and B
    w: float = 56.0              # outside
    top: float = 43.0            # shelf to the inside of the roof at the back
    term_y: float = 5.0          # shelf to the board's terminal end
    lip: float = 3.0             # the cover hangs this far below the shelf: the drip edge
    roof_drop: float = 4.0       # fall of the roof, bulkhead to front
    # A
    a_front: float = 28.5
    a_gap: float = 9.0           # shelf to the buzzer's round side
    a_lift: float = 5.0          # plate to the buzzer's back
    # B
    b_z: float = 19.5            # bulkhead to the buzzer's axis
    b_front: float = 40.5
    b_roof: float = 24.5
    # C
    c_r: float = 29.0
    c_gap: float = 9.0           # buzzer's face to the cap: its ring is then wider than the face (> d/4)
    c_hood: float = 15.0         # the hood runs from this angle over the top to its mirror
    cap_t: float = 2.4


p = P()
ORANGE, GOLD, PURPLE = "#e58a2b", "#f0c95a", "#b9a8e0"
BOARD, BUZZER, METAL, PANEL = "#2f7d4f", "#e8e8e8", "#8f969c", "#7d858f"
CABLE12, SIGNAL, LEAD = "#c0392b", "#e6c229", "#3a3a3a"


# ---------------------------------------------------------------- shapes
def block(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def rod(a, b, r):
    a, b = Vector(*a), Vector(*b)
    return extrude(Plane(a, z_dir=(b - a)) * Circle(r), (b - a).length)


def prism(yz, x0, x1):
    """A polygon drawn in (y, z), run along X. Counter-clockwise first: a clockwise face extrudes the other way."""
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(yz, [*yz[1:], yz[0]])) < 0:
        yz = yz[::-1]
    return extrude(Plane.YZ.offset(x0) * Polygon(*yz, align=None), x1 - x0)


def hull_plate(circles, t):
    sk = None
    for x, y, r in circles:
        c = Pos(x, y) * Circle(r)
        sk = c if sk is None else sk + c
    return extrude(make_hull(sk.edges()), t)


def seat(yt):
    """The board's rimmed seat on a plinth, its terminal end at ``yt`` facing down: the current model's, kept."""
    w, l = p.mod_w / 2 + p.fit, p.mod_l
    z = p.floor + p.plinth
    s = block(-w - p.rim_t, w + p.rim_t, yt - p.fit - p.rim_t, yt + l + p.fit + p.rim_t, p.floor - 0.5, z + p.rim_h)
    s -= block(-w, w, yt - p.fit, yt + l + p.fit, z, z + 9)
    s -= block(-p.pocket_w / 2, p.pocket_w / 2, yt + p.pocket_c - p.pocket_l / 2, yt + p.pocket_c + p.pocket_l / 2, p.floor, z + 1)
    return s


def pilots(yt):
    y = yt + p.mod_l - p.hole_e
    z = p.floor + p.plinth
    return rod((-p.hole_pitch / 2, y, z - 4.6), (-p.hole_pitch / 2, y, z + 1), p.pilot / 2) \
        + rod((p.hole_pitch / 2, y, z - 4.6), (p.hole_pitch / 2, y, z + 1), p.pilot / 2)


def staple(x, y):
    """Cable-tie staple, the current model's: a 5 x 1.8 tunnel under a rounded bar, the tie across, the cable along Y."""
    z = p.floor
    s = block(x - 4.1, x + 4.1, y - 1.5, y + 1.5, z - 0.5, z + 4)
    s = fillet(s.edges().filter_by(Axis.X).sort_by(Axis.Z)[-2:], 1.0)
    return s - block(x - 2.5, x + 2.5, y - 9, y + 9, z, z + 1.8)


# ---------------------------------------------------------------- the compartment A and B share
def cover_line(front, roof):
    """Outside outline of the cover in (y, z), from the back of the roof to the drip edge; ``roof`` is the z where it
    turns into the front."""
    y0 = p.top + p.wall
    y1 = y0 - p.roof_drop * (roof - p.floor) / (p.a_front - p.floor)
    return (y0, p.floor), (y1, roof), (-p.floor - p.lip, front)


def front_frame(front, roof):
    _, b, c = cover_line(front, roof)
    d = np.array(c) - np.array(b)
    n = np.array((-d[1], d[0]))              # outward normal of the front, in (y, z)
    n = n if n[1] > 0 else -n
    return np.array(b), d / np.linalg.norm(d), n / np.linalg.norm(n)


def inner_z(y, front, roof, off):
    """z of the front, ``off`` inside its outer face, at height y."""
    b, d, n = front_frame(front, roof)
    q = b - n * off
    return float(q[1] + (y - q[0]) * d[1] / d[0])


def cover(front, roof, screw_y):
    a, b, c = cover_line(front, roof)
    h = p.w / 2
    s = prism([a, b, c, (c[0], p.floor)], -h, h)
    top = sorted(s.edges().filter_by(lambda e: abs(e.tangent_at(0.5).X) < 0.1), key=lambda e: -e.center().Y)[:2]
    s = fillet(top, 3)
    s = chamfer(s.faces().sort_by(Axis((0, 0, 0), (0, *front_frame(front, roof)[2])))[-1].edges(), 0.8)
    hi = h - p.wall
    roof_in = roof - 0.3
    q1 = b[0] - p.wall - 0.1
    z_roof, z_lip = inner_z(q1, front, roof, p.wall), inner_z(c[0] - 5, front, roof, p.wall)
    cut = prism([(p.top, p.floor - 1), (q1, min(z_roof, roof_in)), (c[0] - 5, z_lip), (c[0] - 5, p.floor - 1)], -hi, hi)
    cut = fillet(sorted(cut.edges().filter_by(lambda e: abs(e.tangent_at(0.5).X) < 0.1), key=lambda e: -e.center().Y)[:2], 1)
    s -= cut
    # hook: a tongue behind the shelf's upstand
    zs = inner_z(0, front, roof, p.wall + p.gap)
    z_in = [inner_z(y, front, roof, p.wall - 0.5) for y in (3.4, 5.9)]
    s += prism([(3.4, z_in[0]), (3.4, zs - 3.2), (0.6, zs - 6.0), (0.6, zs - 7.2), (5.9, zs - 7.2), (5.9, z_in[1])], -10, 10)
    s -= prism([(6, p.floor - 1), (6, p.floor), (c[0] - 1, p.floor + 4.4), (c[0] - 1, p.floor - 1)], -h - 1, h + 1)   # heel: room to tilt on
    _, _, n = front_frame(front, roof)
    q = np.array((screw_y, inner_z(screw_y, front, roof, p.wall)))
    s -= rod((POST_X, *(q - n * 1)), (POST_X, *(q + n * 5)), p.m3 / 2)
    return s


POST_X = 20.0


def base(front, roof, screw_y, plate):
    """Back plate, shelf, rim, seat, staples, the post for the cover's one screw, and the ledge over the roof's back edge."""
    h = p.w / 2
    hi = h - p.wall - p.gap
    s = plate
    s += block(-hi, hi, -p.floor, 0, 0, inner_z(-p.floor, front, roof, p.wall + p.gap) - 1.2)
    zs = inner_z(0, front, roof, p.wall + p.gap)
    zu = inner_z(3, front, roof, p.wall + p.gap)
    s += prism([(-0.5, zs - 6.5), (0, zs - 6), (3, zs - 3), (3, zu), (0, zu), (-0.5, zu)], -hi, hi)
    yt = p.top - p.gap
    for sx in (-1, 1):
        s += block(*sorted((sx * hi, sx * (hi - 1.6))), 0, yt - 1.3, 0, p.floor + 4)
    s += block(-hi + 1, hi - 1, yt - 2.1 - 0.7, yt - 0.7, 0, p.floor + 4)
    y0 = p.top + p.wall
    s += prism([(y0 + 0.6, 0), (y0 + 0.6, p.floor), (y0 + 3.4, 7.5), (y0 + 4.6, 7.5), (y0 + 7, 0)], -h, h)
    s += seat(p.term_y) + staple(-17, 20) + staple(17, 15)
    _, _, n = front_frame(front, roof)
    q = np.array((screw_y, inner_z(screw_y, front, roof, p.wall + p.gap)))
    t = (q[1] - 1) / n[1]
    foot = q - n * t
    post = rod((POST_X, *foot), (POST_X, *q), 4)
    s += post - block(-50, 50, -99, 99, -9, 0)
    s -= rod((POST_X, *(q - n * p.ins_depth)), (POST_X, *(q + n)), p.ins_d / 2)
    return s - pilots(p.term_y)


def down_holes(zs_xs):
    s = None
    for x, z in zs_xs:
        c = rod((x, -p.floor - 1, z), (x, 3, z), p.cable_d / 2)
        s = c if s is None else s + c
    return s


# ---------------------------------------------------------------- stand-ins
def board(yt):
    z = p.floor + p.plinth
    h = p.mod_w / 2
    s = block(-h, h, yt, yt + p.mod_l, z, z + p.board_t)
    for sx in (-1, 1):
        t = block(*sorted((sx * 0.3, sx * (h - 0.2))), yt + 1, yt + 11, z + p.board_t, z + p.mod_h)
        t -= rod((sx * 4.2, yt + 3.5, z + 10), (sx * 4.2, yt + 3.5, z + 20), 1.7)
        t -= rod((sx * 4.2, yt + 8.5, z + 10), (sx * 4.2, yt + 8.5, z + 20), 1.7)
        s += t
    s += block(-6.5, 6.5, yt + 13.5, yt + 28, z + p.board_t, z + 4.5)
    s += block(-4.6, 4.6, yt + p.pocket_c - 2, yt + p.pocket_c + 2, z - p.pin_out, z + 0.1)
    y = yt + p.mod_l - p.hole_e
    for sx in (-1, 1):
        s -= rod((sx * p.hole_pitch / 2, y, z - 1), (sx * p.hole_pitch / 2, y, z + 3), 1.2)
    return s


def buzzer():
    """Back at z = 0, ears along X, leads leaving at -Y. Its sound holes are not on record, so none is drawn."""
    e = p.ear_span / 2 - p.ear_r
    s = extrude(make_hull((Circle(p.bz_d / 2) + Pos(e, 0) * Circle(p.ear_r) + Pos(-e, 0) * Circle(p.ear_r)).edges()), p.ear_t)
    s += extrude(Circle(p.bz_d / 2), p.bz_h)
    for sx in (-1, 1):
        s -= rod((sx * p.ear_pitch / 2, 0, -1), (sx * p.ear_pitch / 2, 0, 9), 1.6)
    return s


def tube(pts, r):
    """A wire: a smooth run through ``pts``."""
    pts = np.array(pts, float)
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    import pyvista as pv
    line = pv.Spline(pts, max(12, int(t[-1] / 1.5)))
    m = line.tube(radius=r, n_sides=12, capping=True).triangulate()
    return trimesh.Trimesh(m.points, m.faces.reshape(-1, 4)[:, 1:])


def screw(tip, head, r=1.5, hr=2.75, hh=2.0):
    """A screw from ``tip`` to the underside of its head."""
    t, h = np.array(tip, float), np.array(head, float)
    d = (h - t) / np.linalg.norm(h - t)
    return rod(tip, tuple(h), r) + rod(tuple(h), tuple(h + d * hh), hr)


def board_screws(yt):
    y = yt + p.mod_l - p.hole_e
    z = p.floor + p.plinth + p.board_t
    return [screw((sx * p.hole_pitch / 2, y, z - 5), (sx * p.hole_pitch / 2, y, z), 1.05, 2.2, 1.7) for sx in (-1, 1)]


# ---------------------------------------------------------------- concepts
@dataclass
class Part:
    name: str
    solid: object
    color: str
    down: tuple = (0, 0, -1)     # the side on the bed


@dataclass
class Concept:
    key: str
    name: str
    parts: list[Part]
    buzzer: object               # location of the buzzer stand-in
    board_y: float
    screws: list = field(default_factory=list)
    wires: list = field(default_factory=list)
    note: str = ""
    off: dict = field(default_factory=dict)      # part name -> how far it moves in the opened picture


def concept_a():
    h, yb = p.w / 2, -p.floor - p.a_gap - p.bz_d / 2
    e = p.ear_pitch / 2 * math.sqrt(0.5)
    plate = extrude(Pos(0, (p.top + p.wall + 5 - p.floor) / 2) * Rectangle(p.w, p.top + p.wall + 5 + p.floor), p.floor)
    y_hi, y_lo = p.top + p.wall + 5 + 5.5, yb - p.bz_d / 2 - 9
    plate += hull_plate([(-h + 3, 0, 3), (h - 3, 0, 3), (-e, yb + e, 6), (e, yb - e, 6), (0, y_lo, 5.5)], p.floor)
    plate += hull_plate([(-10, p.top, 3), (10, p.top, 3), (0, y_hi, 5.5)], p.floor)
    zb = p.floor + p.a_lift
    for sx in (-1, 1):
        plate += rod((sx * -e, yb + sx * e, 0), (sx * -e, yb + sx * e, zb), p.ins_d / 2 + 1.8)
        plate += rod((sx * 8, yb + sx * 8, 0), (sx * 8, yb + sx * 8, zb), 2.5)
    s = base(p.a_front, p.a_front, 33, plate)
    for sx in (-1, 1):
        s -= rod((sx * -e, yb + sx * e, zb - p.ins_depth), (sx * -e, yb + sx * e, zb + 1), p.ins_d / 2)
    for y in (y_hi, y_lo):
        s -= rod((0, y, -1), (0, y, 9), p.mount_d / 2)
    s -= down_holes([(-20.9, 7.0), (-20.9, 15.0), (20.0, 9.0)])
    bz = Pos(0, yb, zb) * Rot(0, 0, 135)
    zf = p.a_front
    screws = [screw((sx * -e, yb + sx * e, zb - 4), (sx * -e, yb + sx * e, zb + p.ear_t)) for sx in (-1, 1)]
    screws += [screw((POST_X, 33, zf - 8), (POST_X, 33, zf)), *board_screws(p.term_y)]
    r = p.bz_d / 2 * math.sqrt(0.5)
    wires = [("boat 12 V", [(-21, yb - 34, 5), (-21, yb - 5, 6), (-20.9, 0, 7), (-18, 12, 8), (-17, 20, 8.5), (-14, 24, 10), (-12, 18, 11), (-9, 11, 10.5)], 2.4, CABLE12),
             ("signal", [(-27, yb - 34, 4), (-25, yb - 5, 8), (-21, -4, 15), (-20.5, 8, 15), (-20, 26, 12), (-15, 38, 9), (-4, 38, 8)], 1.2, SIGNAL),
             ("buzzer leads", [(r - 1, yb + r - 1, zb + 2), (r + 4, yb + r + 4, zb + 2), (19.5, -5, 9), (20, 2, 9), (17, 15, 8), (14, 17, 9), (9, 11, 10.5)], 1.1, LEAD)]
    return Concept("A", "A  out the front", [Part("base", s, ORANGE), Part("cover", cover(zf, zf, 33), GOLD, (0, 0, 1))],
                   bz, p.term_y, screws, wires, off={"cover": (64, -4, 12)},
                   note="buzzer in the open under the board's box; sound leaves forward and to every side")


def concept_b():
    h = p.w / 2
    y1 = p.top + p.wall + 5
    plate = extrude(Pos(0, (y1 - p.floor) / 2) * Rectangle(p.w, y1 + p.floor), p.floor)
    plate = fillet(plate.edges().filter_by(Axis.Z), 2)
    plate += hull_plate([(-h - 6.5, 22, 5.5), (h + 6.5, 22, 5.5), (-h + 3, 12, 3), (h - 3, 12, 3), (-h + 3, 32, 3), (h - 3, 32, 3)], p.floor)
    s = base(p.b_front, p.b_roof, 33, plate)
    e, z = p.ear_pitch / 2, p.b_z
    t = p.ins_depth + p.ins_under - p.floor
    for sx in (-1, 1):
        s += prism([(-0.5, z - 4 - t - 0.5), (t, z - 4), (t, z + 4), (-0.5, z + 4)], *sorted((sx * e - 4, sx * e + 4)))
        s -= rod((sx * e, -p.floor - 1, z), (sx * e, -p.floor + p.ins_depth, z), p.ins_d / 2)
        s -= rod((sx * (h + 6.5), 22, -1), (sx * (h + 6.5), 22, 9), p.mount_d / 2)
    s -= down_holes([(-13.7, 6.6), (-20.9, 6.6), (16.5, 6.6)])
    bz = Pos(0, -p.floor, z) * Rot(90, 0, 0)
    _, _, n = front_frame(p.b_front, p.b_roof)
    q = np.array((33, inner_z(33, p.b_front, p.b_roof, 0)))
    screws = [screw((sx * e, -p.floor + 4, z), (sx * e, -p.floor - p.ear_t, z)) for sx in (-1, 1)]
    screws += [screw((POST_X, *(q - n * 8)), (POST_X, *q)), *board_screws(p.term_y)]
    wires = [("boat 12 V", [(-22, -55, 4), (-21.5, -25, 5), (-20.9, 0, 6.6), (-18, 12, 8), (-17, 20, 8.5), (-14, 24, 10), (-12, 18, 11), (-9, 11, 10.5)], 2.4, CABLE12),
             ("signal", [(-15, -55, 3), (-14, -25, 3), (-13.7, 0, 6.6), (-15, 10, 14), (-18, 26, 12), (-14, 38, 9), (-4, 38, 8)], 1.2, SIGNAL),
             ("buzzer leads", [(0, -p.floor - 2.2, z - 14), (5, -p.floor - 3.4, 3.6), (13, -p.floor - 3.2, 4.8), (16.5, 2, 6.6), (17, 15, 8), (14, 17, 9), (9, 11, 10.5)], 1.1, LEAD)]
    return Concept("B", "B  out the bottom", [Part("base", s, ORANGE), Part("cover", cover(p.b_front, p.b_roof, 33), GOLD, (0, *n))],
                   bz, p.term_y, screws, wires, off={"cover": (64, -4, 12)},
                   note="buzzer hangs face down under the board's box; sound leaves down and to every side")


def concept_c():
    R, r_in = p.c_r, p.c_r - p.wall
    z_deck = p.floor + p.plinth + p.mod_h + 1.6
    yt = -p.mod_l / 2
    s = Pos(0, 0, z_deck / 2) * Cylinder(R, z_deck) - Pos(0, 0, p.floor + 20) * Cylinder(r_in, 40)
    y_tab = R + 7
    s += hull_plate([(-9, 24, 2), (9, 24, 2), (0, y_tab, 5.5)], 3) + hull_plate([(-9, -24, 2), (9, -24, 2), (0, -y_tab, 5.5)], 3)
    s -= rod((0, y_tab, -1), (0, y_tab, 9), p.mount_d / 2) + rod((0, -y_tab, -1), (0, -y_tab, 9), p.mount_d / 2)
    s += seat(yt) + staple(-17, 6) + staple(17, 2)
    s -= pilots(yt)
    for x in (-10.8, -18.0):
        s -= rod((x, -40, 6.6), (x, -19, 6.6), p.cable_d / 2)
    zr = z_deck - 2.5
    s -= ring_ridge(r_in - 0.5, 1.4, zr, 60)
    z_s = z_deck - 4.6
    s -= rod((0, -40, z_s), (0, -24, z_s), p.m3 / 2)

    front = z_deck + p.floor
    e = p.ear_pitch / 2
    ro = r_in - p.gap
    d = Pos(0, 0, z_deck + p.floor / 2) * Cylinder(R, p.floor)
    d = chamfer(d.edges().sort_by(Axis.Z)[-1], 0.8)
    d += Pos(0, 0, z_deck - 2) * (Cylinder(ro, 4.2) - Cylinder(ro - 1.6, 5))
    d += ring_ridge(ro - 0.4, 1.2, zr, 50)
    z0 = front - p.ins_depth - 1
    for sx in (-1, 1):
        d += rod((sx * e, 0, z0), (sx * e, 0, front - 1), p.ins_d / 2 + 1.6)
    for sx in (-1, 1):
        d -= rod((sx * e, 0, z0 - 1), (sx * e, 0, front + 1), p.ins_d / 2)     # through: a blind end would print as a flat roof
    d += block(-4, 4, -25.8, -19.4, z_s - 3.6, z_deck + 0.5)
    d -= rod((0, -30, z_s), (0, -25.8 + p.ins_depth, z_s), p.ins_d / 2)
    d -= rod((9.5, -17.2, z_deck - 1), (9.5, -17.2, front + 1), 2.8)

    z_face = front + p.bz_h
    z_cap = z_face + p.c_gap
    rc = R - 1
    c = Pos(0, 0, z_cap + p.cap_t / 2) * Cylinder(rc, p.cap_t)
    c = chamfer(c.edges().sort_by(Axis.Z)[-1], 0.8)
    a = math.radians(p.c_hood)
    z_h0 = front + p.gap
    hood = Pos(0, 0, (z_h0 + z_cap + 0.5) / 2) * (Cylinder(rc, z_cap + 0.5 - z_h0) - Cylinder(rc - 1.8, 99))
    wedge = [(0, 0), (99 * math.cos(a), 99 * math.sin(a)), (99, 120), (-99, 120), (-99 * math.cos(a), 99 * math.sin(a))]
    c += hood & extrude(Plane.XY * Polygon(*wedge, align=None), 99)
    z_ear = front + p.ear_t
    for sx in (-1, 1):
        c += rod((sx * e, 0, z_ear), (sx * e, 0, z_cap + 0.5), 4)
    for sx in (-1, 1):
        c -= rod((sx * e, 0, z_ear - 1), (sx * e, 0, z_cap + 9), p.m3 / 2)
    z_out = z_cap + p.cap_t
    screws = [screw((sx * e, 0, front - 4), (sx * e, 0, z_out)) for sx in (-1, 1)]
    screws += [screw((0, -22, z_s), (0, -R, z_s)), *board_screws(yt)]
    wires = [("boat 12 V", [(-19, -62, 4), (-18.5, -40, 5), (-18, -18, 6.6), (-18, -4, 8), (-17, 6, 8.5), (-14, 10, 10), (-12, 2, 11), (-9, -8, 10.5)], 2.4, CABLE12),
             ("signal", [(-11, -62, 3), (-11, -40, 5), (-10.8, -22, 7), (-14, -8, 13), (-21, 6, 12), (-14, 18, 9), (-4, 17, 8)], 1.2, SIGNAL),
             ("buzzer leads", [(2, -p.bz_d / 2, front + 2), (6, -17, front + 2), (9.5, -17.2, front - 2), (14, -14, 15), (18, 0, 9), (14, 0, 9), (9, -9, 10.5)], 1.1, LEAD)]
    return Concept("C", "C  out the sides", [Part("base", s, ORANGE), Part("front", d, GOLD, (0, 0, 1)), Part("cap", c, PURPLE, (0, 0, 1))],
                   Pos(0, 0, front), yt, screws, wires, off={"front": (0, 0, 26), "cap": (0, 0, 60)},
                   note="buzzer faces a splash cap; sound turns and leaves at the sides and below")


def ring_ridge(r, d, z, deg):
    """A 45-degree ridge round the top of a ring: base radius ``r``, height ``d``, over ``deg`` centred on +Y."""
    from build123d import revolve
    prof = Plane.XZ * Polygon((r - 1, z - d), (r, z - d), (r + d, z), (r, z + d), (r - 1, z + d), align=None)
    s = revolve(prof, Axis.Z, deg)
    ang = [math.degrees(math.atan2(v.Y, v.X)) for v in s.vertices()]     # wherever the revolve went, centre it on +Y
    return Rot(0, 0, 90 - (min(ang) + max(ang)) / 2) * s


# ---------------------------------------------------------------- meshes
def mesh(solid, tol=0.04, ang=0.15) -> trimesh.Trimesh:
    if isinstance(solid, trimesh.Trimesh):
        return solid.copy()
    v, f = solid.tessellate(tol, ang)
    m = trimesh.Trimesh([tuple(q) for q in v], f, process=False)
    m.merge_vertices(digits_vertex=5)
    m.update_faces(m.nondegenerate_faces())
    return m


TURN = trimesh.transformations.rotation_matrix(math.pi / 2, (1, 0, 0))


def hang(m):
    """Bulkhead coordinates to the view's: upright, out from the bulkhead toward -Y."""
    return m.copy().apply_transform(TURN)


def print_pose(part: Part) -> trimesh.Trimesh:
    m = mesh(part.solid)
    m.apply_transform(trimesh.geometry.align_vectors(np.array(part.down, float), (0, 0, -1)))
    m.apply_translation((0, 0, -m.bounds[0][2]))
    return m


def overhangs(m: trimesh.Trimesh, limit=47.0):
    """Faces off the bed leaning more than ``limit`` from vertical: (area, largest flat run's faces)."""
    down = -m.face_normals[:, 2]
    bad = (down > math.sin(math.radians(limit))) & (m.triangles_center[:, 2] > 0.05)
    return bad


def concepts() -> list[Concept]:
    return [concept_a(), concept_b(), concept_c()]


def today():
    """The current box and lid, from its committed meshes."""
    b = trimesh.load(OUT / "halmet-piezo-pod_scad.stl", force="mesh")
    lid = trimesh.load(OUT / "halmet-piezo-pod_lid.stl", force="mesh")
    lid.apply_transform(trimesh.transformations.rotation_matrix(math.pi, (0, 1, 0)))
    lid.apply_translation((0, 0, 30.4 - lid.bounds[1][2]))
    bz = mesh(Pos(0, 0, 18.4) * Rot(0, 0, 131) * buzzer())
    return b, lid, bz


# ---------------------------------------------------------------- how open the buzzer is
def hits(m: trimesh.Trimesh, o: np.ndarray, d: np.ndarray, far=400.0) -> np.ndarray:
    """Does each ray meet the mesh within ``far``? Plain Moller-Trumbore, in chunks."""
    a = m.triangles[:, 0]
    e1, e2 = m.triangles[:, 1] - a, m.triangles[:, 2] - a
    out = np.zeros(len(o), bool)
    for i in range(0, len(o), 256):
        oo, dd = o[i:i + 256, None], d[i:i + 256, None]
        pv = np.cross(dd, e2[None])
        det = (e1[None] * pv).sum(-1)
        with np.errstate(divide="ignore", invalid="ignore"):
            inv = 1 / det
            tv = oo - a[None]
            u = (tv * pv).sum(-1) * inv
            qv = np.cross(tv, e1[None])
            v = (dd * qv).sum(-1) * inv
            t = (e2[None] * qv).sum(-1) * inv
            out[i:i + 256] = ((np.abs(det) > 1e-12) & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-4) & (t < far)).any(1)
    return out


def openness(plastic: trimesh.Trimesh, to_place, n=1500, seed=1):
    """From random points on the buzzer's face and on its round side above the ear flange: the share of outward
    directions that leave in a straight line without meeting plastic, the buzzer itself or the bulkhead. Geometry, not
    loudness: sound also goes round corners and bounces."""
    rng = np.random.default_rng(seed)
    T = np.array(to_place, float)
    r = p.bz_d / 2
    th = rng.uniform(0, 2 * math.pi, n)
    rr = r * np.sqrt(rng.uniform(0, 1, n))
    face = np.c_[rr * np.cos(th), rr * np.sin(th), np.full(n, p.bz_h + 0.02)], np.tile((0.0, 0, 1), (n, 1))
    zz = rng.uniform(p.ear_t, p.bz_h, n)
    side_n = np.c_[np.cos(th), np.sin(th), np.zeros(n)]
    side = np.c_[side_n[:, :2] * (r + 0.02), zz], side_n
    wall = trimesh.creation.box((800, 800, 2), trimesh.transformations.translation_matrix((0, 0, -1)))
    own = mesh(buzzer()).apply_transform(T)
    solid = trimesh.util.concatenate([plastic, wall, own])
    out = {}
    for key, (o, nrm) in (("face", face), ("side", side)):
        d = rng.normal(size=(n, 3))
        d /= np.linalg.norm(d, axis=1)[:, None]
        d *= np.sign((d * nrm).sum(1))[:, None]
        o2, d2 = o @ T[:3, :3].T + T[:3, 3], d @ T[:3, :3].T
        out[key] = 1 - hits(solid, o2, d2).mean()
    return out


def matrix(loc) -> np.ndarray:
    t = loc.wrapped.Transformation()
    return np.array([[t.Value(i, j) for j in range(1, 5)] for i in range(1, 4)] + [[0, 0, 0, 1]])


def numbers():
    rows = []
    b, lid, _ = today()
    both = trimesh.util.concatenate([b, lid])
    rows.append(("today", both.extents, b.volume + lid.volume, openness(both, matrix(Pos(0, 0, 18.4) * Rot(0, 0, 131)))))
    rows.append(("bare", mesh(buzzer()).extents, 0.0, openness(trimesh.creation.box((1, 1, 1), trimesh.transformations.translation_matrix((0, 0, -900))),
                                                              np.eye(4))))
    for c in concepts():
        ms = [mesh(q.solid) for q in c.parts]
        every = trimesh.util.concatenate([*ms, mesh(c.buzzer * buzzer())])
        rows.append((c.key, every.extents, sum(m.volume for m in ms), openness(trimesh.util.concatenate(ms), matrix(c.buzzer))))
    print(f"{'':6s} {'W x H x D':>20s} {'plastic':>9s} {'face clear':>11s} {'side clear':>11s}")
    for k, ext, vol, o in rows:
        print(f"{k:6s} {ext[0]:6.1f} x{ext[1]:6.1f} x{ext[2]:5.1f} {vol / 1000:6.1f} cm3 {o['face']:10.0%} {o['side']:10.0%}")
    r = p.bz_d / 2
    face, side = math.pi * r * r, 2 * math.pi * r * (p.bz_h - p.ear_t)
    mouth = (360 - (180 - 2 * p.c_hood)) / 360 * 2 * math.pi * (p.c_r - 1) * (p.bz_h + p.c_gap) - 2 * 8 * (p.bz_h - p.ear_t + p.c_gap)
    print(f"buzzer face {face:.0f} mm2, round side {side:.0f} mm2; today {face + side * 3 / (p.bz_h - p.ear_t):.0f} of {face + side:.0f} stands outside the box")
    print(f"C: ring between the face's edge and the cap {2 * math.pi * r * p.c_gap:.0f} mm2; mouth at the cap's rim, less the hood and posts, {mouth:.0f} mm2")
    return rows


# ---------------------------------------------------------------- view
def bodies(c: Concept) -> list[Body]:
    out = [Body(q.name, hang(mesh(q.solid)), q.color) for q in c.parts]
    out += [Body("buzzer", hang(mesh(c.buzzer * buzzer())), BUZZER), Body("trigger board", hang(mesh(board(c.board_y))), BOARD)]
    out.append(Body("screws", hang(trimesh.util.concatenate([mesh(s) for s in c.screws])), METAL))
    out += [Body(n, hang(tube(pts, r)), col) for n, pts, r, col in c.wires]
    return out


def view() -> Path:
    panel = Body("bulkhead", hang(trimesh.creation.box((120, 160, 6), trimesh.transformations.translation_matrix((0, 0, -3)))), PANEL)
    scenes = []
    looks = {"front": ((0, -15, 5), (0, -210, 5)), "from below": ((0, -15, 0), (70, -130, -130)), "side": ((0, -15, 5), (220, -15, 5))}
    for c in concepts():
        scenes.append(Scene(c.name, [*bodies(c), panel], looks, c.note))
    b, lid, bz = today()
    scenes.append(Scene("today's box", [Body("box", hang(b), ORANGE), Body("lid", hang(lid), GOLD), Body("buzzer", hang(bz), BUZZER), panel],
                        looks, "the current model, for comparison: 3 mm of the buzzer stands out"))
    return write_viewer(VIEW, "halmet-piezo-pod: concepts", scenes=scenes)


if __name__ == "__main__":
    numbers()
    print(view())
    if "pictures" in sys.argv[1:]:
        sys.path.insert(0, str(HERE))
        import concept_pictures

        concept_pictures.main()
