"""The g-code bridge check: every ;TYPE:Bridge region listed, a long one flagged however Orca crosses it."""

from pathlib import Path

from shop.bridges import bridges, warnings

ROOT = Path(__file__).resolve().parents[1]

GCODE = """\
;LAYER_CHANGE
;Z:5.2
;TYPE:Outer wall
G1 X0 Y0 E1
G1 X100 Y0 E1
;TYPE:Bridge
G1 X10 Y10 F3000
G1 X10 Y13 E.1
G1 X11 Y13
G1 X11 Y10 E.1
;TYPE:Internal Bridge
G1 X0 Y50 E.5
;LAYER_CHANGE
;Z:9.4
;TYPE:Bridge
G1 X20 Y20
G1 X20 Y22.5 E.1
G1 X20.4 Y22.5 E.01
G1 X20.4 Y20 E.1
G1 X60 Y20
G1 X60 Y22.5 E.1
;TYPE:Inner wall
G1 X0 Y0 E1
"""


def test_each_bridge_region_has_its_z_extent_length_and_stroke():
    a, b = bridges(GCODE.splitlines())
    assert (a["z"], a["x"], a["y"], a["length"], a["span"]) == (5.2, (10, 11), (10, 13), 3, 3)
    assert (b["z"], b["x"], b["length"], b["span"]) == (9.4, (20, 60), 40, 2.5)


def test_internal_bridges_and_travel_are_not_bridges():
    assert all(b["x"][1] <= 60 and b["y"][1] < 50 for b in bridges(GCODE.splitlines()))


def test_a_region_long_one_way_is_flagged_though_its_strokes_are_short(tmp_path):
    g = tmp_path / "p.gcode"
    g.write_text(GCODE)
    (w,) = warnings(g)
    assert "z 9.4" in w and "40.0 mm long" in w


def test_rear_exhaust_test_plate_as_printed_flags_the_57mm_bridge_at_z_58_8():
    g = ROOT / "plates/out/rear-exhaust-test-asa.gcode"
    found = bridges(g.open(errors="replace"))
    long = [b for b in found if b["length"] > 10]
    assert [(b["z"], round(b["length"])) for b in long] == [(58.8, 57)]
    assert sum(b["z"] == 26.6 for b in found) == 4     # the counterbore seats: short, listed, not flagged
