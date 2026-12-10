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
D, CX, Y_B, Y_DOOR, Y_END = 56.0, 40.5, -50.6, -70.6, -85.2
EARS = [(15.0, 67.1), (66.0, 67.1)]
# The tests on `built` are of the first design, 56 deep with the outlets inside and the port posts; the default is the
# thin cutaway shell (test_default_shell_is_the_thin_cutaway).
FIRST = 'include <model.scad>\nD = 56;\noutlets = "inside";\nposts_on = true;\njoint = "friction";\n'


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    d = tmp_path_factory.mktemp("exhaust")
    shutil.copy(HERE / "model.scad", d / "model.scad")
    for n, tail in (("shell", ""), ("door", ""), ("fit", ""), ("pulled", "door_pull = 60;\n")):
        part = "fit" if n == "pulled" else n
        (d / f"part-{n}.scad").write_text(FIRST + f'part = "{part}";\n' + tail)
    return {n: trimesh.load(build_scad(d / f"part-{n}.scad", d, n, render=False)["stl"]) for n in ("shell", "door", "fit", "pulled")}


def test_shell_bounds_volume_closed(built):
    s = built["shell"]
    assert s.is_watertight
    assert np.allclose(s.bounds, [[-163.6, -86.6, 0], [163.6, -Y_END, D + 3]], atol=0.05)   # on the bed: y turned over; pins on top; magnet ears 8 past each end
    assert 240_000 < s.volume < 280_000
    assert len(s.split()) == 1


def test_door_bounds_volume_closed(built):
    d = built["door"]
    assert d.is_watertight
    assert np.allclose(d.bounds, [[-22.7, D / 2 + 0.5, 0], [22.7, D / 2 + D + 3.3, 8]], atol=0.05)
    assert 5000 < d.volume < 6500


@pytest.mark.parametrize("part", ["shell", "door"])
def test_nothing_flat_overhead_on_the_bed(built, part):
    m = built[part]
    n, c, a = m.face_normals, m.triangles_center, m.area_faces
    flat = (n[:, 2] < -np.cos(np.radians(45)) - 1e-3) & (c[:, 2] > 0.01)
    assert a[flat].sum() < 1.0, c[flat][:5]


def test_door_seats_clear_of_the_shell(built, tmp_path):
    # both in their print poses; the move is the hand's: door stood up and slid in, shell left face down
    place = f"translate([0, 0, {D}]) rotate([180, 0, 0]) rotate([90, 0, 0]) translate([{CX}, {-D / 2}, {-(Y_DOOR - 0.3)}])"
    assert seated_overlap(tmp_path, built["shell"], built["door"], place) == 0
    nudged = place.replace("rotate([90, 0, 0])", "translate([0, 0.5, 0]) rotate([90, 0, 0])")
    assert seated_overlap(tmp_path, built["shell"], built["door"], nudged) > 10      # 0.3 a side: half a millimetre off rubs


def test_door_shuts_the_throat_and_clears_it(built):
    for x in (CX - 19, CX, CX + 19):
        for z in (3, 28, 50):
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
        drop = lambda off: ray_hits(s, (CX + sx * off, floor + 15, 28), (0, -1, 0))[0][1]   # from under the fin
        assert drop(44) == pytest.approx(floor, abs=0.01)             # outside the mouth: the pill's floor
        a, b, c = drop(34), drop(29), drop(24)                        # inside it: a slope, falling toward the throat
        assert floor - 2 > a > b > c > Y_DOOR, (sx, a, b, c)
        assert 0.8 < (a - b) / 5 < 1.5 and 0.8 < (b - c) / 5 < 1.5    # about 45 degrees or steeper, and straight
        assert abs(ray_hits(s, (CX, Y_DOOR + 1, 28), (sx, 0, 0))[0][0] - CX) == pytest.approx(21, abs=0.01)   # the 42 throat


def test_each_rib_is_open_but_for_one_thin_fin(built):
    s, xi, y, tv, run = built["fit"], CX - 22.38, Y_B + 2.4 + 22, 1.3, 14.0
    for dx in (4, 13):                                                # two lines thick, leaning down into the chute
        ys = [h[1] for h in ray_hits(s, (xi - dx, y + dx + 5, 28), (0, -1, 0))]
        assert ys[0] - ys[1] == pytest.approx(tv, abs=0.01), dx
    for yy in (y - 6, y + run + 8):                                   # below and above it, straight across: open to the plenum
        assert all(h[0] < xi - 40 for h in ray_hits(s, (CX, yy, 28), (-1, 0, 0))), yy


def test_each_port_centre_has_a_post_with_a_pin_and_a_magnet_pocket(built):
    s = built["fit"]                                                   # as mounted: z = 0 is the panel, the rim's plane
    for sx in (-1, 1):
        first = lambda x: ray_hits(s, (sx * x, 0, -10), (0, 0, 1))[0][2]
        assert first(105) == pytest.approx(-3, abs=0.01)              # the pin, 3 past the rim into the grille's hole
        assert first(105 + 6.7) == pytest.approx(0.3 + 3.2, abs=0.01)  # the magnet's pocket floor, outboard of the pin
        assert first(105 - 11) == pytest.approx(0.3, abs=0.01)        # the post's end, 0.3 shy of the panel
        assert ray_hits(s, (sx * 105, 0, 100), (0, 0, -1))[0][2] == pytest.approx(D, abs=0.01)   # closed at the face


@pytest.mark.parametrize("depth", [29, 48.4])
def test_shallow_shell_with_proud_outlets_is_one_closed_body_open_at_each_outlet(tmp_path, depth):
    shutil.copy(HERE / "model.scad", tmp_path / "model.scad")
    (tmp_path / "part-v.scad").write_text(f'include <model.scad>\npart = "fit";\nD = {depth};\noutlets = "proud";\nposts_on = false;\n')
    (tmp_path / "part-w.scad").write_text((tmp_path / "part-v.scad").read_text().replace('"fit"', '"shell"'))
    alone = trimesh.load(build_scad(tmp_path / "part-w.scad", tmp_path, "w", render=False)["stl"])
    assert alone.is_watertight and len(alone.split()) == 1
    s = trimesh.load(build_scad(tmp_path / "part-v.scad", tmp_path, "v", render=False)["stl"])
    assert s.bounds[1][2] == pytest.approx(depth - 2.4 + 48, abs=0.05)               # the outlets stand 48 out from the face's back
    assert len(ray_hits(s, (CX, 40, 200), (0, 0, -1))) == 2                          # the face still closes the chute
    for sx in (-1, 1):
        assert ray_hits(s, (sx * 105, 200, depth + 20), (0, -1, 0))[0][1] < -20      # down the outlet's mouth into the hood


def test_thin_shell_takes_flat_brackets_screwed_on_that_carry_1503481s_outlet(tmp_path):
    shutil.copy(HERE / "model.scad", tmp_path / "model.scad")
    head = 'include <model.scad>\nD = 29;\noutlets = "bracket";\nposts_on = false;\n'
    m = {}
    for n in ("shell", "fit", "bracket_left", "bracket_right", "brackets", "brackets_mounted"):
        (tmp_path / f"part-{n}.scad").write_text(head + f'part = "{n}";\n')
        m[n] = trimesh.load(build_scad(tmp_path / f"part-{n}.scad", tmp_path, n, render=False)["stl"])
    assert m["shell"].is_watertight and len(m["shell"].split()) == 1
    assert ray_hits(m["fit"], (145, 100, 1.5), (0, -1, 0))[0][1] == pytest.approx(50.6, abs=0.01)    # raised flat out to the end
    for n, sx in (("bracket_left", -1), ("bracket_right", 1)):
        b = m[n]                                                     # mounted frame: x across, -y out from the panel, z up
        assert b.is_watertight and len(b.split()) == 1
        assert np.allclose(b.bounds, [[sx * 105 - 31.5, -52, 50.6], [sx * 105 + 31.5, -4, 80]], atol=0.05)  # 63 x 48, 4 off the panel
        assert b.volume < 40e3                                       # a thin-walled box, not a block
        for dx in (-26.5, 26.5):                                     # each screw: down the mouth, through the floor, into its pad
            down = lambda o: ray_hits(m["brackets_mounted"], (sx * 105 + dx + o, -9.0, 100), (0, 0, -1))[0][2]
            assert down(0) < 0     # down the hole, through floor, top and the corbel boss: the pilot runs right through
            assert down(2.4) == pytest.approx(53.6, abs=0.01)            # beside it, the floor the head bears on
        hits = ray_hits(m["brackets_mounted"], (sx * 105, -15, 100), (0, 0, -1))
        assert hits[0][2] < 0                                        # straight down the outlet into the shell: nothing in the way
    assert m["bracket_right"].bounds[0][0] > 70.5                    # clear of the chute's cover
    assert m["brackets"].bounds[0][2] == pytest.approx(0, abs=0.01) and m["brackets"].bounds[1][2] == pytest.approx(29.4, abs=0.01)
    assert len(m["brackets"].split()) == 2


@pytest.mark.parametrize("joint", ["lap", "lip", "friction", "friction_lip"])
def test_cutaway_opens_the_back_under_each_outlet_and_the_box_bracket_seats_over_it(tmp_path, joint):
    shutil.copy(HERE / "model.scad", tmp_path / "model.scad")
    head = f'include <model.scad>\nD = 29;\noutlets = "cutaway";\nposts_on = false;\njoint = "{joint}";\n'
    m = {}
    for n in ("shell_mounted", "fit", "bracket_left", "bracket_right"):
        (tmp_path / f"part-{n}.scad").write_text(head + f'part = "{n}";\n')
        m[n] = trimesh.load(build_scad(tmp_path / f"part-{n}.scad", tmp_path, n, render=False)["stl"])
    s = m["fit"]                                                       # model frame: x across, y up, z out from the panel
    assert m["shell_mounted"].is_watertight and len(m["shell_mounted"].split()) == 1   # the screw pads stay attached
    for sx in (-1, 1):
        assert ray_hits(s, (sx * 105, 35, 100), (0, 0, -1)) == []     # the window: straight through the back to the panel
        assert ray_hits(s, (sx * 105, 10, 100), (0, 0, -1))[0][2] == pytest.approx(29, abs=0.01)   # below it, the back
        for dx in (-26.5, 26.5):
            assert ray_hits(s, (sx * 105 + dx, 47, 100), (0, 0, -1))[0][2] == pytest.approx(29 if joint == "lap" else 5.85 + (29 - 2.4 - 1 - 5.85 + 0.5) * (13 - 3.15) / 13, abs=0.05)   # each pad kept (lap: the back behind it): the corner triangle's long face, 13 along the front wall and on past the window along the side, 3.15 from the screw's side
    for n, sx in (("bracket_left", -1), ("bracket_right", 1)):
        b = m[n]                                                       # mounted frame: x across, -y out from the panel, z up
        assert b.is_watertight and len(b.split()) == 1
        assert b.bounds[0][2] == pytest.approx(50.6 - 30 - 1.85 - (9 if joint == "lap" else 0), abs=0.05)   # the box, down the back
        assert b.bounds[1][2] == pytest.approx(80, abs=0.05) and b.bounds[0][1] == pytest.approx(-52, abs=0.05)
        assert seated_overlap(tmp_path, m["shell_mounted"], b, "translate([0, 0, 0])") == pytest.approx(0, abs=1e-6)   # friction: line on line
        down = [h[2] for h in ray_hits(b, (sx * 105, -40, 100), (0, 0, -1))]   # down the outlet past the back: no floor
        assert len(down) == 2 and down[0] == pytest.approx(50.6 - 30, abs=0.01), down   # only the box's own bottom


GAUGE_HEAD = 'include <model.scad>\nD = 29;\noutlets = "cutaway";\nposts_on = false;\njoint = "friction_lip";\n'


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


def test_cutaway_bracket_prints_front_face_down_with_one_roof(tmp_path):
    shutil.copy(HERE / "model.scad", tmp_path / "model.scad")
    (tmp_path / "part-b.scad").write_text(GAUGE_HEAD + 'part = "brackets";\n')
    m = trimesh.load(build_scad(tmp_path / "part-b.scad", tmp_path, "b", render=False)["stl"])
    assert len(m.split()) == 2 and m.bounds[0][2] == pytest.approx(0, abs=0.01) and m.bounds[1][2] == pytest.approx(48, abs=0.01)
    n, c, a = m.face_normals, m.triangles_center, m.area_faces
    roof = (n[:, 2] < -0.708) & (c[:, 2] > 0.01)
    back = roof & (np.abs(c[:, 2] - (48 - 1.85)) < 0.01)                      # the outlet's back wall: the one roof
    assert 2 * 1500 < a[back].sum() < 2 * 2000, a[back].sum()
    assert a[roof & ~back].sum() < 250                                       # the rest: screw holes, the floor tabs' ends, and the four counterbores' seats (~22 each)


def test_thin_lip_carries_up_the_raised_top_as_a_gusset_each_side_and_the_top_has_a_fillet_into_the_back(tmp_path):
    shutil.copy(HERE / "model.scad", tmp_path / "model.scad")
    (tmp_path / "part-s.scad").write_text(GAUGE_HEAD + 'part = "fit";\n')
    s = trimesh.load(build_scad(tmp_path / "part-s.scad", tmp_path, "s", render=False)["stl"])
    up = lambda x, y: ray_hits(s, (x, y, -100), (0, 0, 1))[0][2]   # from the panel side, the first face met
    for sx in (-1, 1):
        assert up(sx * 105 - 31.5 - 3, 47.7) == pytest.approx(26.6 - 4 + (4**2 - 3.5**2) ** 0.5, abs=0.1)   # R4 fillet, 0.5 under the top wall
        for x in (sx * 105 - 31.5 - 1, sx * 105 + 31.5 + 1):         # in line with the lip's sides, each side of the box
            assert up(x, 48.2 - 2) == pytest.approx(26.6 - 15 + 2, abs=0.1)    # 15 up the top wall, falling 45 degrees
            assert up(x, 48.2 - 14) == pytest.approx(26.6 - 3, abs=0.1)        # into the lip's open end
        assert up(sx * 105, 17.55 - 1.5) == pytest.approx(26.6, abs=0.01)     # nothing under the window's lip


def test_default_shell_is_the_thin_cutaway(tmp_path):
    # part-shell.scad, as `shop build` makes the shell's 3MF: 29 deep, no port posts, a window under each outlet
    shutil.copy(HERE / "model.scad", tmp_path / "model.scad")
    shutil.copy(HERE / "part-shell.scad", tmp_path / "part-shell.scad")
    s = trimesh.load(build_scad(tmp_path / "part-shell.scad", tmp_path, "shell", render=False)["stl"])
    assert s.is_watertight and len(s.split()) == 1
    assert s.bounds[1][2] < 29 + 3 + 0.05                                    # the flat face at 29, nothing standing 56
    t = tmp_path / "part-t.scad"
    t.write_text(GAUGE_HEAD + 'part = "shell";\n')
    same = trimesh.load(build_scad(t, tmp_path, "t", render=False)["stl"])
    assert s.volume == pytest.approx(same.volume, rel=1e-6)                 # the default is the cutaway the other tests draw


def _part(tmp_path, name):
    shutil.copy(HERE / "model.scad", tmp_path / "model.scad")
    (tmp_path / f"{name}.scad").write_text(GAUGE_HEAD + f'part = "{name}";\n')
    return trimesh.load(build_scad(tmp_path / f"{name}.scad", tmp_path, name, render=False)["stl"])


def test_cutout_stays_where_1503481_has_it(tmp_path):
    """Owner, 2026-12-07: the cutout's place against the holes and the pill is invariant. Numbers from 1503481's mesh."""
    s = _part(tmp_path, "shell")                                # as printed: y mirrored by the turn, the panel face up
    v = s.vertices[s.vertices[:, 2] < 19]                       # clear of the rim's magnet ears, which stand outside the pill
    assert [v[:, 0].min(), v[:, 0].max()] == pytest.approx([-155.6, 155.6], abs=0.05)
    assert -v[:, 1].min() == pytest.approx(86.6, abs=0.05)      # the chute cover's top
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
