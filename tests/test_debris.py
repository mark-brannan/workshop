"""Layered-revision debris: stubs, mixed edge breaks, clashing curves and micro-steps, each on a small model drawn
with the fault, and quiet on a part drawn as one rounded profile run along its length."""

from pathlib import Path

import pytest
import trimesh
from shop.debris import debris, warnings
from shop.scad import OpenSCAD, find_openscad

pytestmark = pytest.mark.skipif(find_openscad() is None, reason="openscad not found on this box")

# One (X, Z) profile, every corner rounded alike (offset in, out twice as far, in again), run 30 mm along Y.
ONE_PROFILE = """
$fn = 32;
rotate([90, 0, 0]) linear_extrude(30) offset(r = 1) offset(r = -2) offset(r = 1)
    polygon([[0, 0], [24, 0], [24, 14], [20, 14], [20, 4], [4, 4], [4, 14], [0, 14]]);
"""

# A plate with a 2 x 4 strip the plate's 20 length, cut by a 7 mm gap in the middle: two 6.5 mm stubs.
STUB = """
cube([2, 20, 16]);
difference() {
    translate([2, 0, 10]) cube([2, 20, 4]);
    translate([1, 6.5, 0]) cube([4, 7, 20]);
}
"""

# A profile run along Y with its outer top edge rounded and its inner one square: two breaks on one kind of edge.
MIXED = """
$fn = 32;
rotate([90, 0, 0]) linear_extrude(30) union() {
    difference() { square([10, 10]); translate([8, 8]) difference() { square(3); circle(r = 2); } }
    square([20, 6]);
}
"""

# A 45° chamfer along a block's top edge, and a vertical bore through the chamfer: a round bite out of it.
CLASH = """
$fn = 40;
difference() {
    hull() { cube([20, 30, 6]); cube([16, 30, 10]); }
    translate([17, 15, -1]) cylinder(d = 4, h = 20);
}
"""

# A box sticking 0.2 out past another: a ledge and a riser under one line wide.
STEP = """
cube([20, 20, 10]);
translate([0, 0, 0]) cube([20.2, 10, 5]);
"""


def build(tmp_path: Path, src: str, name: str) -> trimesh.Trimesh:
    scad = tmp_path / f"{name}.scad"
    scad.write_text(src)
    stl = tmp_path / f"{name}.stl"
    OpenSCAD().run(scad, stl)
    return trimesh.load(stl, force="mesh")


def test_one_rounded_profile_is_quiet(tmp_path):
    assert all(v == [] for v in debris(build(tmp_path, ONE_PROFILE, "profile")).values())


def test_a_strip_cut_to_two_short_pieces_is_two_stubs(tmp_path):
    found = debris(build(tmp_path, STUB, "stub"))["stub"]
    assert len(found) == 2
    assert all(f["axis"] == "y" and f["length"] < 7 and f["parent"] >= 19 for f in found)
    assert sorted(round(f["spot"][1]) for f in found) == [3, 17]


def test_a_round_beside_a_square_edge_of_the_same_kind_is_a_mix(tmp_path):
    (f,) = debris(build(tmp_path, MIXED, "mixed"))["mixed"]
    assert f["kind"] == "top (along y)" and "round" in f["text"] and "square" in f["text"]


def test_a_bore_through_a_45_chamfer_clashes(tmp_path):
    found = debris(build(tmp_path, CLASH, "clash"))["clash"]
    assert found and "45°" in found[0]["text"]
    assert 15 < found[0]["spot"][0] < 20


def test_a_box_overrunning_another_by_a_fraction_of_a_line_leaves_micro_steps(tmp_path):
    found = debris(build(tmp_path, STEP, "step"))["step"]
    assert found and all(f["spot"][0] > 19.9 for f in found)


def test_the_warning_names_the_body_and_caps_each_family(tmp_path):
    src = "\n".join(f"translate([{30 * i}, 0, 0]) {{ {STUB} }}" for i in range(3))
    build(tmp_path, src, "many")
    lines = warnings(tmp_path / "many.stl", names=["a", "b", "c"])
    stubs = [w for w in lines if w.startswith("revision debris, stub")]
    assert len(stubs) == 3 and all(": a: " in w or ": b: " in w or ": c: " in w for w in stubs)
    assert "and 3 more stubs" in lines
