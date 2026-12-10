"""Tests for the probe holder: bounding box, volume window, screw holes and reach, fins to the plate, the point open, the square seat taking either face, no flat overhangs."""

import math
import re
from pathlib import Path

import numpy as np
import pytest
import trimesh
from shop.scad import OpenSCAD, build_scad, find_openscad
from shop.testing import ray_hits, seated_overlap

HERE = Path(__file__).parent
pytestmark = pytest.mark.skipif(find_openscad() is None, reason="openscad not found")

P = {k: float(v) for k, v in re.findall(r"^(\w+)\s*=\s*([-\d.]+)\s*;", (HERE / "model.scad").read_text(), re.M)}
TILT = math.radians(P["tilt"])
SLOT = P["probe_t"] + 2 * P["fit_t"]
D = P["probe_s"] * math.sqrt(2)
K = (P["fit_v"] + P["wall"]) * math.sqrt(2)
Y_PF = (SLOT / 2 + P["front_t"]) * math.cos(TILT) + K * math.sin(TILT) - 0.5
Z_CUT = P["open_v"] * math.cos(TILT) - SLOT / 2 * math.sin(TILT)  # the open point's cut lands on the bed
SCREW_ZS = [float(z) for z in re.search(r"^screw_zs\s*=\s*\[([^\]]*)\]", (HERE / "model.scad").read_text(), re.M).group(1).split(",")]
SCREWS = [(x, z) for x in (-P["screw_x"], P["screw_x"]) for z in SCREW_ZS]


@pytest.fixture(scope="module")
def holder(tmp_path_factory):
    d = tmp_path_factory.mktemp("holder")
    return trimesh.load(build_scad(HERE / "model.scad", d, "holder", render=False)["stl"])


def test_one_watertight_piece(holder):
    assert holder.is_watertight
    assert len(holder.split(only_watertight=False)) == 1


def test_bounds(holder):
    lo, hi = holder.bounds
    assert np.isclose(lo[2], 0, atol=0.05)
    assert np.isclose(hi[1], Y_PF + P["plate_t"], atol=0.05)  # plate back face is the wall
    assert -45 < lo[1] < -30  # the support wall leans out toward the user
    assert hi[0] < 60 and lo[0] > -60  # the plate under the fins is the widest part



def test_volume_window(holder):
    assert 65_000 < holder.volume < 73_000  # 68.2 cm^3 as built


def test_two_screw_holes_clear_and_reachable(holder):
    # a driver from the front meets nothing on its way through the hole: the screws sit above the cradle
    for x, z in SCREWS:
        assert len(ray_hits(holder, (x, -300, z), (0, 1, 0))) == 0


def test_screws_just_above_the_cradle(holder):
    # the countersink's lower edge clears the fins' top by a few mm, no more: the plate stays low
    # (the square seat stands higher, but over 30 mm out from the plate: test_driver_passes_the_square)
    v = holder.vertices
    cradle_top = v[(v[:, 1] < Y_PF - 0.2) & (v[:, 1] > Y_PF - 30)][:, 2].max()
    assert all(0 < z - P["csk_d"] / 2 - cradle_top < 8 for _, z in SCREWS)
    # and the screws are still the plate's top: the plate ends one rim above them
    assert v[v[:, 1] > Y_PF][:, 2].max() < max(SCREW_ZS) + P["csk_d"] / 2 + P["plate_r"] + 0.5


def test_driver_passes_the_square(holder):
    # a 10 mm bit holder on a screw's axis touches nothing in front of the plate, the square's edge included
    pts = holder.sample(200_000)
    front = pts[pts[:, 1] < Y_PF - 0.2]
    assert np.hypot(np.abs(front[:, 0]) - P["screw_x"], front[:, 2] - max(SCREW_ZS)).min() > 5.5


def test_side_walls_reach_the_plate(holder):
    # just in front of the plate, high up, a ray across meets both fins (two faces each) and nothing else
    assert len(ray_hits(holder, (100, Y_PF - 1, 25), (-1, 0, 0))) == 4


def test_point_open_from_above(holder):
    # straight down the slot centre, past the probe's point: nothing at all
    assert len(ray_hits(holder, (0, -20 * math.sin(TILT), 46), (0, 0, -1))) == 0


def test_no_flat_overhangs(holder):
    n, c = holder.face_normals, holder.triangles_center
    bad = (n[:, 2] < -math.cos(math.radians(39.5)))  # the fins' undersides, swept level, lean 41 deg: owner accepts
    bad &= c[:, 2] > 1.6  # not the plate's 1.5 mm edge round on the bed
    assert holder.area_faces[bad].sum() < 1


def _world(u, v, w):
    # probe frame (u across, v up the face, w through it, +w the support wall) to world, as placed() in model.scad
    y, z = -w, v
    return (u, y * math.cos(TILT) - z * math.sin(TILT), y * math.sin(TILT) + z * math.cos(TILT) - Z_CUT)


def _pe(s, n):
    # (s along the seated probe's lower-right edge from its point, n inward) to (u, v), as pe() in model.scad
    return (s - n) / math.sqrt(2), (s + n) / math.sqrt(2) - P["fit_v"] * math.sqrt(2)


def _ray_w(holder, u, v, w, sign):
    a, b = np.array(_world(u, v, w)), np.array(_world(u, v, w + sign))
    return a, ray_hits(holder, tuple(a), tuple(b - a))


def test_point_open_through_the_thickness(holder):
    # 7 mm up the probe's edge, through its thickness: nothing toward the user, only the wall plate toward the wall
    u, v = _pe(7, 1)
    assert len(_ray_w(holder, u, v, 0, 1)[1]) == 0
    h = _ray_w(holder, u, v, 0, -1)[1]
    assert len(h) == 2 and np.isclose(h[1][1], Y_PF + P["plate_t"], atol=0.05)


W_LIP = -P["probe_t"] / 2 + P["fit_t"]  # the machined face's lip as seated flat face down


@pytest.mark.parametrize("face", ["flat", "pocket"])
def test_probe_seats_either_face_down(holder, tmp_path, face):
    # the probe, as seated each way, shares no volume with the printed holder
    OpenSCAD().run(HERE / "model.scad", tmp_path / "probe.stl", "-D", 'part="probe"', "-D", f'probe_face="{face}"')
    probe = trimesh.load(tmp_path / "probe.stl")
    assert seated_overlap(tmp_path, holder, probe, "") < 1.0


@pytest.mark.parametrize("side", [1, -1])
def test_square_seat_in_the_pocket_under_the_lip(holder, side):
    # pocket face down: just below the lip's inner step the square stands under the pocket floor; just above it, nothing within the lip's depth
    w_floor = SLOT / 2
    u, v = _pe(P["pocket_s"] - P["sq_gap"] - 3, 10)
    a, h = _ray_w(holder, side * u, v, w_floor - 1, 1)
    assert len(h) and np.isclose(np.linalg.norm(np.array(h[0]) - a), 1, atol=0.05)
    u, v = _pe(P["pocket_s"] + 0.5, 10)
    a, h = _ray_w(holder, side * u, v, w_floor - 1, 1)
    assert not len(h) or np.linalg.norm(np.array(h[0]) - a) > 1 + P["pocket_d"]


@pytest.mark.parametrize("side", [1, -1])
def test_lip_face_uncovered(holder, side):
    # flat face down, over the lip leg, toward the wall: nothing near the lip's face, so the probe lifts straight out
    u, v = _pe(P["pocket_s"] + 2, 1.5)
    a, h = _ray_w(holder, side * u, v, W_LIP, -1)
    assert not len(h) or np.linalg.norm(np.array(h[0]) - a) > 5


LEANS = (10, 15, 30)  # the Customizer range's two ends, and the lean published beside the model's own


@pytest.fixture(scope="module", params=LEANS)
def leaned(request, tmp_path_factory):
    d = tmp_path_factory.mktemp(f"lean{request.param}")
    lean = ["-D", f"tilt={request.param}"]
    OpenSCAD().run(HERE / "model.scad", d / "holder.stl", *lean)
    for face in ("flat", "pocket"):
        OpenSCAD().run(HERE / "model.scad", d / f"{face}.stl", *lean, "-D", 'part="probe"', "-D", f'probe_face="{face}"')
    return d, trimesh.load(d / "holder.stl")


def test_every_lean_is_a_whole_part_that_prints_and_mounts(leaned):
    d, m = leaned
    assert m.is_watertight and len(m.split(only_watertight=False)) == 1
    n, c = m.face_normals, m.triangles_center
    assert m.area_faces[(n[:, 2] < -math.cos(math.radians(39.5))) & (c[:, 2] > 1.6)].sum() < 1  # no flat overhang
    pts = m.sample(200_000)
    front = pts[pts[:, 1] < m.bounds[1][1] - P["plate_t"] - 0.2]
    assert np.hypot(np.abs(front[:, 0]) - P["screw_x"], front[:, 2] - max(SCREW_ZS)).min() > 5  # the driver passes


@pytest.mark.parametrize("face", ["flat", "pocket"])
def test_every_lean_seats_the_probe_either_face_down(leaned, tmp_path, face):
    d, m = leaned
    assert seated_overlap(tmp_path, m, trimesh.load(d / f"{face}.stl"), "") < 1.0


def test_published_lean_is_the_model_with_one_number_changed(tmp_path):
    part = HERE / "part-lean-15.scad"
    code = [ln.strip() for ln in part.read_text().splitlines() if ln.strip() and not ln.startswith("//")]
    assert code == ["include <model.scad>", "tilt = 15;"]
    OpenSCAD().run(part, tmp_path / "part.stl")
    OpenSCAD().run(HERE / "model.scad", tmp_path / "model.stl", "-D", "tilt=15")
    a, b = trimesh.load(tmp_path / "part.stl"), trimesh.load(tmp_path / "model.stl")
    assert np.isclose(a.volume, b.volume, rtol=1e-6) and np.allclose(a.bounds, b.bounds, atol=1e-4)
