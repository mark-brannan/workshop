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

# STUB's strip with a 9 mm gap: 5.5 mm pieces either side of a void wider than they are, as the wiper's cleat over its bristles.
CLEAT = """
cube([2, 20, 16]);
difference() {
    translate([2, 0, 10]) cube([2, 20, 4]);
    translate([1, 5.5, 0]) cube([4, 9, 20]);
}
"""


# An outline with a jog of `w` in one side, run 10 up: an upright step and nothing else.
def jog(w: float) -> str:
    return f"linear_extrude(10) polygon([[0, 0], [20, 0], [20, 10], [10, 10], [10, {10 - w}], [0, {10 - w}]]);"


# The lux capsule's saddle: a disc cut round a tube under it, two screw bores whose counterbores reach within 0.2 of its side.
SADDLE = """
$fn = 120;
difference() {
    translate([0, 0, -9.6]) cylinder(d = 33, h = 12.6);
    translate([-50, 0, -19.05]) rotate([0, 90, 0]) cylinder(r = 19.25, h = 100);
    for (s = [-1, 1]) translate([0, s * 14.3, -30]) { cylinder(d = 2.4, h = 40); cylinder(d = 4, h = 27); }
}
"""

# An M10 thread through a block, as k2-plus-y's sockets.
THREAD = """
include <BOSL2/std.scad>
include <BOSL2/threading.scad>
difference() {
    translate([-8, -8, 0]) cube([16, 16, 10]);
    translate([0, 0, 5]) threaded_rod(d = 10, l = 10.02, pitch = 1, internal = true, bevel = false, $slop = 0.1, $fn = 64);
}
"""

# A 1.6 flange with a 0.6 lead-in chamfer on its top edges, cut round: the heater-fan spigot gauge's flange.
FLANGE = """
$fn = 48;
intersection() {
    hull() { translate([-20, -20, 0]) cube([40, 40, 1.0]); translate([-19.4, -19.4, 0]) cube([38.8, 38.8, 1.6]); }
    cylinder(d = 46, h = 10);
}
"""

FIXTURES = Path(__file__).parent / "fixtures"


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


def test_pieces_either_side_of_a_void_wider_than_they_are_are_not_stubs(tmp_path):
    assert debris(build(tmp_path, CLEAT, "cleat"))["stub"] == []


def test_an_upright_jog_under_a_line_is_quiet_until_it_is_a_sliver(tmp_path):
    assert debris(build(tmp_path, jog(0.25), "jog"))["step"] == []
    (f,) = debris(build(tmp_path, jog(0.05), "sliver"))["step"]
    assert "riser" in f["text"] and abs(f["spot"][0] - 10) < 0.1


def test_a_bore_into_a_curved_underside_does_not_clash(tmp_path):
    assert debris(build(tmp_path, SADDLE, "saddle"))["clash"] == []


def test_a_thread_does_not_clash_with_its_own_flanks(tmp_path):
    assert debris(build(tmp_path, THREAD, "thread"))["clash"] == []


def test_a_flange_cut_round_is_a_curve_not_square_edges_beside_its_chamfer(tmp_path):
    assert debris(build(tmp_path, FLANGE, "flange"))["mixed"] == []


def test_the_wiper_bare_at_1d4f60f_still_shows_each_family():
    """The k2-nozzle-wiper bare the families were tuned on: the holder block's lumps, the driver bores' bites in the cleat's
    45° face, a round stopping in a square edge, and the 1.0 masks' 0.01 slivers. Its cleat over the bristles is quiet."""
    mesh = trimesh.load(FIXTURES / "wiper-bare-1d4f60f.stl", force="mesh")
    bodies = sorted(mesh.split(only_watertight=False), key=lambda b: (round(b.bounds[0][1], 1), round(b.bounds[0][0], 1)))
    mount, holder = (debris(b) for b in bodies[:2])
    assert sorted(round(f["spot"][1]) for f in holder["stub"] if f["size"] > 50) == [3, 17]
    assert mount["stub"] == []
    assert sorted(round(f["spot"][1]) for f in mount["clash"]) == [3, 17] and all("45°" in f["text"] for f in mount["clash"])
    assert mount["mixed"] and holder["mixed"]
    assert any(f["text"].startswith("a 0.01 mm ledge") for f in holder["step"])


def test_the_warning_names_the_body_and_caps_each_family(tmp_path):
    src = "\n".join(f"translate([{30 * i}, 0, 0]) {{ {STUB} }}" for i in range(3))
    build(tmp_path, src, "many")
    lines = warnings(tmp_path / "many.stl", names=["a", "b", "c"])
    stubs = [w for w in lines if w.startswith("revision debris, stub")]
    assert len(stubs) == 3 and all(": a: " in w or ": b: " in w or ": c: " in w for w in stubs)
    assert "and 3 more stubs" in lines
