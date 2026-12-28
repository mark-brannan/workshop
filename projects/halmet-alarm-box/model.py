"""The HALMET's alarm box: the trigger board under a cover, the buzzer hung face down below it in the open.

Two printed parts. The base stays on the bulkhead and carries everything: the board on its seat, the buzzer under the
shelf, the cable-tie staples and the post for the cover's screw. The cover hooks on the shelf's front edge, tilts home
and takes one M3 screw.

X across, Y up the bulkhead, Z out from it; the origin is on the bulkhead, under the middle of the board, at the
shelf's upper face. A print pose is the part turned, never mirrored.

    uv run python -m shop.build projects/halmet-alarm-box     the STLs, the 3MFs, the pictures and the 3D views
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import trimesh
from build123d import Axis, Box, Circle, Plane, Polygon, Pos, Rectangle, Rot, Vector, chamfer, extrude, fillet, make_hull

HERE = Path(__file__).parent
OUT = HERE / "out"
NAME = "halmet-alarm-box"


@dataclass(frozen=True)
class Params:
    # trigger board: parts.md, and halmet-piezo-pod's README for the rest
    mod_l: float = 33.8          # caliper
    mod_w: float = 16.7          # caliper
    mod_h: float = 12.0          # pencil: seller listings
    board_t: float = 1.1         # caliper, ~1.1
    pin_out: float = 2.6         # caliper: terminal pins below the board
    pocket_w: float = 11.7       # caliper 11.2, and 0.25 a side
    pocket_l: float = 6.6        # caliper 6.1, and 0.25 a side
    pocket_c: float = 6.05       # caliper: pocket centre to the board's terminal end
    hole_pitch: float = 13.2     # pencil: scaled off a photo
    hole_e: float = 1.4          # caliper: hole centre to the board's far end
    # buzzer: parts.md
    bz_d: float = 29.0           # caliper
    bz_h: float = 15.0           # pencil: by eye
    ear_t: float = 4.5           # caliper
    ear_span: float = 47.4       # caliper
    ear_pitch: float = 40.0      # pencil: by eye
    ear_r: float = 3.5           # pencil: by eye
    # walls and fits
    floor: float = 2.4           # back plate and shelf
    wall: float = 2.0            # cover
    gap: float = 0.3             # cover to base, each side: pencil, loose
    fit: float = 0.3             # board to its rim, each side
    # board seat
    term_y: float = 5.0          # shelf to the board's terminal end
    plinth: float = 3.0
    rim_h: float = 1.5
    rim_t: float = 1.2
    pilot: float = 2.2           # M2.5 self-tapping
    pilot_l: float = 4.6         # below the board's seat
    # fasteners
    ins_d: float = 4.0           # M3 x 4 heat-set insert, its maker's hole
    ins_l: float = 4.8           # the buzzer's: insert and room for melt
    ins_under: float = 1.4       # plastic past the end of the buzzer's insert holes
    post_l: float = 8.0          # the cover screw's hole: deep enough that no M3 x 8 bottoms out
    m3: float = 3.4
    mount_d: float = 4.5         # #8 or M4
    # outside
    w: float = 56.0
    roof_y: float = 45.0         # the roof's back edge
    roof_z: float = 24.5         # where the roof turns into the front
    roof_slope: float = 0.15     # fall per mm out from the bulkhead
    front_z: float = 40.5        # the front's lower edge
    lip: float = 3.0             # the cover hangs this far below the shelf: the drip edge
    round_out: float = 3.0       # roof's edges, outside; inside is this less the wall
    # placing
    bz_z: float = 19.5           # bulkhead to the buzzer's axis
    post_x: float = 19.0
    post_y: float = 33.0
    tab_x: float = 34.5          # mounting screws, each side
    tab_y: float = 22.0
    cable_d: float = 6.0         # pencil: no cable is on record
    cable_z: float = 6.6
    cable_x: tuple = (-20.6, -13.4, 16.5)            # boat 12 V, signal, buzzer leads
    ties: tuple = ((-17.0, 20.0), (17.0, 15.0))      # staples: 12 V and signal, buzzer leads
    tie_span: float = 5.0        # staple's tunnel, for ties up to 4.8 wide
    tie_gap: float = 1.8


p = Params()
SEAT_Z = p.floor + p.plinth                  # the board's underside
RIM_Z = SEAT_Z + p.rim_h                     # top of the board's rim, and of the low wall round the plate
IN_X = p.w / 2 - p.wall - p.gap              # the base's half width inside the cover
HOLE_Y = p.term_y + p.mod_l - p.hole_e       # the board's two screws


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
    edges = [e for x, y, r in circles for e in (Pos(x, y) * Circle(r)).edges()]
    return extrude(make_hull(edges), t)


# ---------------------------------------------------------------- the cover's outline, in (y, z)
BACK = np.array((p.roof_y, p.floor))
TURN = np.array((p.roof_y - p.roof_slope * (p.roof_z - p.floor), p.roof_z))
LIP = np.array((-p.floor - p.lip, p.front_z))
N_ROOF = np.array((1.0, p.roof_slope)) / math.hypot(1, p.roof_slope)
_d = LIP - TURN
N_FRONT = np.array((_d[1], -_d[0])) / np.linalg.norm(_d)          # outward: up and out
FRONT_LEAN = math.degrees(math.atan2(N_FRONT[0], N_FRONT[1]))     # the front's lean back from the bulkhead's own plane


def front_z(y, off=0.0):
    """z of the front, ``off`` in from its outer face, at height y."""
    return float(TURN[1] - (off + N_FRONT[0] * (y - TURN[0])) / N_FRONT[1])


def roof_y(z, off=0.0):
    """y of the roof, ``off`` in from its outer face, at z."""
    return float(TURN[0] - (off + N_ROOF[1] * (z - TURN[1])) / N_ROOF[0])


def on_front(y, off=0.0):
    """The point (y, z) that lies ``off`` in, square to the front, from its outer face's point at height y."""
    return np.array((y, front_z(y))) - N_FRONT * off


SCREW = tuple(float(v) for v in (0, *N_FRONT))       # the cover screw's axis, outward


def post_point(off):
    return (p.post_x, *on_front(p.post_y, off))


# ---------------------------------------------------------------- printed parts, as mounted
def cover():
    h, y_lip = p.w / 2, float(LIP[0])
    s = prism([tuple(BACK), tuple(TURN), tuple(LIP), (y_lip, p.floor)], -h, h)

    def roof_edges(q):
        """The roof's two front corners' edges along X: roof to front, roof to back."""
        return sorted(q.edges().filter_by(lambda e: abs(e.tangent_at(0.5).X) > 0.9), key=lambda e: -e.center().Y)

    turn = min(roof_edges(s), key=lambda e: math.dist((e.center().Y, e.center().Z), TURN))
    s = fillet(turn, p.round_out)
    sides = [e for e in s.edges() if abs(e.tangent_at(0.5).X) < 0.1 and abs(abs(e.center().X) - h) < 1e-6
             and e.center().Z > p.floor + 0.1 and e.center().Y > y_lip + 0.1]
    s = chamfer(sides, 0.8)                                       # the front's and the roof's side edges, for the hand

    hi = h - p.wall
    z = np.linalg.solve(np.array((N_ROOF, N_FRONT)), (N_ROOF @ TURN - p.wall, N_FRONT @ TURN - p.wall))
    y_open = y_lip - 5
    cut = prism([(roof_y(p.floor - 1, p.wall), p.floor - 1), tuple(z), (y_open, front_z(y_open, p.wall)), (y_open, p.floor - 1)], -hi, hi)
    turn = min(roof_edges(cut), key=lambda e: math.dist((e.center().Y, e.center().Z), z))
    s -= fillet(turn, p.round_out - p.wall)

    # hook: a tongue from the front, over the shelf's upstand and down behind it
    zs = front_z(0, p.wall + p.gap)
    s += prism([(3.4, front_z(3.4, p.wall - 0.5)), (3.4, zs - 3.2), (0.6, zs - 6.0), (0.6, zs - 7.2), (5.9, zs - 7.2),
                (5.9, front_z(5.9, p.wall - 0.5))], -10, 10)
    s -= prism([(6, p.floor - 1), (6, p.floor), (y_lip - 1, p.floor + 4.4), (y_lip - 1, p.floor - 1)], -h - 1, h + 1)     # heel: room to tilt
    return s - rod(post_point(p.wall + 1), post_point(-5), p.m3 / 2)


def seat():
    """The board's rimmed seat on a plinth, terminal end down, with a pocket for the terminals' pins."""
    x, y0, y1 = p.mod_w / 2 + p.fit, p.term_y - p.fit, p.term_y + p.mod_l + p.fit
    s = block(-x - p.rim_t, x + p.rim_t, y0 - p.rim_t, y1 + p.rim_t, 0, RIM_Z)
    s -= block(-x, x, y0, y1, SEAT_Z, RIM_Z + 1)
    c = p.term_y + p.pocket_c
    return s - block(-p.pocket_w / 2, p.pocket_w / 2, c - p.pocket_l / 2, c + p.pocket_l / 2, p.floor, RIM_Z)


def staple(x, y):
    """Cable-tie staple. The cable runs along Y on top; the tie goes through the tunnel along X and round both."""
    long, tall, top = p.tie_span / 2 + 1.6, p.floor + p.tie_gap + 2.2, 1.0
    s = block(x - 1.5, x + 1.5, y - long, y + long, 1, tall)
    s = fillet(s.edges().filter_by(Axis.Y).sort_by(Axis.Z)[-2:], top)
    return s - block(x - 9, x + 9, y - p.tie_span / 2, y + p.tie_span / 2, p.floor, p.floor + p.tie_gap)


def base():
    h, y_roof = p.w / 2, p.roof_y
    plate = extrude(Pos(0, (y_roof + 5 - p.floor) / 2) * Rectangle(p.w, y_roof + 5 + p.floor), p.floor)
    plate = fillet(plate.edges().filter_by(Axis.Z).sort_by(Axis.Y)[:2], 2)
    s = plate + hull_plate([(sx * p.tab_x, p.tab_y, 5.5) for sx in (-1, 1)]
                           + [(sx * (h - 3), p.tab_y + dy, 3) for sx in (-1, 1) for dy in (-10, 10)], p.floor)
    # shelf, and the upstand along its front edge that the cover hooks behind
    g = p.wall + p.gap
    s += prism([(-p.floor, 0), (0, 0), (0, front_z(0, g)), (-p.floor, front_z(-p.floor, g))], -IN_X, IN_X)
    zs = front_z(0, g)
    s += prism([(-0.5, zs - 6.5), (3, zs - 3), (3, front_z(3, g)), (-0.5, front_z(-0.5, g))], -IN_X, IN_X)
    # a low wall inside the cover's back edge: it keeps the cover from sliding, and drips from creeping in
    y_rim = roof_y(p.floor, g + p.roof_slope * (RIM_Z - p.floor))
    for sx in (-1, 1):
        s += block(*sorted((sx * IN_X, sx * (IN_X - 1.6))), -0.5, y_rim, 0, RIM_Z)
    s += block(-IN_X, IN_X, p.term_y + p.mod_l + p.fit + 0.2, y_rim, 0, RIM_Z)
    # ledge over the roof's back edge: water off the bulkhead falls on the roof, in front of the joint
    s += prism([(y_roof + 0.6, 0), (y_roof + 0.6, p.floor), (y_roof + 3.4, 7.5), (y_roof + 4.6, 7.5), (y_roof + 7, 0)], -h, h)
    s += seat()
    for x, y in p.ties:
        s += staple(x, y)
    # post for the cover's screw, square to the front
    top = np.array(post_point(p.wall + p.gap))
    foot = top - np.array(SCREW) * (top[2] - 1) / SCREW[2]
    s += rod(tuple(foot), tuple(top), p.ins_d / 2 + 2) - block(-99, 99, -99, 99, -9, 0)
    s -= rod(post_point(p.wall + p.gap + p.post_l), post_point(p.wall - 1), p.ins_d / 2)
    # the buzzer's two insert holes, from below, each in a boss on the shelf
    e, t = p.ear_pitch / 2, p.ins_l + p.ins_under - p.floor
    for sx in (-1, 1):
        s += prism([(-0.5, p.bz_z - 4 - t - 0.5), (t, p.bz_z - 4), (t, p.bz_z + 4), (-0.5, p.bz_z + 4)], sx * e - 4, sx * e + 4)
        s -= rod((sx * e, -p.floor - 1, p.bz_z), (sx * e, -p.floor + p.ins_l, p.bz_z), p.ins_d / 2)
        s -= rod((sx * p.tab_x, p.tab_y, -1), (sx * p.tab_x, p.tab_y, 9), p.mount_d / 2)
        s -= rod((sx * p.hole_pitch / 2, HOLE_Y, SEAT_Z - p.pilot_l), (sx * p.hole_pitch / 2, HOLE_Y, RIM_Z), p.pilot / 2)
    for x in p.cable_x:
        s -= rod((x, -p.floor - 1, p.cable_z), (x, 1, p.cable_z), p.cable_d / 2)
    return s


# ---------------------------------------------------------------- stand-ins, as mounted
def board():
    z, h, y0 = SEAT_Z, p.mod_w / 2, p.term_y
    s = block(-h, h, y0, y0 + p.mod_l, z, z + p.board_t)
    for sx in (-1, 1):
        t = block(*sorted((sx * 0.3, sx * (h - 0.2))), y0 + 1, y0 + 11, z + p.board_t, z + p.mod_h)
        for dy in (3.5, 8.5):
            t -= rod((sx * 4.2, y0 + dy, z + 10), (sx * 4.2, y0 + dy, z + 20), 1.7)
        s += t
    s += block(-6.5, 6.5, y0 + 13.5, y0 + 28, z + p.board_t, z + 4.5)
    pin_w, pin_l = (p.pocket_w - 0.5) / 2, (p.pocket_l - 0.5) / 2
    s += block(-pin_w, pin_w, y0 + p.pocket_c - pin_l, y0 + p.pocket_c + pin_l, z - p.pin_out, z + 0.1)
    for sx in (-1, 1):
        s -= rod((sx * p.hole_pitch / 2, HOLE_Y, z - 1), (sx * p.hole_pitch / 2, HOLE_Y, z + 3), 1.3)
    return s


BUZZER_AT = Pos(0, -p.floor, p.bz_z) * Rot(90, 0, 0)     # back against the shelf, face down, leads toward the bulkhead


def buzzer():
    """Its sound holes are not on record, so none is drawn."""
    e = p.ear_span / 2 - p.ear_r
    s = hull_plate([(0, 0, p.bz_d / 2), (e, 0, p.ear_r), (-e, 0, p.ear_r)], p.ear_t) + extrude(Circle(p.bz_d / 2), p.bz_h)
    for sx in (-1, 1):
        s -= rod((sx * p.ear_pitch / 2, 0, -1), (sx * p.ear_pitch / 2, 0, 9), 1.6)
    return BUZZER_AT * s


def screw(tip, head, r=1.5, hr=2.75, hh=2.0):
    """A screw from ``tip`` to the underside of its head."""
    t, h = np.array(tip, float), np.array(head, float)
    d = (h - t) / np.linalg.norm(h - t)
    return rod(tuple(t), tuple(h), r) + rod(tuple(h), tuple(h + d * hh), hr)


def cover_screw():
    return screw(post_point(8), post_point(0))                                    # M3 x 8


def buzzer_screws():
    y = -p.floor - p.ear_t
    return [screw((sx * p.ear_pitch / 2, y + 8, p.bz_z), (sx * p.ear_pitch / 2, y, p.bz_z)) for sx in (-1, 1)]      # M3 x 8


def board_screws():
    z = SEAT_Z + p.board_t
    return [screw((sx * p.hole_pitch / 2, HOLE_Y, z - 5), (sx * p.hole_pitch / 2, HOLE_Y, z), 1.05, 2.2, 1.7) for sx in (-1, 1)]     # M2.5 x 5


# ---------------------------------------------------------------- print poses and the fit gauge
COVER_TURN = 180 + FRONT_LEAN                # about X: lays the front on the bed


def printed(solid, turn=0.0):
    """A part turned about X and set down on the bed, its lower left corner at the origin."""
    s = Rot(turn, 0, 0) * solid
    lo = s.bounding_box().min
    return Pos(-lo.X, -lo.Y, -lo.Z) * s


def row(parts: dict, space=8.0):
    """Print-posed parts side by side along X, each labelled with its name."""
    out, x = [], 0.0
    for name, s in parts.items():
        s = Pos(x, 0, 0) * s
        s.label = name
        out.append(s)
        x = s.bounding_box().max.X + space
    return out


GAUGE_Y = 12.5                               # the shelf's and the hook's slices reach this far up


def gauges(b, c):
    """What the full print would otherwise be the first to try, sliced from the two parts as mounted:
    the board's seat and holes; the shelf with the buzzer's holes, the cable holes and the hook's half; the hook's other half;
    the end of the post with its insert hole, stood on its cut; the cover round its screw hole."""
    post, disc = p.wall + p.gap, 6.5
    return {"gauge-board-seat": (b & block(-12, 12, 1, p.roof_y - 1, -1, RIM_Z + 1), 0.0),
            "gauge-shelf": (b & block(-p.w / 2, p.w / 2, -9, GAUGE_Y, -1, 99), 0.0),
            "gauge-cover-hook": (c & block(-p.w, p.w, -9, GAUGE_Y, -1, 99), COVER_TURN),
            "gauge-post": (b & rod(post_point(post + p.post_l + 2), post_point(post - 1), disc), FRONT_LEAN),
            "gauge-cover-screw": (c & rod(post_point(p.wall + 0.5), post_point(-1), disc), COVER_TURN)}


def mesh(solid, tol=0.01, ang=0.1) -> trimesh.Trimesh:
    v, f = solid.tessellate(tol, ang)
    m = trimesh.Trimesh([tuple(q) for q in v], f, process=False)
    m.merge_vertices(digits_vertex=5)
    m.update_faces(m.nondegenerate_faces())
    return m


def write_3mf(parts, path):
    """One 3MF, one named object a part, byte for byte the same while the geometry is."""
    from build123d import Mesher
    from shop import slicer3mf

    before = slicer3mf.read_existing(path)
    m = Mesher()
    for s in parts:
        m.add_shape(s, linear_deflection=0.01, angular_deflection=0.1)
    m.write(path)
    slicer3mf.keep_if_unchanged(before, path)


def main():
    from shop.render import render_png

    OUT.mkdir(exist_ok=True)
    b, c = base(), cover()
    plate = row({"base": printed(b), "cover": printed(c, COVER_TURN)})
    gauge = row({k: printed(s, turn) for k, (s, turn) in gauges(b, c).items()})
    write_3mf(plate, OUT / f"{NAME}.3mf")
    write_3mf(gauge, OUT / f"{NAME}_gauge.3mf")
    for s in (*plate, *gauge):
        m = mesh(s)
        m.export(OUT / f"{NAME}_{s.label}.stl")
        print(f"   {s.label:17s} {' x '.join(f'{v:.1f}' for v in m.extents)}, {m.volume / 1000:.1f} cm3")
        if s in plate:
            render_png(OUT / f"{NAME}_{s.label}.stl", OUT / f"{NAME}_{s.label}.png")


if __name__ == "__main__":
    main()
