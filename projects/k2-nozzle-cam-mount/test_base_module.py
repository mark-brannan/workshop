"""Combo base and camera module (part-base-module.scad) and its seat gauge: boxes, volumes, features, the seated fit."""

import math
import zipfile
from pathlib import Path

import numpy as np
import pytest
import trimesh
from shop.scad import build_scad, find_openscad, split_bodies
from shop.testing import ray_hits, seated_overlap
from shop.thinwall import thin_spots

HERE = Path(__file__).parent
REF = "ref_carto_combo_v2.stl"
pytestmark = pytest.mark.skipif(find_openscad() is None, reason="openscad not found")

# as part-base-module.scad
NOZZLE = np.array([9.04, -20.11, 4.84])
SOCKET = np.array([-12.8, -4.66, 15.85])
U = (SOCKET - NOZZLE) / np.linalg.norm(SOCKET - NOZZLE)
TILT = math.degrees(math.acos(U[2]))
AZ = math.degrees(math.atan2(U[1], U[0]))
FACE = NOZZLE + 34 * U
LENS = NOZZLE + 30 * U
MODULE_AT = np.array([-45.0, -45.0, 5.898])
BORE, OD, TUBE, FLANGE_T, INSERT_DEPTH = 5.8, 9.0, 40.0, 3.0, 5.0
SCREWS_2D = [7.5 * np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]) for a in (80, 330)]
FLANGE_BOX = [max([p[i] + 4.5 for p in SCREWS_2D] + [6.0]) - min([p[i] - 4.5 for p in SCREWS_2D] + [-6.0])
              for i in (0, 1)]   # the hull of the two lobes and the round middle


def _rot():
    """rotate([0, TILT, AZ]) as a matrix: module frame to assembled."""
    t, a = math.radians(TILT), math.radians(AZ)
    ry = np.array([[math.cos(t), 0, math.sin(t)], [0, 1, 0], [-math.sin(t), 0, math.cos(t)]])
    rz = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    return rz @ ry


R = _rot()
SCREWS = [R @ np.array([p[0], p[1], 0]) for p in SCREWS_2D]   # face centre to each screw, assembled
PLACE = (f"translate([{FACE[0]}, {FACE[1]}, {FACE[2]}]) rotate([0, {TILT}, {AZ}]) "
         f"translate([{-MODULE_AT[0]}, {-MODULE_AT[1]}, {-MODULE_AT[2]}])")


def _build(tmp_path_factory, name, stem, files=()):
    d = tmp_path_factory.mktemp(stem)
    for f in (name, *files):
        (d / f).write_bytes((HERE / f).read_bytes())
    return build_scad(d / name, d, stem, render=False, threemf=True)


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    return _build(tmp_path_factory, "part-base-module.scad", "bm", (REF,))


@pytest.fixture(scope="module")
def parts(built):
    module, base = split_bodies(built["stl"])
    return {"module": module, "base": base}


@pytest.fixture(scope="module")
def combo():
    return trimesh.load(HERE / REF)


def test_3mf_holds_module_and_base_named(built):
    xml = zipfile.ZipFile(built["3mf"]).read("3D/3dmodel.model").decode()
    assert xml.count("<object ") == 2
    assert 'name="nozzle-cam-module"' in xml and 'name="nozzle-cam-base"' in xml


def test_both_closed_and_on_one_plane(parts):
    for p in parts.values():
        assert p.is_watertight
        assert p.bounds[0][2] == pytest.approx(5.898, abs=0.005)


def test_base_box_and_volume(parts, combo):
    b = parts["base"]
    assert b.bounds[0] == pytest.approx([-25.56, -30.01, 5.9], abs=0.2)   # the seat 5.4 outboard of the post
    assert b.bounds[1] == pytest.approx([34.5, 8.03, 27.11], abs=0.2)   # no higher than the Combo's arms
    # the Combo (13.44 cm3) less its post, plus the seat and the socket filled
    assert 11600 < b.volume < 12700
    assert combo.volume == pytest.approx(13441.4, rel=0.001)


def test_module_box_volume_and_flange_down(parts):
    m = parts["module"]
    assert m.extents == pytest.approx([*FLANGE_BOX, TUBE], abs=0.1)
    assert 1650 < m.volume < 2100   # tube ~1490, flange ~350, less holes, slits and groove
    on_plate = m.area_faces[m.triangles[:, :, 2].max(axis=1) < MODULE_AT[2] + 1e-3].sum()
    assert on_plate > 180   # the flange's whole underside


def test_module_bore_runs_through(parts):
    m = parts["module"]
    c = MODULE_AT + np.array([0, 0, -5])
    assert ray_hits(m, c, [0, 0, 1]) == []
    hits = ray_hits(m, MODULE_AT + [0, 0, 20], [1, 0, 0])
    assert [round(h[0] - MODULE_AT[0], 1) for h in hits] == pytest.approx([BORE / 2, OD / 2], abs=0.1)


def test_module_seats_on_base_without_overlap(tmp_path, parts):
    assert seated_overlap(tmp_path, parts["base"], parts["module"], PLACE) < 0.5


def test_screw_holes_meet_open_inserts(parts):
    # two holes are their own mirror image, so the check is what engages: each clearance hole leads to an insert
    b = parts["base"]
    for k, sc in enumerate(SCREWS):
        o = FACE + sc + 4 * U   # 1 mm above the flange's top
        hits = ray_hits(b, o, -U)
        assert hits, k
        assert np.linalg.norm(np.array(hits[0]) - o) == pytest.approx(4 + INSERT_DEPTH, abs=0.2)


def test_insert_walls(parts):
    b = parts["base"]
    for n, sc in enumerate(SCREWS):
        d0 = sc / np.linalg.norm(sc)
        other = np.cross(U, d0)
        c = FACE + sc - (INSERT_DEPTH / 2) * U
        for k in range(8):
            a = 2 * math.pi * k / 8
            d = math.cos(a) * d0 + math.sin(a) * other
            r = [np.linalg.norm(np.array(h) - c) for h in ray_hits(b, c, d)]
            assert r[0] == pytest.approx(2.0, abs=0.1), (n, k, r)
            assert r[1] - r[0] >= 1.0, (n, k, r)


def test_lens_sees_the_nozzle_past_the_base(parts):
    # from the lens at its nearest (the bore's end in the base) toward the nozzle: the axis and four rays from its rim
    b = parts["base"]
    d0 = SCREWS[0] / np.linalg.norm(SCREWS[0])
    other = np.cross(U, d0)
    for off in [np.zeros(3), 2.5 * d0, -2.5 * d0, 2.5 * other, -2.5 * other]:
        o = LENS + off - 0.01 * U
        assert ray_hits(b, o, NOZZLE - LENS) == [], off


def test_toolhead_interface_and_clamp_access_unchanged(parts, combo):
    b = parts["base"]
    rays = [([-7, 3, 60], [0, 0, -1]),            # left vertical clamp screw's pocket, from above
            ([24.6, 3, 60], [0, 0, -1]),          # right one
            ([-11.1, 20, 21.8], [0, -1, 0]),      # left horizontal clamp screw, the way its driver comes
            ([29.1, 20, 21.95], [0, -1, 0]),      # right one
            ([-3.6 - 0.427 * 30, 1.1 + 0.584 * 30, 16 + 0.69 * 30], [0.427, -0.584, -0.69])]   # slanted clamp
    for o, d in rays:
        first = lambda m: np.round(ray_hits(m, o, d)[:2], 1).tolist()
        assert first(b) == first(combo), o


def _thin(mesh, line=0.9):
    return [s for s in thin_spots(mesh, line=line, z_step=0.25) if s["width"] < line]


# Hole edges, each a wall that ends at the hole: an insert's mouth where it breaks out of the tilted face (two),
# and the slanted clamp hole's roof closing over the seat's corner.
HOLE_EDGES = [(-17.0, 2.9), (-21.7, -7.4), (-5.9, -10.1)]


def test_no_new_wall_under_two_lines(parts, combo):
    # every feature added grows from at least two lines (0.9): what is thinner is the Combo's own, or a hole's edge
    old = _thin(combo)
    near = lambda s, at, r=1.5: abs(s["at"][0] - at[0]) < r and abs(s["at"][1] - at[1]) < r
    new = [s for s in _thin(parts["base"])
           if not any(near(s, o["at"]) and s["z"][0] <= o["z"][1] + 1 and s["z"][1] >= o["z"][0] - 1 for o in old)
           and not any(near(s, h) for h in HOLE_EDGES)]
    assert new == []


def test_seat_meets_the_post_and_front_block_in_full(parts):
    # where the seat meets the cut post and the Combo's front block (once a 0.35 neck): two lines or more at every level
    assert not any(abs(s["at"][0] + 17) < 2.5 and abs(s["at"][1] + 9.5) < 2.5 for s in _thin(parts["base"]))


def test_seat_gauge_two_parts(tmp_path_factory):
    out = _build(tmp_path_factory, "part-gauge-seat.scad", "gs", ("part-base-module.scad",))
    mod, seat = split_bodies(out["stl"])
    assert mod.extents == pytest.approx([*FLANGE_BOX, FLANGE_T + 8], abs=0.1)
    assert seat.extents == pytest.approx([*FLANGE_BOX, 7], abs=0.1)
    xml = zipfile.ZipFile(out["3mf"]).read("3D/3dmodel.model").decode()
    assert 'name="gauge-seat-module"' in xml and 'name="gauge-seat-base"' in xml
