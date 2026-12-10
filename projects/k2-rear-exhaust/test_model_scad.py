"""Rear exhaust shell B1 and its slide door: sizes, closed solids, nothing flat overhead on the bed,
the door seated in its slot with clearance, shut when in and clear when pulled, and the chute on the
side the screw ears say."""

import shutil
from pathlib import Path

import numpy as np
import pytest
import trimesh
from shop.scad import build_scad, find_openscad
from shop.testing import ray_hits, seated_overlap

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
        z = ray_hits(b, (105 + k * (29.65 - 1.2), -(5.85 + 7.4), 100), (0, 0, -1))[0][2]   # the lobe past the bore on the side wall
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


VENT_Y, VENT_Z = 53.0, 41.15   # the lid's knife edge: y up, z out from the panel; 9 in from the front wall


def _vent_clash(tmp_path, angle):
    """mm3 the right lid, `angle` open about its knife, shares with its bracket."""
    shutil.copy(HERE / "model.scad", tmp_path / "model.scad")
    (tmp_path / "part-clash.scad").write_text(
        HEAD + 'part = "none";\nintersection() { bracket(1); vent_lid(1, %s); }\ntranslate([0, 0, 500]) cube(1);\n' % angle)
    return trimesh.load(build_scad(tmp_path / "part-clash.scad", tmp_path, f"clash{angle}", render=False)["stl"]).volume - 1


@pytest.mark.parametrize("angle", [0, 8, 20, 35, 50, 62])
def test_vent_lid_swings_from_shut_to_its_stop_clear_of_the_bracket(tmp_path, angle):
    """Shut it lies on its seat (line on line); on the way up nothing touches: not the tail's corner on the panel-side
    wall, the bar on the screw corbels, or the knife on its saddles."""
    assert _vent_clash(tmp_path, angle) < 0.1


def test_vent_lid_stops_short_of_upright_on_its_saddles(tmp_path):
    """Owner, 2026-12-09: "we could probably stop the flap with a small lip". Past 65 the lid is in the saddles."""
    assert _vent_clash(tmp_path, 75) > 0.3


def test_vent_lid_falls_shut_and_opens_at_a_few_pascals(tmp_path):
    """Computed from the lid's mesh, nothing measured: its weight's moment about the knife against the pressure's moment
    over its plan. Bare it opens near 8 Pa; each M3 x 4 screw in the bar (0.5 g, pencil) takes about 0.6 Pa off, and with all
    six in it still falls shut (owner, 2026-12-09: "a very low Pa", and "an option to easily adjust")."""
    lid = _part(tmp_path, "vent_lid_right")                     # rotate([90, 0, 0]): model z is -y here
    assert lid.is_watertight and len(lid.split()) == 1
    arm = VENT_Z + lid.center_mass[1]                           # the lid's centre, back from the knife toward the long side
    close = 1.07e-6 * lid.volume * 9.81 * arm * 1e-3            # N m, ASA 1.07 g/cm3
    lo, hi = VENT_Z + lid.bounds[0][1], VENT_Z + lid.bounds[1][1]
    area = (lid.bounds[1][0] - lid.bounds[0][0]) * (hi**2 - lo**2) / 2 * 1e-9   # m3: Pa times this is N m
    screw = 0.5e-3 * 9.81 * 4.0e-3
    bare, full = close / area, (close - 6 * screw) / area
    assert 6.5 < bare < 9.5, bare
    assert 1.0 < full < 6.0, full
    print(f'vent: bare {bare:.1f} Pa, six screws {full:.1f} Pa, lid {lid.volume * 1.07e-3:.1f} g')


def test_vent_lid_weight_pilots_are_blind(tmp_path):
    """Owner, 2026-12-10: the holes "can stay only if they do not allow gas/air to pass through them". As printed, top
    face on the bed: through the lid and its first 1.5 nothing but solid; above that the six pilots per lid, open to the bar."""
    m = _part(tmp_path, "vent_lids")
    loops = lambda z: len(m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1]).discrete)
    assert loops(0.5) == 2                                              # the two lids' plates, whole
    assert loops(2.5) - loops(1.4) == 12                                # the pilots start between, 1.5 up: six per lid


def test_vent_lids_print_top_face_down_two_to_a_plate(tmp_path):
    m = _part(tmp_path, "vent_lids")
    assert len(m.split()) == 2 and m.is_watertight
    assert m.bounds[0][2] == pytest.approx(0, abs=0.01) and m.bounds[1][2] == pytest.approx(6, abs=0.01)   # plate 1, bar 5
    n, c, a = m.face_normals, m.triangles_center, m.area_faces
    assert a[(n[:, 2] < -0.72) & (c[:, 2] > 0.05)].sum() < 1.0   # nothing overhead: the chamfer, knife and bar all narrow upward
    assert 2 * 3300 < m.volume < 2 * 4300, m.volume
