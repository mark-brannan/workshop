"""Rear exhaust shell B1 and its slide door: sizes, closed solids, nothing flat overhead on the bed,
the door seated in its slot with clearance, shut when in and clear when pulled, and the chute on the
side the screw ears say."""

import importlib.util
import shutil
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest
import trimesh
from shop.scad import build_scad, find_openscad
from shop.contact import as_solid
from shop.formulas.hinge import friction_circle
from shop.formulas.materials import material
from shop.testing import ray_hits, seated_overlap
from shop.travel import check_travel, format_travel
from shop.viewer import Body

HERE = Path(__file__).parent
pytestmark = pytest.mark.skipif(find_openscad() is None, reason="openscad not found")
D, CX, Y_B, Y_DOOR, Y_END = 29.0, 40.5, -50.6, -70.6, -85.2
MID = D / 2   # a depth through the plenum, clear of the flat face's wall
EARS = [(15.0, 67.1), (66.0, 67.1)]
HEAD = "include <model.scad>\n"


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    d = tmp_path_factory.mktemp("exhaust")
    shutil.copy(HERE / "model.scad", d / "model.scad")
    for n, tail in (("shell", ""), ("door", ""), ("fit", ""), ("pulled", "door_pull = 60;\n")):
        part = "fit" if n == "pulled" else n
        (d / f"part-{n}.scad").write_text(HEAD + f'part = "{part}";\n' + tail)
    return {n: trimesh.load(build_scad(d / f"part-{n}.scad", d, n, render=False)["stl"]) for n in ("shell", "door", "fit", "pulled")}


def test_shell_bounds_volume_closed(built):
    s = built["shell"]
    assert s.is_watertight
    assert np.allclose(s.bounds, [[-155.6, -87.8, 0], [155.6, -Y_END, D]], atol=0.05)   # on the bed: y turned over
    assert 125_000 < s.volume < 160_000
    assert len(s.split()) == 1


def test_door_bounds_volume_closed(built):
    d = built["door"]
    assert d.is_watertight
    assert np.allclose(d.bounds, [[-22.7, D / 2 + 0.5, 0], [22.7, D / 2 + D + 3.3, 8]], atol=0.05)
    assert 2800 < d.volume < 3800


@pytest.mark.parametrize("part", ["shell", "door"])
def test_nothing_flat_overhead_on_the_bed(built, part):
    m = built[part]
    n, c, a = m.face_normals, m.triangles_center, m.area_faces
    flat = (n[:, 2] < -np.cos(np.radians(45)) - 1e-3) & (c[:, 2] > 0.01)
    # the shell's known flats, under each raised top (y turned over): the rim strip over its opening, the tabs where the window
    # cuts it, the corbel bosses' undersides; propped at the print stage as the test plate does. Nothing flat anywhere else
    rims = (np.abs(np.abs(c[:, 0]) - 105) < 35) & (c[:, 1] > -51) & (c[:, 1] < -40) if part == "shell" else np.zeros(len(c), bool)
    # each chute screw's wing seat: a 6.4 bridge between its two 45 degree webs, the curled wall its third side (owner,
    # 2026-12-10: "I want you to flatten it"; very short overhangs supported around them are fine); the rest of the wing's
    # underside lies on the webs or overhangs 0.6 past them
    seats = (np.min([np.abs(c[:, 0] - x) for x in (15, 66)], axis=0) < 5) & (np.abs(c[:, 1] + 67.1) < 5.1) \
        if part == "shell" else np.zeros(len(c), bool)
    assert a[flat & ~rims & ~seats].sum() < 1.0, c[flat & ~rims & ~seats][:5]
    assert a[flat & rims].sum() < 300, a[flat & rims].sum()
    assert a[flat & seats].sum() < 80, a[flat & seats].sum()


def test_door_seats_clear_of_the_shell(built, tmp_path):
    # both in their print poses; the move is the hand's: door stood up and slid in, shell left face down
    place = f"translate([0, 0, {D}]) rotate([180, 0, 0]) rotate([90, 0, 0]) translate([{CX}, {-D / 2}, {-(Y_DOOR - 0.3)}])"
    assert seated_overlap(tmp_path, built["shell"], built["door"], place) == 0
    nudged = place.replace("rotate([90, 0, 0])", "translate([0, 0.5, 0]) rotate([90, 0, 0])")
    assert seated_overlap(tmp_path, built["shell"], built["door"], nudged) > 10      # 0.3 a side: half a millimetre off rubs


def test_door_shuts_the_throat_and_clears_it(built):
    for x in (CX - 19, CX, CX + 19):
        for z in (3, MID, D - 4):
            shut = [h[1] for h in ray_hits(built["fit"], (x, 0, z), (0, -1, 0))]
            assert shut and shut[0] == pytest.approx(Y_DOOR - 0.3, abs=0.01), (x, z)   # the door, 20 below the pill's line
            assert ray_hits(built["pulled"], (x, 0, z), (0, -1, 0)) == [], (x, z)


def test_chute_is_on_the_ears_side_not_its_mirror(built):
    s = built["fit"]
    for x, y in EARS:
        assert ray_hits(s, (x, y, 100), (0, 0, -1)) == []                 # screw holes run clean through
        assert len(ray_hits(s, (-x, y, 100), (0, 0, -1))) == 0 and s.bounds[1][1] > y   # mirrored: no shell there at all
    assert ray_hits(s, (CX, 40, 100), (0, 0, -1))[0][2] == pytest.approx(D, abs=0.01)  # the flat face covers the chute
    assert len(ray_hits(s, (CX, 40, 100), (0, 0, -1))) == 2               # and nothing but the face: open to the panel


def test_recess_shoulders_slope_from_a_wide_mouth_to_the_throat(built):
    s, floor = built["pulled"], Y_B + 2.4
    for sx in (-1, 1):
        drop = lambda off: ray_hits(s, (CX + sx * off, floor + 15, MID), (0, -1, 0))[0][1]   # from under the fin
        assert drop(44) == pytest.approx(floor, abs=0.01)             # outside the mouth: the pill's floor
        a, b, c = drop(34), drop(29), drop(24)                        # inside it: a slope, falling toward the throat
        assert floor - 2 > a > b > c > Y_DOOR, (sx, a, b, c)
        assert 0.8 < (a - b) / 5 < 1.5 and 0.8 < (b - c) / 5 < 1.5    # about 45 degrees or steeper, and straight
        assert abs(ray_hits(s, (CX, Y_DOOR + 1, MID), (sx, 0, 0))[0][0] - CX) == pytest.approx(21, abs=0.01)   # the 42 throat


def test_each_rib_is_open_but_for_one_thin_fin(built):
    s, xi, y, tv, run = built["fit"], CX - 22.38, Y_B + 2.4 + 22, 1.3, 14.0
    for dx in (4, 13):                                                # two lines thick, leaning down into the chute
        ys = [h[1] for h in ray_hits(s, (xi - dx, y + dx + 5, MID), (0, -1, 0))]
        assert ys[0] - ys[1] == pytest.approx(tv, abs=0.01), dx
    for yy in (y - 6, y + run + 8):                                   # below and above it, straight across: open to the plenum
        assert all(h[0] < xi - 40 for h in ray_hits(s, (CX, yy, MID), (-1, 0, 0))), yy


def test_cutaway_opens_the_back_under_each_outlet_and_the_box_bracket_seats_over_it(tmp_path):
    shutil.copy(HERE / "model.scad", tmp_path / "model.scad")
    m = {}
    for n in ("shell_mounted", "fit", "bracket_left", "bracket_right"):
        (tmp_path / f"part-{n}.scad").write_text(HEAD + f'part = "{n}";\n')
        m[n] = trimesh.load(build_scad(tmp_path / f"part-{n}.scad", tmp_path, n, render=False)["stl"])
    s = m["fit"]                                                       # model frame: x across, y up, z out from the panel
    assert m["shell_mounted"].is_watertight and len(m["shell_mounted"].split()) == 1   # the screw pads stay attached
    for sx in (-1, 1):
        assert ray_hits(s, (sx * 105, 35, 100), (0, 0, -1)) == []     # the window: straight through the back to the panel
        assert ray_hits(s, (sx * 105, 10, 100), (0, 0, -1))[0][2] == pytest.approx(29, abs=0.01)   # below it, the back
        for dx in (-26.5, 26.5):
            assert ray_hits(s, (sx * 105 + dx, 47, 100), (0, 0, -1))[0][2] == pytest.approx(18 - 1.2, abs=0.05)   # each pad kept: its V's back face, 45 degrees from z 18 at the top
    for n, sx in (("bracket_left", -1), ("bracket_right", 1)):
        b = m[n]                                                       # mounted frame: x across, -y out from the panel, z up
        assert b.is_watertight and len(b.split()) == 1
        assert b.bounds[0][2] == pytest.approx(50.6 - 30 - 1.85, abs=0.05)   # the box, down the back
        assert b.bounds[1][2] == pytest.approx(80, abs=0.05) and b.bounds[0][1] == pytest.approx(-52, abs=0.05)
        assert seated_overlap(tmp_path, m["shell_mounted"], b, "translate([0, 0, 0])") == pytest.approx(0, abs=1e-6)   # friction: line on line
        down = [h[2] for h in ray_hits(b, (sx * 105, -40, 100), (0, 0, -1))]   # down the outlet past the back: no floor
        assert len(down) == 2, down                                    # only the box's own bottom
        assert 50.6 - 30 < down[0] < 45, down                          # ramped: the floor climbs from the lip to the front


def test_gauge_is_the_window_and_two_box_slices_and_each_box_seats_as_designed(tmp_path):
    shutil.copy(HERE / "model.scad", tmp_path / "model.scad")
    shutil.copy(HERE / "part-gauge.scad", tmp_path / "part-gauge.scad")
    g = trimesh.load(build_scad(tmp_path / "part-gauge.scad", tmp_path, "gauge", render=False)["stl"])
    window, box, over = sorted(g.split(), key=lambda b: (round(b.bounds[0][1], 1), round(b.bounds[0][0], 1)))
    for b in (window, box, over):
        assert b.is_watertight and b.bounds[0][2] == pytest.approx(0, abs=0.01)
        n, c, a = b.face_normals, b.triangles_center, b.area_faces
        assert a[(n[:, 2] < -0.708) & (c[:, 2] > 0.01)].sum() < 1.0          # nothing flat overhead on the bed
    assert window.bounds[1][2] == pytest.approx(5.4, abs=0.01)                # back 2.4 and the lip 3 standing on it
    assert box.bounds[1][2] == pytest.approx(11.4, abs=0.01)                  # through back and lip, and 6 out
    assert 3000 < window.volume < 6000 and 2500 < box.volume < 5000 and over.volume > box.volume
    # the hand's move from the box's print pose into the window's: turned about the bed's normal, set down inside
    at_size = "translate([-40, -7.15, -6]) rotate([0, 0, 180])"
    assert seated_overlap(tmp_path, window, box, at_size) == pytest.approx(0, abs=1e-6)        # line on line
    assert seated_overlap(tmp_path, window, box, at_size.replace("-40,", "-39.5,")) > 10       # and it engages
    ov = seated_overlap(tmp_path, window, over, "translate([40, -7.05, -6]) rotate([0, 0, 180])")
    assert 30 < ov < 120, ov                                                  # +0.1 a side: interference by design, to sand


def test_cutaway_bracket_prints_mouth_down_with_no_flat_roof(tmp_path):
    """Owner, 2026-12-08: it need not be printed with a horizontal overhang at all."""
    m = _part(tmp_path, "brackets")
    assert len(m.split()) == 2 and m.bounds[0][2] == pytest.approx(0, abs=0.01)
    n, c, a = m.face_normals, m.triangles_center, m.area_faces
    flat = (n[:, 2] < -0.99) & (c[:, 2] > 0.3)
    assert a[flat].sum() < 250, (a[flat].sum(), m.bounds)    # screw seats, tab ends and the gussets' tops, not a 59 x 29 roof


def test_lip_side_gussets_span_the_top_inside_and_the_top_has_a_fillet_into_the_back(tmp_path):
    shutil.copy(HERE / "model.scad", tmp_path / "model.scad")
    (tmp_path / "part-s.scad").write_text(HEAD + 'part = "fit";\n')
    s = trimesh.load(build_scad(tmp_path / "part-s.scad", tmp_path, "s", render=False)["stl"])
    up = lambda x, y: ray_hits(s, (x, y, -100), (0, 0, 1))[0][2]   # from the panel side, the first face met
    for sx in (-1, 1):
        # R4 fillet, 0.5 under the top wall, on each window's inner side: past its outer side the wall runs into the gusset
        assert up(sx * (105 - 31.5 - 3), 47.7) == pytest.approx(26.6 - 4 + (4**2 - 3.5**2) ** 0.5, abs=0.1)
        for x in (sx * 105 - 31.5 - 1, sx * 105 + 31.5 + 1):         # in line with the lip's sides, each side of the box
            outer = x * sx > 105
            # along the top's whole inside, from the panel; on the outer side the wall takes it in down to the round end
            assert up(x, 48.2 - 10) == pytest.approx(0 if outer else 10, abs=0.1)
            assert up(x, 48.2 - 15) == pytest.approx(15, abs=0.1)            # its face 45 degrees down to the back
        for x in (sx * 105 - 31.5 + 0.9, sx * 105 + 31.5 - 0.9):     # each screw pad runs across the wall line to its gusset,
            assert up(x, 48.2 - 2) == pytest.approx(0, abs=0.01)             # and carries a magnet foot on to the panel face
        for x in (sx * 105 - 28, sx * 105 + 28):                     # one foot each side of each outlet, on the pad's middle:
            assert up(x, 48.2 - 4.5) == pytest.approx(3.2, abs=0.02)         # a pocket 3.2 deep, open to the panel
            for dx, dy in ((3.7, 0), (-3.7, 0), (0, -3.7)):                  # walled all round, the raised top its fourth side
                assert up(x + dx, 48.2 - 4.5 + dy) == pytest.approx(0, abs=0.01)
        for x in (sx * 105 - 26.5 + 2.5, sx * 105 + 26.5 - 2.5):     # each screw pad 9 deep, walled 1.6 in front of the pilot at z 9, then 45 up,
            assert up(x, 48.2 - 8.8) == pytest.approx(9 - 1.3 - 1.6, abs=0.05)
            assert all(h[2] > 20 for h in ray_hits(s, (x, 48.2 - 9.5, -100), (0, 0, 1)))   # and nothing under it
        assert up(sx * 105, 17.55 - 1.5) == pytest.approx(26.6, abs=0.01)     # nothing under the window's lip
    for x in (40.5 - 45.5, 40.5 + 45.5):                                      # two more inside, on the pill's floor each side of the basin
        assert up(x, -48.2 + 3.7) == pytest.approx(3.2, abs=0.02)             # a pocket open to the panel,
        assert up(x, -48.2 + 7.4) == pytest.approx(0, abs=0.01)               # walled on the plenum's side
    assert up(0, 48.2 - 3.7) == pytest.approx(3.2, abs=0.02) and up(0, 48.2 - 7.4) == pytest.approx(0, abs=0.01)   # and one under the top wall's middle
    assert s.bounds[0][1] == pytest.approx(-85.2, abs=0.05) and not len(ray_hits(s, (-12, -54.3, -100), (0, 0, 1)))   # no ear outside the rim


def test_default_shell_is_the_thin_cutaway(tmp_path):
    # part-shell.scad, as `shop build` makes the shell's 3MF: 29 deep, a window under each outlet
    shutil.copy(HERE / "model.scad", tmp_path / "model.scad")
    shutil.copy(HERE / "part-shell.scad", tmp_path / "part-shell.scad")
    s = trimesh.load(build_scad(tmp_path / "part-shell.scad", tmp_path, "shell", render=False)["stl"])
    assert s.is_watertight and len(s.split()) == 1
    assert s.bounds[1][2] == pytest.approx(29, abs=0.05)                     # the flat face at 29
    assert ray_hits(s, (-105, -35, -100), (0, 0, 1)) == []                   # the window under the left outlet (y turned over)


def _part(tmp_path, name):
    shutil.copy(HERE / "model.scad", tmp_path / "model.scad")
    (tmp_path / f"{name}.scad").write_text(HEAD + f'part = "{name}";\n')
    return trimesh.load(build_scad(tmp_path / f"{name}.scad", tmp_path, name, render=False)["stl"])


def test_cutout_stays_where_1503481_has_it(tmp_path):
    """Owner, 2026-12-07: the cutout's place against the holes and the pill is invariant. Numbers from 1503481's mesh."""
    s = _part(tmp_path, "shell")                                # as printed: y mirrored by the turn, the panel face up
    v = s.vertices[s.vertices[:, 2] < 19]                       # the panel-side half
    assert [v[:, 0].min(), v[:, 0].max()] == pytest.approx([-155.6, 155.6], abs=0.05)
    assert -s.vertices[:, 1].min() == pytest.approx(85.4 + 2.4, abs=0.05)   # the chute cover's lip: a wall over the hole's top edge
    assert -v[:, 1].min() == pytest.approx(87.8 - 25 * np.tan(np.radians(30)), abs=0.05)   # its roof 30 off vertical, down to the flat face
    assert -v[np.abs(v[:, 0]) > 100, 1].max() == pytest.approx(-50.6, abs=0.05)  # the pill's bottom, clear of the chute's foot
    for x in (15.0, 66.0):
        assert not len(ray_hits(s, (x, -67.1, -100), (0, 0, 1))), f"no chute screw hole at x {x}"
        assert len(ray_hits(s, (x, -67.1 - 2.5, -100), (0, 0, 1))), f"hole at x {x} is not where it was"


def test_outlet_brackets_are_interchangeable(tmp_path):
    """Owner, 2026-12-09: the two brackets are one part, either side."""
    left, right = _part(tmp_path, "bracket_left"), _part(tmp_path, "bracket_right")
    left.apply_translation([105, 0, 0])
    right.apply_translation([-105, 0, 0])
    assert left.volume == pytest.approx(right.volume, rel=1e-4)
    assert np.allclose(left.bounds, right.bounds, atol=0.02)
    a, b = np.asarray(left.vertices), np.asarray(right.vertices)
    gap = np.linalg.norm(a[:, None] - b[None], axis=2)
    assert gap.min(axis=1).max() < 0.05 and gap.min(axis=0).max() < 0.05


def test_bracket_screw_head_sits_on_a_flat_seat_in_a_corbel_with_nothing_mid_air(tmp_path):
    """Owner, 2026-12-10: no countersink; M3 flat or pan head self-tappers on a flat seat, its small overhang as it
    prints is fine; the 45 degree corbel holds the bracket up as it prints and adds strength. Found from the mouth side:
    the seat 1.6 above the shell face all round the hole, the whole ring on solid, and outside the bore the corbel's
    45 degree face no higher than the seat, so nothing starts mid-air."""
    b = _part(tmp_path, "bracket_right")          # rotate([90, 0, 0]): the model's y is up here, its z is -y
    for x in (105 - 26.5, 105 + 26.5):
        assert ray_hits(b, (x, -9.0, 100), (0, 0, -1)) == []                  # the clearance hole, straight through
        for dx, dy in ((2.4, 0), (-2.4, 0), (0, 2.4), (0, -2.4), (1.7, 1.7), (-1.7, -1.7), (1.7, -1.7), (-1.7, 1.7)):
            z = ray_hits(b, (x + dx, -9.0 + dy, 100), (0, 0, -1))[0][2]
            assert z == pytest.approx(50.6 + 1.6, abs=0.05)                   # flat, all the way round the ring
        k = 1 if x > 105 else -1                                             # toward the side wall
        z = ray_hits(b, (x - k * 2.4, -9.0 - 2.4, 100), (0, 0, -1))[0][2]   # just past the bore's rim: the gusset's 45 degree face
        assert 50.6 + 1.6 < z < 55.0
        z = ray_hits(b, (105 + k * (29.65 - 1.8), -(5.85 + 6.6), 100), (0, 0, -1))[0][2]   # the lobe past the bore on the side wall
        assert z == pytest.approx(55.0, abs=0.05)                            # flat, the lid's rest (owner, 2026-12-10)


def test_test_print_is_the_main_model(tmp_path):
    """README, Test print. The bodies in the plate that prints are the main assembly's own left bracket and the main
    shell cut round the left window, volume and size; and part-test-plate.scad sets nothing but `part`, so no option is
    pinned. A redrawn piece, a pinned option or a bracket that has drifted from the assembly's fails here."""
    own = [ln for ln in (HERE / "part-test-plate.scad").read_text().splitlines() if ln.strip() and not ln.startswith("//")]
    assert own == ["include <model.scad>", 'part = "test_plate";']
    for f in ("model.scad", "part-test-plate.scad"):
        shutil.copy(HERE / f, tmp_path / f)

    def mesh(n, src, part=None):
        (tmp_path / f"part-{n}.scad").write_text(f"include <{src}>\n" + (f'part = "{part}";\n' if part else ""))
        return trimesh.load(build_scad(tmp_path / f"part-{n}.scad", tmp_path, n, render=False)["stl"])

    printed = mesh("printed", "part-test-plate.scad").split(only_watertight=False)
    for n, part in (("bracket", "bracket_left"), ("shell", "test_shell_mounted")):
        main = mesh(n, "model.scad", part)
        same = [b for b in printed if b.volume == pytest.approx(main.volume, rel=1e-5)
                and np.allclose(sorted(b.extents), sorted(main.extents), atol=1e-2)]
        assert len(same) == 1, f"the test print has no body that is the main model's {part}"
        view = mesh(n + "_view", "part-test-plate.scad", part)       # as the test print's 3D view draws it
        assert view.volume == pytest.approx(main.volume, rel=1e-6) and np.allclose(view.bounds, main.bounds, atol=1e-3)


def test_bracket_alone_is_the_main_models_bracket(tmp_path):
    """AGENTS.md, Derived prints: part-bracket.scad sets only `part`, and its one body is the assembly's bracket."""
    own = [ln for ln in (HERE / "part-bracket.scad").read_text().splitlines() if ln.strip() and not ln.startswith("//")]
    assert own == ["include <model.scad>", 'part = "bracket_print";']
    printed, main = _part(tmp_path, "bracket_print"), _part(tmp_path, "bracket_left")
    assert len(printed.split(only_watertight=False)) == 1
    assert printed.volume == pytest.approx(main.volume, rel=1e-5)
    assert np.allclose(sorted(printed.extents), sorted(main.extents), atol=1e-2)
    assert printed.bounds[0][2] == pytest.approx(0, abs=1e-3)       # on the bed


# The gravity vent's cone hinge (pencil, unprinted). The tests seat the printed lid in the printed bracket: each mesh in
# its print pose, the lid carried to where it is used by a turn and a slide, never a mirror. The lid is its own mirror
# image left to right, so a mirrored lid would seat as well; what engages is checked instead: roofs, stops, lips, detent.
PX, X0, VENT_Y, ZFI = 105.0, 105 - 29.65, 55.0, 50.15   # port centre; one side wall's inside; the lid's underside; the front wall's inside
PY, PZ = 15.0, -3.5      # the cones' axis in the vent's frame: in from the front wall, and below the lid's underside
RUN, OPEN = 5.0, 65      # the cones' way in, panel-side of home; the stop
LID_Y = 26 - (5.85 + 52) / 2   # where the plate of two lids lays the right-hand one
HEADS = [((i - 2.5) * 6.5, ZFI - 13 + LID_Y) for i in range(6)]   # the six weight screws, on that lid as it prints
HEAD_D, HEAD_H, SCREW_G = 5.6, 2.4, 0.5   # an M3 x 4 pan-head self-tapper: head across and tall, grams (all pencil)


@pytest.fixture(scope="module")
def vent(tmp_path_factory):
    """The printed meshes, each as it prints: the right-hand bracket, mouth down; one lid, top face down; and stand-ins
    for the six weight screws' heads on that lid's bar."""
    d = tmp_path_factory.mktemp("vent")
    brackets, lids = _part(d, "brackets"), _part(d, "vent_lids")
    bracket = next(b for b in brackets.split() if b.centroid[0] > 0)
    lid = next(b for b in lids.split() if b.centroid[1] > 0)
    top = lid.bounds[1][2]                                       # the bar's foot, up
    heads = trimesh.util.concatenate([trimesh.creation.cylinder(radius=HEAD_D / 2, height=HEAD_H, sections=48,
                                                                transform=trimesh.transformations.translation_matrix((x, y, top + HEAD_H / 2)))
                                      for x, y in HEADS])
    return {"bracket": bracket, "lid": lid, "lids": lids, "heads": heads}


def _in_use(a=0.0, slide=0.0, lift=0.0, mate="bracket"):
    """The hand's move from the lid's print pose to the outlet: stood up into the vent's frame, turned `a` degrees open
    about its cones, slid toward the panel and lifted, then carried into the mate's own print pose."""
    use = (f"translate([{X0}, {VENT_Y}, {ZFI}]) rotate([-90, 0, 0]) "
           f"translate([0, {PY + slide}, {PZ + lift}]) rotate([{a}, 0, 0]) translate([0, {-PY}, {-PZ}]) "
           f"rotate([90, 0, 0]) translate([{-X0}, {-VENT_Y}, {-ZFI}]) "
           f"rotate([90, 0, 0]) translate([{PX}, 0, {-(VENT_Y + 1)}]) translate([0, {-LID_Y}, 0])")
    into = {"bracket": f"translate([40, 0, 80]) rotate([-90, 0, 0]) translate([{-PX}, 0, 0])",     # mouth down, as `brackets` lays it
            "shell": f"translate([0, 0, {D}]) rotate([180, 0, 0])"}[mate]                           # flat face down
    return f"{into} {use}"


def _clash(tmp_path, vent, a=0.0, slide=0.0, lift=0.0, what="lid"):
    return seated_overlap(tmp_path, vent["bracket"], vent[what], _in_use(a, slide, lift))


@pytest.mark.parametrize("angle", range(0, OPEN + 1, 5))
def test_vent_lid_swings_from_shut_to_its_stop_clear_of_the_bracket(tmp_path, vent, angle):
    """Shut, the lid is drawn 0.05 off its seat and its cones 0.05 off their floors; on the way up nothing touches: not
    the tail on the box's ramped floor, the bar or its screws' heads on the ramp, the cones in their grooves, or the
    lid's edges on the bosses, lips and strips."""
    assert _clash(tmp_path, vent, angle) < 0.01
    assert _clash(tmp_path, vent, angle, what="heads") < 0.01


@pytest.mark.parametrize("angle", [0, 30, OPEN])
def test_vent_lid_and_its_weights_swing_clear_of_the_shell(tmp_path, built, vent, angle):
    """Open, the bar swings toward the panel, over the window in the shell's back."""
    for what in ("lid", "heads"):
        assert seated_overlap(tmp_path, built["shell"], vent[what], _in_use(angle, mate="shell")) < 0.01


def _assembly():
    spec = importlib.util.spec_from_file_location("exhaust_assembly", HERE / "assembly.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _mounted(mesh, *moves):
    """A printed mesh carried from its print pose to the assembly's frame: turns about x (degrees) and shifts (x, y, z), in order."""
    m = mesh.copy()
    for v in moves:
        m.apply_transform(trimesh.transformations.translation_matrix(v) if isinstance(v, tuple)
                          else trimesh.transformations.rotation_matrix(np.radians(v), [1, 0, 0]))
    return m


@pytest.fixture(scope="module")
def swing(built, vent):
    """The printed meshes as mounted, right-hand outlet: what swings, and what stays put."""
    lid = (PX, -LID_Y, -(VENT_Y + 1)), 180
    return {"moves": {n: _mounted(vent[n], *lid) for n in ("lid", "heads")},
            "fixed": {"bracket": _mounted(vent["bracket"], (-40, 0, -80), 90, (PX, 0, 0), 90), "shell": _mounted(built["shell"], (0, 0, -D), 180, 90)}}


def _meeting_place(t, mesh, fixed, past=0.05):
    """Where the part and what it meets share volume, `past` degrees beyond the contact: the shared pieces' centres."""
    both = as_solid("part", mesh).moved(t.joint.at(t.meets.at + past)).body ^ as_solid("fixed", fixed[t.meets.body]).body
    return np.array([np.reshape(c.bounding_box(), (2, 3)).mean(axis=0) for c in both.decompose() if c.volume() > 1e-4])


def test_vent_hinge_is_on_the_printed_lids_cone_points(swing):
    lid, hinge = swing["moves"]["lid"], _assembly().VENT_HINGE
    for k in (0, 1):                                             # the cones' tips are the lid's furthest points below its plate
        low = lid.vertices[lid.vertices[:, 2] < VENT_Y - 0.5]
        tip = low[np.abs(low[:, 0] - [low[:, 0].min(), low[:, 0].max()][k]) < 1e-3]
        assert np.allclose((tip.min(axis=0) + tip.max(axis=0))[1:] / 2, hinge.point[1:], atol=0.01)


def test_vent_lid_swings_clear_all_the_way_from_shut_to_its_stop(swing):
    """The whole range, not only every fifth degree: the lid, and its weight screws' heads."""
    for name, mesh in swing["moves"].items():
        t = check_travel(f"vent lid's {name}" if name == "heads" else "vent lid", mesh, swing["fixed"], _assembly().VENT_HINGE)
        print("\n" + format_travel(t))
        assert t.clear, t.meets


def test_vent_lid_first_meets_the_stop_strips_opening_and_the_screw_gussets_shutting(swing):
    lid, fixed, hinge = swing["moves"]["lid"], swing["fixed"], _assembly().VENT_HINGE
    opening = check_travel("vent lid, past its stop", lid, fixed, replace(hinge, hi=90))
    shutting = check_travel("vent lid, past shut", lid, fixed, replace(hinge, axis=(-1, 0, 0), hi=5))   # turned the other way, from shut
    print("\n" + format_travel(opening) + "\n" + format_travel(shutting))
    assert opening.meets.body == "bracket" and opening.meets.at == pytest.approx(hinge.hi, abs=0.05)
    at = _meeting_place(opening, lid, fixed)                     # a strip up each side wall, above the lid's plane
    assert len(at) == 2 and np.all(np.abs(np.abs(at[:, 0] - PX) - 28.25) < 0.1) and np.all(at[:, 2] > VENT_Y + 8), at
    assert shutting.meets.body == "bracket" and shutting.meets.at == pytest.approx(0, abs=0.01)
    at = _meeting_place(shutting, lid, fixed)                    # the gussets' flat tops, in the two panel-side corners
    assert np.all(np.abs(at[:, 2] - VENT_Y) < 0.1) and np.all(at[:, 1] > -14) and np.all(np.abs(at[:, 0] - PX) > 21), at


def test_the_views_vent_lids_carry_the_hinge_that_was_swept(monkeypatch):
    a, drawn = _assembly(), {}
    monkeypatch.setattr(a, "scad_body", lambda name, scad, defines=(), color="", ghost=True: Body(name, defines, color, ghost))
    monkeypatch.setattr(a, "write_viewer", lambda out, title, scenes: drawn.update({s.name: s.bodies for s in scenes}))
    a.write_3d()
    joints = {b.name: b.joint for b in next(iter(drawn.values())) if b.joint is not None}
    assert joints == {"left vent lid (printed)": a.VENT_HINGE, "right vent lid (printed)": a.VENT_HINGE}
    assert all(b.ghost for bodies in drawn.values() for b in bodies)


@pytest.mark.parametrize("angle", [68, 70])
def test_vent_lid_stops_at_65_on_the_side_walls_strips(tmp_path, vent, angle):
    """Owner, 2026-12-10: "try and support 65 degree opening". Past it the lid's top is in the strips."""
    assert _clash(tmp_path, vent, angle) > 3


@pytest.mark.parametrize("angle", [0, 20, 45, OPEN])
def test_vent_lid_cannot_lift_off_its_cones(tmp_path, vent, angle):
    """Owner, 2026-12-10, of the knife: a breath "can flip it up, back and then slipping down". Here a roof lies 0.3 over
    each cone: within that the lid is free, lifted 1 it is in the roofs. At 20 and 45 degrees nothing else is near."""
    assert _clash(tmp_path, vent, angle, lift=1) > 3
    if angle in (20, 45):
        assert _clash(tmp_path, vent, angle, lift=0.25) < 0.01


def test_vent_lid_shut_cannot_slide_out_toward_the_panel_or_past_its_closed_end(tmp_path, vent):
    for slide in (0.5, 1, 2.5, RUN):                 # toward the panel: its long edge is in the seat and the wall at once
        assert _clash(tmp_path, vent, 0, slide=slide) > 3, slide
    assert _clash(tmp_path, vent, 0, slide=-1) > 2   # toward the front wall: each groove's closed end


def test_vent_lid_open_is_held_home_by_a_detent_it_must_snap_over(tmp_path, vent):
    """Open, the seat no longer holds it. On its floors (lift 0) each cone meets a ridge 1.5 along the run; lifted to
    its roof (0.3) the ridge, 0.4 high, still stands in the way by a hair: a snap, by hand. Either side of it the run is clear."""
    for angle in (30, OPEN):
        assert _clash(tmp_path, vent, angle, slide=1.5) > 0.3
        assert 0.02 < _clash(tmp_path, vent, angle, slide=1.5, lift=0.3) < 0.4
        for slide in (0.5, 3, RUN):
            assert _clash(tmp_path, vent, angle, slide=slide, lift=0.3 if slide < RUN else 0) < 0.01, (angle, slide)


@pytest.mark.parametrize("tilt", [60, 70, 75])
def test_vent_lid_way_in_is_clear(tmp_path, vent, tilt):
    """It goes in tilted 60 to 75 degrees, tail down: down its own slope until each cone is over its way in, then
    straight down 6 to the run. Coming out is the same, backwards."""
    for lift in (0, 3, 6):
        assert _clash(tmp_path, vent, tilt, slide=RUN, lift=lift) < 0.01, lift
    for along in (4, 10, 20, 32):
        s, c = np.sin(np.radians(tilt)), np.cos(np.radians(tilt))
        assert _clash(tmp_path, vent, tilt, slide=RUN + along * c, lift=6 + along * s) < 0.01, along


def test_vent_lid_cannot_leave_by_its_way_in_unless_tilted_steeply(tmp_path, vent):
    """At 30 degrees, its cones over their ways in, the tail is still under the side lips."""
    assert _clash(tmp_path, vent, 30, slide=RUN, lift=6) > 1


ASA_G = 1.07e-3          # g/mm3


def _levers(lid):
    """The lid's centre and its screws', from the cones' axis, shut: toward the panel, and up, in use (mm)."""
    y0, z0 = ZFI - PY + LID_Y, 1 - PZ                                # the cones' axis, as the lid prints
    return y0 - lid.center_mass[1], z0 - lid.center_mass[2], y0 - HEADS[0][1], z0 - lid.bounds[1][2]


def _vent_moments(lid):
    """From the printed lid's mesh, top face down: per angle open, the pressure across the lid (Pa) its weight's moment
    about the cones balances, bare and with six screws. Positive closes. Nothing measured: ASA 1.07 g/cm3, each screw
    0.5 g at the bar's foot, the pressure taken as even over the lid's plan."""
    y0 = ZFI - PY + LID_Y                                            # the cones' axis, as the lid prints
    u, w, su, sw = _levers(lid)
    face = (lid.face_normals[:, 2] < -0.999) & (lid.triangles_center[:, 2] < 1e-3)   # its top face, on the bed
    lever = (lid.area_faces[face] * (y0 - lid.triangles_center[face, 1])).sum() * 1e-9   # m3: Pa times this is N m
    rows = []
    for a in range(0, OPEN + 1, 5):
        c, s = np.cos(np.radians(a)), np.sin(np.radians(a))
        bare = ASA_G * 1e-3 * lid.volume * 9.81 * (u * c - w * s) * 1e-3
        six = bare + 6 * SCREW_G * 1e-3 * 9.81 * (su * c - sw * s) * 1e-3
        rows.append((a, bare / lever, six / lever))
    return rows, np.degrees(np.arctan2(u, w))


def test_vent_lid_weight_closes_it_from_every_angle_bare_and_with_six_screws(vent):
    """Owner, 2026-12-09: "a very low Pa", and "an option to easily adjust". The bar's foot hangs below the cones' axis,
    so the weight pulls the lid shut at every angle up to its stop, bare or with all six screws in,
    friction aside; with the weight above the axis, as the knife's bar was, six screws would carry the open lid over centre."""
    lid = vent["lid"]
    assert lid.is_watertight
    rows, over = _vent_moments(lid)
    print(f"\nvent lid {lid.volume * 1.07e-3:.1f} g; bare it goes over centre at {over:.0f} degrees")
    print("open, degrees | bare, Pa | six screws, Pa")
    for a, bare, six in rows:
        print(f"{a:13d} | {bare:8.1f} | {six:14.1f}")
        assert bare > 0.5 and six > 0.5, (a, bare, six)
    assert 6.0 < rows[0][1] < 8.5 and 3.5 < rows[0][2] < 5.5, rows[0]   # to open: bare, and with six screws
    assert over > OPEN + 10


BOSS = 2.4               # how far each cone's boss stands out from its side wall
FROM_REST = 0.9          # ASA on ASA starting to move, worst case (pencil: the note on ASA's friction in materials.json)


def _shut_margins(lid, friction):
    """Per number of screws, per angle open: the weight's closing moment over what friction at the cones can resist.
    Over 1 it falls shut from rest there. The cones bear where that is worst, at the boss's face, their widest."""
    u, w, su, sw = _levers(lid)
    end = lid.vertices[np.abs(lid.vertices[:, 0] - lid.vertices[lid.vertices[:, 2] > 2][:, 0].max()) < 1e-3]
    end = end[end[:, 2] > 2]                                         # a cone's tip: its radius, and how far out it is
    tip_r, tip_gap = np.ptp(end[:, 1]) / 2, PX - X0 - end[0, 0]
    r_f = friction_circle(tip_r + BOSS - tip_gap, friction, cone=45)
    grams, a = ASA_G * lid.volume, np.radians(np.arange(0, OPEN + 1, 5))
    return {n: (grams * (u * np.cos(a) - w * np.sin(a)) + n * SCREW_G * (su * np.cos(a) - sw * np.sin(a)))
            / ((grams + n * SCREW_G) * r_f) for n in range(7)}


def test_vent_lid_falls_shut_against_its_hinges_friction_with_two_to_four_screws(vent):
    """From rest at every angle, nothing pushing it. Bare, it can stick near its stop; with five or six screws, near shut.
    A cone can also roll in its groove before it slips, which helps and is not counted."""
    asa, shut = material("ASA")["friction"], {}
    for friction in (asa.low, asa.high, FROM_REST):
        rows = _shut_margins(vent["lid"], friction)
        print(f"\nfriction {friction:g}: weight over friction, by degrees open; over 1 falls shut")
        print("screws | " + " ".join(f"{a:4d}" for a in range(0, OPEN + 1, 5)) + " | least")
        for n, m in rows.items():
            print(f"{n:6d} | " + " ".join(f"{x:4.1f}" for x in m) + f" | {m.min():.2f} at {5 * int(m.argmin())}")
        shut[friction] = {n for n, m in rows.items() if m.min() > 1}
    assert shut[FROM_REST] == {2, 3, 4}
    assert shut[asa.high] >= shut[FROM_REST] and shut[asa.low] >= shut[asa.high]


def test_vent_lid_weight_pilots_are_blind(vent):
    """Owner, 2026-12-10: the holes "can stay only if they do not allow gas/air to pass through them". As printed, top
    face on the bed: each pilot ends in solid, at least 1.5 above the bed; six per lid, open at the bar's foot."""
    m, lid = vent["lids"], vent["lid"]
    loops = lambda z: len(m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1]).discrete)
    assert loops(0.5) == 2                                              # the two lids' plates, whole
    assert loops(12.0) - loops(8.0) == 12                               # the pilots: six per lid, in the bar's last 4.5
    for x, y in HEADS:
        end = ray_hits(lid, (x, y, 50), (0, 0, -1))[0][2]               # down a pilot from the bar's foot
        assert 1.5 <= end == pytest.approx(lid.bounds[1][2] - 4.5, abs=0.01)


def test_vent_lids_print_top_face_down_two_to_a_plate(vent):
    m = vent["lids"]
    assert len(m.split()) == 2 and m.is_watertight
    assert m.bounds[0][2] == pytest.approx(0, abs=0.01) and m.bounds[1][2] == pytest.approx(13, abs=0.01)   # plate 1, bar 12
    n, c, a = m.face_normals, m.triangles_center, m.area_faces
    assert a[(n[:, 2] < -0.72) & (c[:, 2] > 0.05)].sum() < 1.0   # nothing overhead: chamfer, stalks, cones and bar narrow upward or lean 45
    assert 2 * 4500 < m.volume < 2 * 5600, m.volume


def test_bracket_without_the_vent_is_the_plain_corbel_bracket(tmp_path):
    shutil.copy(HERE / "model.scad", tmp_path / "model.scad")
    (tmp_path / "plain.scad").write_text(HEAD + 'part = "bracket_right";\nvent = false;\n')
    plain = trimesh.load(build_scad(tmp_path / "plain.scad", tmp_path, "plain", render=False)["stl"])
    with_vent = _part(tmp_path, "bracket_right")
    assert plain.is_watertight and len(plain.split()) == 1
    assert with_vent.is_watertight and len(with_vent.split()) == 1
    assert 1500 < with_vent.volume - plain.volume < 3500      # the bosses, seat, lips and strips, and the gussets' flat tops


# The segment adapter. Its numbers as model.scad derives them: the rim's centre in the model's frame, and the turn that
# carries the adapter from its print pose (rim on the bed) back to where it hangs
AD_T, AD_OUT, AD_RW = np.radians(30), 43.0, 25.53
AD_C2Z = AD_OUT - (8 + 30 - 10.8) * np.sin(AD_T)
AD_C2V = (AD_C2Z + AD_RW * np.cos(AD_T) - (D + 0.3 + 2)) / np.tan(np.radians(60)) + AD_RW * np.sin(AD_T)
AD_RIM = (CX, Y_END - AD_C2V - 38 * np.cos(AD_T), AD_C2Z + 38 * np.sin(AD_T))
AD_HOME = f"translate([{AD_RIM[0]}, {AD_RIM[1]}, {AD_RIM[2]}]) rotate([-120, 0, 0])"
SHELL_POSE = f"translate([0, 0, {D}]) rotate([180, 0, 0])"   # the model's frame to the shell as it prints
SOCKET = 33.0   # half a segment's socket over the ball, across its outside: the model's guess


@pytest.fixture(scope="module")
def adapter(tmp_path_factory):
    return {n: _part(tmp_path_factory.mktemp(n), n) for n in ("adapter",)}


def _hung(mesh):
    m = mesh.copy()
    m.apply_transform(trimesh.transformations.rotation_matrix(np.radians(-120), [1, 0, 0]))
    m.apply_translation(AD_RIM)
    return m


def test_adapter_bounds_volume_closed_and_carries_the_segments_ball(adapter):
    a = adapter["adapter"]
    assert a.is_watertight and len(a.split()) == 1
    assert np.allclose(a.bounds, [[-29.92, -29.92, 0], [29.92, 29.92, 84.1]], atol=0.1)   # rim on the bed, the ball's line upright
    assert 15_500 < a.volume < 19_500
    r, z = np.hypot(a.vertices[:, 0], a.vertices[:, 1]), a.vertices[:, 2]
    for h, want in ((0, 27.8), (10.8, 29.92), (30, 25.53)):                              # rim, widest, waist: catcherforRing's
        assert abs(r[np.abs(z - h) < 0.05].max() - want) < 0.05, h
    assert len(ray_hits(a, (0, 0, -5), (0, 0, 1))) == 0                                  # open up the ball's line


def test_adapter_sleeve_seats_on_the_stub_clear_of_the_shell_and_the_shut_door(built, adapter, tmp_path):
    a = adapter["adapter"]
    assert seated_overlap(tmp_path, built["shell"], a, f"{SHELL_POSE} {AD_HOME}") == 0
    assert seated_overlap(tmp_path, built["shell"], a, f"{SHELL_POSE} translate([0.5, 0, 0]) {AD_HOME}") > 5   # 0.3 a face
    assert seated_overlap(tmp_path, built["shell"], a, f"{SHELL_POSE} translate([0, 0.5, 0]) {AD_HOME}") > 5   # the stub's end on its seat
    door_pose = f"translate([{-CX}, {D / 2}, {Y_DOOR - 0.3}]) rotate([-90, 0, 0])"
    assert seated_overlap(tmp_path, built["door"], a, f"{door_pose} {AD_HOME}") == 0                           # the pull, in the sleeve's cut


def test_adapter_hangs_clear_of_the_panel_with_room_for_a_socket_to_swing(built, adapter):
    hung = _hung(adapter["adapter"])
    assert hung.bounds[0][2] >= 0.29                                             # nothing reaches the panel
    assert np.allclose(hung.bounds[:, 0], [CX - 29.92, CX + 29.92], atol=0.05)   # centred on the chute
    centre = np.array(AD_RIM) + 10.8 * np.array([0, np.cos(AD_T), -np.sin(AD_T)])
    assert centre[2] - SOCKET >= 5                                               # a socket's sweep, off the panel
    assert np.linalg.norm(built["fit"].vertices - centre, axis=1).min() > SOCKET + 5   # and off the shell and the door's pull
    for down in (3, 12, 24):                                                     # the duct's panel-side wall stays on the panel
        assert abs(ray_hits(hung, (CX, Y_END - down, -5), (0, 0, 1))[0][2] - 0.3) < 0.05, down


def test_adapter_duct_is_one_even_wall_thick(adapter):
    hung = _hung(adapter["adapter"])
    for down in (5, 12, 20):                                                     # the panel-side wall
        h = ray_hits(hung, (CX, Y_END - down, -5), (0, 0, 1))
        assert abs(h[1][2] - h[0][2] - 2) < 0.15, down
    h = ray_hits(hung, (CX - 60, Y_END - 10, 12), (1, 0, 0))                     # a side wall, under the seat's ledge
    assert abs(h[1][0] - h[0][0] - 2) < 0.15
    code = [ln for ln in (HERE / "part-adapter.scad").read_text().splitlines() if ln.strip() and not ln.startswith("//")]
    assert code[0] == "include <model.scad>" and len(code) == 2 and code[1].startswith("part = ")   # a part file sets nothing but `part`
