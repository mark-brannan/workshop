"""Tests for the one-wire bus case: size, volume, the board it is drawn round, and every mating face."""

import re
from pathlib import Path

import numpy as np
import pytest
import trimesh
from shop.scad import build_scad, find_openscad
from shop.testing import load_model, ray_hits, seated_overlap

HERE = Path(__file__).parent
pytestmark = pytest.mark.skipif(find_openscad() is None, reason="openscad not found")

SRC = (HERE / "model.scad").read_text()
P = {k: float(v) for k, v in re.findall(r"^(\w+)\s*=\s*([-\d.]+)\s*;", SRC, re.M)}
IN_W = P["board_w"] + 2 * P["fan"] + 2 * (P["tie_w"] + 2 * P["pier"])
OUT_W = IN_W + 2 * P["wall"]
SPLIT = P["floor_t"] + P["tie_h"] + P["deck_t"] + P["cable_d"] / 2
CASE_H = P["floor_t"] + P["standoff"] + P["board_t"] + P["block_h"] + P["top_gap"] + P["wall"]
PORTS = [(k, x) for k in range(4) for x in (-0.75, 7.45) if (k, x) != (3, -0.75)]
LID_ON = f"translate([0, 0, {CASE_H}]) rotate([180, 0, 0])"      # the hand's move: turn the printed lid over


def turned(k, x, y, z=0.0):
    a = np.pi / 2 * k
    return np.array([x * np.cos(a) - y * np.sin(a), x * np.sin(a) + y * np.cos(a), z])


@pytest.fixture(scope="module")
def mesh(tmp_path_factory):
    made = {}

    def get(part):
        if part not in made:
            d = tmp_path_factory.mktemp(part)
            (d / "model.scad").write_text(SRC)
            (d / "one.scad").write_text(f'include <model.scad>\npart = "{part}";\n')
            made[part] = trimesh.load(build_scad(d / "one.scad", d, part, render=False)["stl"])
        return made[part]
    return get


def test_bounds_and_volume(mesh):
    base, lid = mesh("base"), mesh("lid")
    assert base.is_watertight and lid.is_watertight
    assert len(base.split()) == 1 and len(lid.split()) == 1
    tongue = P["port_d"] / 2 - P["tongue_gap"]
    assert np.allclose(base.extents, [OUT_W, OUT_W, SPLIT + tongue], atol=0.05)
    assert np.allclose(lid.extents, [OUT_W, OUT_W, CASE_H - SPLIT], atol=0.05)
    assert 4_000 < base.volume < 7_500
    assert 5_000 < lid.volume < 9_000


def test_drawn_round_the_board_that_was_ordered():
    b = load_model(HERE.parent / "one-wire-bus-board" / "x", "layouts").pinwheel()
    half = b["outline"][2] / 2
    assert 2 * half == P["board_w"]
    drawn = np.array(eval(re.search(r"^holes = (.*?);", SRC, re.M)[1]))
    assert np.allclose(sorted(drawn.tolist()), sorted([x - half, half - y] for x, y in b["holes"]), atol=0.01)
    side = {"D": 0, "R": 1, "U": 2, "L": 3}
    for blk, (x0, y0, x1, y1) in zip(b["blocks"], b["bodies"]):
        k = side[blk["entry"]]
        cx, cy = (x0 + x1) / 2 - half, half - (y0 + y1) / 2
        x = turned(-k, cx, cy)[0]
        assert any(k == pk and abs(x - px) < 0.02 for pk, px in PORTS), blk


@pytest.mark.parametrize("part", ["board", "cables"])
def test_stand_ins_seat_with_nothing_in_the_way(mesh, tmp_path, part):
    for case in ("base", "lid_placed"):
        # lifted a hair: the cables lie on their staples and the board on its standoffs
        assert seated_overlap(tmp_path, mesh(case), mesh(part), "translate([0, 0, 0.02])") < 0.5


def test_board_has_room_to_be_wrong(mesh, tmp_path):
    for move in ("[1, 0, 0]", "[-1, 0, 0]", "[0, 1, 0]", "[0, -1, 0]", f"[0, 0, {P['top_gap'] - 0.1}]"):
        for case in ("lid_placed",) if move.startswith("[0, 0") else ("base", "lid_placed"):
            assert seated_overlap(tmp_path, mesh(case), mesh("board"), f"translate({move}) translate([0, 0, 0.02])") < 0.5


def test_lid_seats_two_ways_and_its_mirror_image_does_not(mesh, tmp_path):
    base, lid = mesh("base"), mesh("lid")
    for a in (0, 180):
        assert seated_overlap(tmp_path, base, lid, f"rotate([0, 0, {a}]) translate([0, 0, 0.01]) {LID_ON}") < 0.05
    # screws on a diagonal: the mirror image is caught by the tongue, which misses its notch
    assert seated_overlap(tmp_path, base, lid, f"translate([0, 0, 0.01]) {LID_ON}", mirror="[1, 0, 0]") > 0.5


def test_screws_line_up(mesh):
    base, lid = mesh("base"), mesh("lid_placed")
    s = P["lid_screw"]
    for x, y in ((s, s), (-s, -s)):
        assert len(ray_hits(lid, (x, y, 60), (0, 0, -1))) == 0
        assert np.isclose(ray_hits(base, (x, y, 60), (0, 0, -1))[0][2], P["skin"], atol=0.05)
        rim = ray_hits(lid, (x - np.sign(x) * (P["clear_d"] / 2 + 0.6), y, SPLIT - 1), (0, 0, 1))[0][2]
        assert np.isclose(rim, SPLIT + P["column_gap"], atol=0.05)     # rims are the clamp surface
    for x, y in ((-8.25, 0.7), (1.8, -1.8)):
        assert np.isclose(ray_hits(base, (x, y, 60), (0, 0, -1))[0][2], P["skin"], atol=0.05)


def test_the_screws_named_do_not_bottom_out():
    board_hole = P["floor_t"] + P["standoff"] - P["skin"]
    assert 4 < 6 - P["board_t"] < board_hole                                  # M3 x 6
    drop = (P["well_d"] - 5.5) / 2                                            # a pan head sinks this far into the cone
    assert 3.5 < 6 - P["seat_t"] and 6 - P["seat_t"] + drop < SPLIT - P["skin"]


def test_nothing_thicker_than_2():                                            # owner, 2026-12-22
    for k in ("wall", "floor_t", "seat_t", "pier", "deck_t", "web", "well_wall"):
        assert P[k] <= 2, k
    assert P["boss_r"] - P["pilot_d"] / 2 <= 2
    assert "text(" not in SRC                                                 # no letters


def test_seven_staples_open_and_seven_ports(mesh):
    base, lid = mesh("base"), mesh("lid_placed")
    y = -(IN_W / 2 - P["pier"] - P["tie_w"] / 2)
    for k, x in PORTS:
        start = turned(k, x - 3, y, P["floor_t"] + 1)
        along = turned(k, 1, 0)
        assert np.dot(ray_hits(base, start, along)[0] - start, along) > 6      # tie passes right through
        top = ray_hits(base, turned(k, x, y, 60), (0, 0, -1))[0][2]
        assert np.isclose(top, SPLIT - P["cable_d"] / 2, atol=0.05)
        out = turned(k, 0, -1)
        for m, z in ((base, SPLIT - 1), (lid, SPLIT + 1)):
            assert len(ray_hits(m, turned(k, x, -IN_W / 2 + 0.3, z), out)) == 0
    closed = turned(3, -0.75, -IN_W / 2 + 0.3, SPLIT + 1)
    assert len(ray_hits(base, closed, turned(3, 0, -1))) == 2                 # the tongue stands in the spare notch


def test_gauge_is_cut_from_the_model(mesh, tmp_path):
    src = [ln for ln in (HERE / "part-gauge.scad").read_text().splitlines() if ln and not ln.startswith("//")]
    assert src == ["include <model.scad>", 'part = "gauge";']
    for g, whole in (("gauge_base", "base"), ("gauge_lid", "lid")):
        assert len(mesh(g).split()) == 1
        shared = seated_overlap(tmp_path, mesh(whole), mesh(g), "")
        assert np.isclose(shared, mesh(g).volume, rtol=1e-3)
