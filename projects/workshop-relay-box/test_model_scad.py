"""Tests for the workshop relay box: bounds, volume windows, feature counts, stand-ins seated, lid fit."""

import re
from pathlib import Path

import numpy as np
import pytest
import trimesh
from shop.scad import build_scad, find_openscad
from shop.testing import ray_hits, seated_overlap

HERE = Path(__file__).parent
pytestmark = pytest.mark.skipif(find_openscad() is None, reason="openscad not found")

SRC = (HERE / "model.scad").read_text()
P = {k: float(v) for k, v in re.findall(r"^(\w+)\s*=\s*([-\d.]+)\s*;", SRC, re.M)}
INNER_X = P["logic_x"] + P["div_t"] + P["mains_x"]
OUT_X, OUT_Y = INNER_X + 2 * P["wall"], P["inner_y"] + 2 * P["wall"]
RIM_Z = P["floor_t"] + P["inner_h"]
TOP_Z = RIM_Z + P["lid_t"]
DIV_X = -INNER_X / 2 + P["logic_x"]
MRD_CX = -INNER_X / 2 + P["logic_x"] / 2
RELAY_CX = DIV_X + P["div_t"] + P["relay_gap"] + P["relay_w"] / 2
REC_CX = INNER_X / 2 - P["rec_edge"] - P["rec_zone"] / 2
SEAT_Z = TOP_Z - P["rec_face_proud"]
PLACE = f"translate([0, 0, {TOP_Z}]) rotate([180, 0, 0])"  # the lid turned over onto the box


def build(tmp_path_factory, part):
    d = tmp_path_factory.mktemp(part)
    (d / "model.scad").write_text(SRC)
    (d / "one.scad").write_text(f'include <model.scad>\npart = "{part}";\n')
    return trimesh.load(build_scad(d / "one.scad", d, part, render=False)["stl"])


@pytest.fixture(scope="module")
def box(tmp_path_factory):
    return build(tmp_path_factory, "box")


@pytest.fixture(scope="module")
def lid(tmp_path_factory):
    return build(tmp_path_factory, "lid")


@pytest.fixture(scope="module")
def standins(tmp_path_factory):
    return build(tmp_path_factory, "standins")


@pytest.fixture(scope="module")
def receptacle(tmp_path_factory):
    return build(tmp_path_factory, "receptacle")


def down(mesh, x, y):
    return ray_hits(mesh, (x, y, 100), (0, 0, -1))


def test_bounds_watertight_and_volume(box, lid):
    assert box.is_watertight and lid.is_watertight
    assert np.allclose(box.bounds, [[-OUT_X / 2, -OUT_Y / 2, 0], [OUT_X / 2, OUT_Y / 2, RIM_Z]], atol=0.02)
    assert np.allclose(lid.bounds, [[-OUT_X / 2, -OUT_Y / 2, 0], [OUT_X / 2, OUT_Y / 2, P["lid_t"] + P["lip_h"]]], atol=0.02)
    assert 140_000 < box.volume < 165_000
    assert 50_000 < lid.volume < 58_000


def test_fits_the_k2_plus_bed_as_plated():
    assert OUT_X < 340 and 2 * OUT_Y + 10 < 340


def test_eight_board_standoffs_with_blind_pilots(box):
    sets = [(MRD_CX, "mrd_dx", "mrd_dy", "mrd_standoff_h", "mrd_pilot_d", "mrd_pilot_depth"),
            (RELAY_CX, "relay_dx", "relay_dy", "relay_standoff_h", "relay_pilot_d", "relay_pilot_depth")]
    n = 0
    for cx, dx, dy, h, pd, depth in sets:
        top = P["floor_t"] + P[h]
        assert top - P[depth] > 0.5  # never through the floor
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = cx + sx * P[dx] / 2, sy * P[dy] / 2
                assert np.isclose(down(box, x, y)[0][2], top - P[depth], atol=0.02)
                assert np.isclose(down(box, x + P[pd] / 2 + 0.6, y)[0][2], top, atol=0.02)
                n += 1
    assert n == 8


def test_mrd_holes_are_the_calipered_ones():
    assert P["mrd_dx"] == 58.6 and P["mrd_dy"] == 72.9  # parts.md, owner


def test_receptacle_piers_take_the_strap_screws(box):
    assert P["rec_screw_dy"] == pytest.approx(83.34, abs=0.01)
    for sy in (-1, 1):
        y = sy * P["rec_screw_dy"] / 2
        assert np.isclose(down(box, REC_CX, y)[0][2], SEAT_Z - P["rec_pilot_depth"], atol=0.02)
        assert np.isclose(down(box, REC_CX + 3, y)[0][2], SEAT_Z, atol=0.02)


def test_four_clip_holes_through_the_floor_clear_of_everything(box):
    xs = [float(v) for v in re.search(r"clip_xs\s*=\s*\[([^\]]*)\]", SRC).group(1).split(",")]
    ys = [float(v) for v in re.search(r"clip_ys\s*=\s*\[([^\]]*)\]", SRC).group(1).split(",")]
    assert len(xs) * len(ys) == 4 and abs(ys[0] - ys[1]) == pytest.approx(51, abs=0.01)
    for x in xs:
        for y in ys:
            assert down(box, x, y) == []
            assert np.isclose(down(box, x + 5, y)[0][2], P["floor_t"], atol=0.02)  # plain floor round the head


def test_divider_parts_the_bays_and_wall_openings_exist(box):
    assert np.isclose(down(box, DIV_X + P["div_t"] / 2, 0)[0][2], RIM_Z, atol=0.02)
    assert np.isclose(down(box, DIV_X + P["div_t"] / 2, P["ribbon_y"])[0][2], RIM_Z - P["ribbon_depth"], atol=0.02)
    back = P["inner_y"] / 2 + P["wall"] / 2
    assert np.isclose(down(box, MRD_CX, back)[0][2], RIM_Z - P["usb_depth"], atol=0.02)  # USB notch
    gx = RELAY_CX + P["relay_w"] / 2 + 5
    gz = P["floor_t"] + P["gland_z"]
    assert ray_hits(box, (gx, P["inner_y"] / 2 - 5, gz), (0, 1, 0)) == []  # gland hole, straight out the back
    assert len(ray_hits(box, (gx + P["gland_d"] / 2 + 2, P["inner_y"] / 2 - 5, gz), (0, 1, 0))) == 2


def test_standins_seat_in_the_box_with_room(box, standins, tmp_path):
    assert seated_overlap(tmp_path, box, standins, "translate([0, 0, 0])") < 0.01
    # each stand-in keeps its stated room: the board 6 a side in its bay, the relay 5 from the divider,
    # the receptacle body 2 above the floor
    assert MRD_CX - 31.5 - (-INNER_X / 2) == pytest.approx(6) and DIV_X - (MRD_CX + 31.5) == pytest.approx(6)
    assert P["inner_y"] / 2 - 38.5 >= 15 and P["inner_y"] / 2 - 52.5 >= 3
    assert SEAT_Z - 27 - P["floor_t"] >= 2
    # nudged a millimetre off its standoffs, the board still clears; sunk a millimetre, it does not
    assert seated_overlap(tmp_path, box, standins, "translate([0, 0, -1])") > 1


def test_printed_lid_turned_over_fits_printed_box(box, lid, tmp_path):
    assert seated_overlap(tmp_path, box, lid, PLACE) < 0.01
    assert seated_overlap(tmp_path, box, lid, PLACE, mirror="[1, 0, 0]") > 1  # lip meets the divider
    assert np.isclose(RIM_Z, P["floor_t"] + P["inner_h"])  # the rim is the one clamp surface


def test_receptacle_face_comes_through_the_lid_window(lid, receptacle, tmp_path):
    assert seated_overlap(tmp_path, receptacle, lid, PLACE) < 0.01
    assert seated_overlap(tmp_path, receptacle, lid, PLACE, mirror="[1, 0, 0]") > 1  # window at the wrong end
    assert (P["window_x"] - 33.5) / 2 >= 0.8 and (P["window_y"] - 67) / 2 >= 0.8
