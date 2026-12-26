"""Tests for the DIN-rail bench stand end bracket: bounding box, volume window, rail slots, screw holes, module clearance.

The bracket prints flat: its profile is in XY (x toward the desk's front, y up in use), extruded bracket_t in Z.
"""

import json
import math
import re
from pathlib import Path

import numpy as np
import pytest
import trimesh
from shapely import affinity
from shapely.geometry import Point, Polygon
from shop.scad import OpenSCAD, build_scad, find_openscad
from shop.testing import ray_hits, seated_overlap

HERE = Path(__file__).parent
pytestmark = pytest.mark.skipif(find_openscad() is None, reason="openscad not found")

P = {k: float(v) for k, v in re.findall(r"^(\w+)\s*=\s*([-\d.]+)\s*;", (HERE / "model.scad").read_text(), re.M)}
A = math.radians(P["a"])
W, T = P["bar_w"], P["bracket_t"]
U = np.array([-math.cos(A), math.sin(A)])
N = np.array([math.sin(A), math.cos(A)])
S = P["strut"]
FACE_LEN = P["s1"] + P["pitch"] + P["rail_top"]
FOOT0 = np.array([P["top_in"] - S / 2 * math.sin(A) + FACE_LEN * math.cos(A), W / 2])
TOP_Y = (FOOT0 + FACE_LEN * U)[1] + S / 2 * math.cos(A)
FOOT_LEN = P["flat_x"] + P["mod_h"] / 2 + 10


def edge(s):
    return FOOT0 + s * U + (S / 2 - 7.5 - P["cover"]) * N


UP = np.array([0.0, 1.0])
SEATS = [(edge(P["s1"]), N), (edge(P["s1"] + P["pitch"]), N), (np.array([P["flat_x"], W]), UP),
         (np.array([P["back_x"], W]), UP)]
RAIL = [(-17.5, 7.5), (-17.5, 6.5), (-12.5, 6.5), (-12.5, 0), (12.5, 0), (12.5, 6.5), (17.5, 6.5), (17.5, 7.5),
        (11.5, 7.5), (11.5, 1), (-11.5, 1), (-11.5, 7.5)]   # TS35, base on y = 0, lips out at y = 7.5


def local(c, out, x, y):
    """Seat-local (x across the rail's width, y out of the rail) to profile coordinates."""
    return c + x * np.array([out[1], -out[0]]) + y * out


def solid(bracket, pt):
    return len(ray_hits(bracket, (pt[0], pt[1], T + 5), (0, 0, -1))) > 0
OWN = [SEATS[0], SEATS[2], SEATS[3]]   # the top rail is held by the original's top, not our block
DEPTHS = [P["mod_d"]] * 3 + [P["back_mod_d"]]


@pytest.fixture(scope="module")
def bracket(tmp_path_factory):
    d = tmp_path_factory.mktemp("bracket")
    return trimesh.load(build_scad(HERE / "model.scad", d, "bracket", render=False)["stl"])


def test_one_watertight_piece(bracket):
    assert bracket.is_watertight
    assert len(bracket.split(only_watertight=False)) == 1


def test_bounds(bracket):
    assert np.allclose(bracket.bounds, [[min(0, P["back_x"] - 17.5 - P["block_wall"]), 0, 0], [FOOT_LEN + W / 2, TOP_Y, T]], atol=0.1)


def test_top_is_the_originals(bracket):
    # above the crossbar's bottom the profile is Szmalu's, point for point (szmalu_top.scad, cut from its mesh)
    src = (HERE / "szmalu_top.scad").read_text()
    cut = float(re.search(r"szmalu_top_cut = ([\d.]+);", src).group(1))
    pts = json.loads(re.search(r"points = (\[\[.*?\]\])", src).group(1))
    paths = json.loads(re.search(r"paths = (\[\[.*?\]\])", src).group(1))
    orig = Polygon([pts[i] for i in paths[0]], [[pts[i] for i in r] for r in paths[1:]])
    orig = affinity.translate(orig, 0, TOP_Y)
    grid = [(x, y) for x in np.arange(-0.5, 40, 1.0) for y in np.arange(TOP_Y - cut + 0.5, TOP_Y + 1, 1.0)]
    grid = [q for q in grid if orig.exterior.distance(Point(q)) > 0.2]   # away from the outline, where facets round
    wrong = [q for q in grid if solid(bracket, q) != orig.contains(Point(q))]
    assert not wrong, wrong[:5]


def test_diagonal_joins_the_tier_1_block_below_the_rail_centre(bracket):
    (c1, _), _, _, (cb, _) = SEATS
    j1 = local(c1, N, P["below"], -W / 2)
    k0 = np.array([P["back_x"] + 17.5 + P["block_wall"] - W / 2, W + 7.5 + P["cover"] - W / 2])
    for a_, b_ in ((j1, k0),):
        d = (b_ - a_) / np.linalg.norm(b_ - a_)
        side = np.array([-d[1], d[0]])
        mid = (a_ + b_) / 2   # a solid 3 mm strut, as the original's
        assert solid(bracket, mid) and not solid(bracket, mid + (S / 2 + 1) * side) and not solid(bracket, mid - (S / 2 + 1) * side)
    assert P["below"] > 0 and j1[1] < c1[1]


def test_gauge_is_one_rail_holder(tmp_path):
    g = trimesh.load(build_scad(HERE / "part-gauge.scad", tmp_path, "gauge", render=False)["stl"])
    assert g.is_watertight and len(g.split(only_watertight=False)) == 1
    assert np.allclose(g.extents, [35 + 2 * P["block_wall"], P["holder_under"] + 7.5 + P["cover"], P["gauge_t"]], atol=0.1)


def test_volume_window(bracket):
    blocks = 4 * (35 + 2 * P["block_wall"]) * (W + 7.5 + P["cover"])   # rail slots come out of these
    lo = (FOOT_LEN * 2 * P["strip"] + (TOP_Y + FACE_LEN) * S + blocks / 2) * T   # foot ladder, solid post and face
    assert lo < bracket.volume < 1.8 * lo


def test_each_rail_passes_through_and_is_held_between_flat_faces(bracket):
    # the rail's own section is open plastic-free through the plate; a millimetre past the slot either side of the
    # base, and over the lips, is plastic: the rail sits between flat faces, closed round by the block
    rail = Polygon(RAIL).buffer(-0.1)
    for c, out in OWN:
        x0, y0, x1, y1 = rail.bounds
        pts = [(x, y) for x in np.arange(x0, x1, 0.5) for y in np.arange(y0, y1, 0.25) if rail.contains(Point(x, y))]
        hit = [p for p in pts if solid(bracket, local(c, out, *p))]
        assert not hit, f"plastic in the rail's way at seat {c}: {hit[:3]}"
        clr = P["rail_clr"] + 1
        for x in (-20, -6, 6, 20):    # under the base and lips, and the block's outer face over the lips
            assert solid(bracket, local(c, out, x * 0.5 if abs(x) < 10 else x, -clr))
        for x in (-6, 6):             # the tongue of plastic in the rail's channel, over the base
            assert solid(bracket, local(c, out, x, 1 + clr))
        for x in (-15, 15):
            assert solid(bracket, local(c, out, x, 7.5 + clr))


def envelope(c, out, d, d0=0.0):
    """A module's side outline, from d0 to d out from the rail's base."""
    along = np.array([out[1], -out[0]])
    h = P["mod_h"] / 2
    return Polygon([c + k * h * along + d0 * out for k in (-1, 1)] + [c + k * h * along + d * out for k in (1, -1)])


def test_module_envelopes_clear_each_other():
    # modules sit on the rails between the brackets, so only their spacing matters, not the frame
    t1, t2, fl, bk = (envelope(c, o, d) for (c, o), d in zip(SEATS, DEPTHS))
    tol = 1e-6
    assert t1.distance(fl) >= 10 - tol   # room for the flat module's back wiring and a finger
    assert t1.distance(t2) >= 10 - tol
    assert bk.distance(t1) >= 10 - tol


# ---- the inlet bracket and its lid, as printed (part-inlet.scad) ----

BOX_H, BOX_Y1 = P["inlet_l"] + 2 * P["inlet_z"], P["box_y0"] + P["inlet_flange_w"]   # as model.scad
LID_PLACE = f"rotate([-180, 0, 0]) translate([0, 0, {-(BOX_H + P['lid_t'])}]) translate([-80, -172, 0])"   # plate to box, by hand
INLET_Y = (P["box_y0"] + BOX_Y1) / 2
INLET_Z = P["inlet_z"] + P["inlet_l"] / 2


@pytest.fixture(scope="module")
def printed(tmp_path_factory):
    d = tmp_path_factory.mktemp("inlet")
    stl = build_scad(HERE / "part-inlet.scad", d, "inlet", render=False)["stl"]
    return stl, sorted(trimesh.load(stl).split(only_watertight=False), key=lambda m: -m.volume)


def shared(tmp_path, a, b):
    """Volume two expressions of model.scad share, mm3."""
    f = tmp_path / "shared.scad"
    f.write_text(f"use <{HERE / 'model.scad'}>\nintersection() {{ union() {{ {a} }} union() {{ {b} }} }}\n")
    try:
        return abs(trimesh.load(build_scad(f, tmp_path, "shared", render=False)["stl"]).volume)
    except RuntimeError as err:
        if "top level object is empty" in str(err):
            return 0.0
        raise


BOXED = "inlet_bracket(); inlet_lid_placed();"


def test_inlet_plate_is_two_closed_parts(printed):
    _, parts = printed
    assert len(parts) == 2 and all(m.is_watertight for m in parts)
    box, lid = parts
    assert np.allclose(box.bounds, [[0, 0, 0], [FOOT_LEN + W / 2, TOP_Y, BOX_H]], atol=0.1)
    assert np.allclose([lid.bounds[0][2], lid.extents[2]], [0, P["lid_t"] + 4], atol=0.1)   # the tongue hangs 4
    assert 90_000 < box.volume < 190_000 and 8_000 < lid.volume < 25_000


def test_no_flat_overhang_in_the_inlet_parts(printed):
    from shop import overhang

    assert overhang.warnings(printed[0]) == []


def test_the_stand_is_unchanged_round_the_box(bracket, printed):
    # at mid-thickness, every point of the plain bracket outside the box is the same; inside, the diagonal is gone
    box = printed[1][0]
    for x in np.arange(1.2, FOOT_LEN, 3.1):
        for y in np.arange(1.3, TOP_Y, 3.1):
            if P["box_y0"] - 0.2 < y < BOX_Y1 + 0.2 and x < P["box_x2"] + 0.2:
                continue
            def differs(dx):
                a, b = (len(ray_hits(m, (x + dx, y + dx / 3, 10), (0, 0, 1))) % 2 for m in (bracket, box))
                return a != b

            assert not all(differs(dx) for dx in (0, 0.07, -0.07)), (x, y)   # a ray down an edge may count it twice: ask beside it
    assert len(ray_hits(bracket, (41.2, 40, 10), (0, 0, 1))) % 2 == 1 and not ray_hits(box, (41.2, 40, 10), (0, 0, 1))


def test_inlet_goes_in_and_comes_out_from_the_back_with_the_stand_whole(tmp_path):
    # seated, then drawn straight back in steps past its full depth; the lid is on, so only the wires need it off
    steps = [0.05, 5, 12, 20, 30, 45]
    assert shared(tmp_path, BOXED, " ".join(f"translate([{-s}, 0, 0]) {{ inlet_standin(); inlet_switch(); }}" for s in steps)) < 0.5


def test_flange_covers_the_cutout():
    assert P["inlet_flange_l"] >= P["inlet_l"] + 4 and P["inlet_z"] + P["inlet_l"] / 2 + P["inlet_flange_l"] / 2 < BOX_H
    assert INLET_Y + P["inlet_flange_w"] / 2 <= BOX_Y1 and INLET_Y - P["inlet_flange_w"] / 2 >= P["box_y0"]


def test_box_and_gland_clear_every_rail_and_module(tmp_path):
    # the box as a solid block with its lid, so the rails' own holders, which touch them, stay out of it
    block = f"linear_extrude({BOX_H}) box2d(); inlet_lid_placed(); gland_standin(); cord_standin();"
    assert shared(tmp_path, f"left_end() {{ {block} }}", "rails(); modules();") < 0.5
    assert shared(tmp_path, BOXED, "translate([0, 0, 0.01]) gland_standin();") < 5   # its head lies on the floor: 2.3 is that 0.01 over its face


def test_lid_seats_one_way_round(printed, tmp_path):
    box, lid = printed[1]
    assert seated_overlap(tmp_path, box, lid, "translate([0, 0, 0.02]) " + LID_PLACE) < 1
    assert seated_overlap(tmp_path, box, lid, "translate([0, 0, 0.02]) " + LID_PLACE + f" translate([0, {2 * (172 - INLET_Y)}, 0])",
                          mirror="[0, 1, 0]") > 100


def probe_reaches_a_tab(tmp_path, parts):
    """Can a ball 1 mm across get from outside the box to the air round the inlet's tabs? A 0.5 mm grid of ``parts``,
    and a flood fill from outside through the points that stay a ball's radius from any plastic."""
    from scipy import ndimage

    f = tmp_path / "closed.scad"
    f.write_text(f"use <{HERE / 'model.scad'}>\n{parts}\n")
    mesh = trimesh.load(build_scad(f, tmp_path, "closed", render=False)["stl"])
    h = 0.5                                                # the odd hundredths keep grid points off the model's own edges
    xs, ys, zs = np.arange(-12.013, P["box_x2"] + 6, h), np.arange(P["box_y0"] - 5.017, BOX_Y1 + 5, h), np.arange(-5.13, BOX_H + P["lid_t"] + 5, h)
    filled = np.zeros((len(xs), len(ys), len(zs)), bool)
    for tri, n in zip(mesh.triangles, np.cross(mesh.triangles[:, 1] - mesh.triangles[:, 0], mesh.triangles[:, 2] - mesh.triangles[:, 0])):
        if abs(n[2]) < 1e-9:
            continue                                       # upright: no grid column crosses it
        i0, i1 = np.searchsorted(xs, [tri[:, 0].min(), tri[:, 0].max()])
        j0, j1 = np.searchsorted(ys, [tri[:, 1].min(), tri[:, 1].max()])
        gx, gy = np.meshgrid(xs[i0:i1], ys[j0:j1], indexing="ij")
        side = [(q[0] - o[0]) * (gy - o[1]) - (q[1] - o[1]) * (gx - o[0]) for o, q in zip(tri, np.roll(tri, -1, axis=0))]
        over = (np.array(side) * np.sign(n[2]) > 0).all(axis=0)
        z = tri[0, 2] - (n[0] * (gx - tri[0, 0]) + n[1] * (gy - tri[0, 1])) / n[2]
        filled[i0:i1, j0:j1] ^= over[:, :, None] & (zs > z[:, :, None])   # each face crossed turns air to plastic, or back
    assert not filled[:, :, -1].any()                      # every column that went in came out: no face was missed
    free, _ = ndimage.label(ndimage.distance_transform_edt(~filled, sampling=h) > 0.5)
    outside = free[0, 0, 0]
    assert outside
    tabs = [(P["inlet_body_d"] + P["inlet_tab_d"] + 2, INLET_Y + y, INLET_Z + z) for y in (-8, 0, 8) for z in (-14, 14)]
    at = [free[tuple(int(round((c - g[0]) / h)) for c, g in zip(p, (xs, ys, zs)))] for p in tabs]
    assert all(at)                                         # every tab stands in open air inside the box
    return any(a == outside for a in at)


FITTED = "inlet_standin(); gland_standin(); cord_standin();"


def test_nothing_live_is_in_reach_with_the_lid_on(tmp_path):
    assert not probe_reaches_a_tab(tmp_path, f"{BOXED} {FITTED}")


def test_the_probe_finds_an_opening(tmp_path):
    # the same probe gets in with the lid off, so the test above can fail
    assert probe_reaches_a_tab(tmp_path, f"inlet_bracket(); {FITTED}")


def test_box_follows_a_measured_inlet(tmp_path):
    # a slightly different inlet is an edit to its own sizes and nothing else
    osc = OpenSCAD()
    out = tmp_path / "measured.stl"
    new = {"inlet_l": 49, "inlet_w": 28.5, "inlet_screws": 41, "inlet_flange_l": 54, "inlet_flange_w": 52, "inlet_body_d": 33}
    osc.run(HERE / "model.scad", out, "-D", 'show="inlet-bracket"', *[a for k, v in new.items() for a in ("-D", f"{k}={v}")])
    m = trimesh.load(out)
    assert m.is_watertight and len(m.split(only_watertight=False)) == 1
    assert abs(m.extents[1] - (49 + 2 * P["inlet_z"])) < 0.1


def test_cord_hole_and_cutout_sizes(printed):
    box = printed[1][0]
    c = (P["gland_x"], P["gland_y"], P["box_floor"] / 2)
    for d in [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)]:
        hit = np.linalg.norm(np.array(ray_hits(box, c, d)[0]) - c)
        assert abs(hit - P["gland_d"] / 2) < 0.1
    c = (P["strut"] / 2, INLET_Y, INLET_Z)
    up, down = (np.linalg.norm(np.array(ray_hits(box, c, (0, s, 0))[0]) - c) for s in (1, -1))
    assert abs(up + down - P["inlet_w"]) < 0.05
    assert not ray_hits(box, c, (0, 0, 1))                # open at the top: nothing hangs over it
    assert abs(ray_hits(box, c, (0, 0, -1))[0][2] - P["inlet_z"]) < 0.05
