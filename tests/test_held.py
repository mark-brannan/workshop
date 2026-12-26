"""The form-closure check, on joints whose way off is known by how they are drawn."""
from types import SimpleNamespace

import manifold3d as m3
import numpy as np
import pytest

from shop.contact import as_solid, overlap, turned
from shop.held import check_held, format_held


def mesh(body):
    m = body.to_mesh64()
    return SimpleNamespace(vertices=np.asarray(m.vert_properties)[:, :3], faces=np.asarray(m.tri_verts).astype(int))


def box(lo, hi):
    return m3.Manifold.cube(tuple(np.subtract(hi, lo))).translate(tuple(lo))


def along_y(outline, length):
    """A profile drawn in (X, Z), run from Y 0 to ``length``."""
    p = np.array(outline, float)
    if np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]) < 0:
        p = p[::-1]
    return m3.CrossSection([p]).extrude(length).rotate((90, 0, 0)).translate((0, length, 0))


def names(ways):
    return {w.name for w in ways}


def agrees_with_the_kernel(h, part, fixed):
    """Every distance the check read off the faces, against the volume the two solids share just short of it and just past it."""
    p, others = as_solid("part", mesh(part)), [as_solid(n, mesh(b)) for n, b in fixed.items()]
    at = lambda d, t: sum(overlap(p.shifted(np.multiply(d, t)), s) for s in others)
    for w in h.ways:
        if not w.free:
            assert at(w.direction, max(w.play - 0.02, 0)) < 0.001 < at(w.direction, w.play + 0.05), w
        elif w.after is None:
            assert all(at(w.direction, t) < 0.001 for t in np.linspace(0, w.clear, 12)), w


# a peg 6.0 across in a blind hole 6.2 across and 8 deep, standing 0.05 off its floor
BLOCK = box((-10, -10, -10), (10, 10, 0)) - m3.Manifold.cylinder(9, 3.1, quality=64).translate((0, 0, -8))
PEG = m3.Manifold.cylinder(20, 3.0, quality=64).translate((0, 0, -7.95))


@pytest.fixture(scope="module")
def peg():
    return check_held("peg", mesh(PEG), {"block": mesh(BLOCK)}, loads={"gravity": (0, 0, -1), "tug": (0, 0, 1), "knock": (1, 0, 0)},
                      rocks={"the hole's mouth": ((0, 0, 0), (0, 1, 0))})


def test_a_peg_in_a_blind_hole_leaves_one_way_only(peg):
    assert names(peg.free) == {"+Z"} and not peg.loose and not peg.form_closed
    assert peg.way("+Z").clear == pytest.approx(7.95, abs=0.01)
    assert peg.way("+Z").unhooked == pytest.approx(7.95, abs=0.1)
    agrees_with_the_kernel(peg, PEG, {"block": BLOCK})


def test_the_slip_a_fit_is_drawn_with_is_play_not_freedom(peg):
    assert peg.way("+X").play == pytest.approx(0.1, abs=0.002)
    assert peg.way("-Z").play == pytest.approx(0.05, abs=0.002)


def test_each_load_is_blocked_by_geometry_or_held_by_friction(peg):
    assert [x.verdict for x in peg.loads] == ["blocked", "free", "blocked"]


def test_a_peg_rocks_only_as_far_as_its_slip(peg):
    (r,) = peg.rocks
    assert 0.5 < r.plus < 1.5 and r.plus == pytest.approx(r.minus, abs=0.02)      # 0.1 of slip over the hole's 8


def test_a_finer_sample_agrees():
    h = check_held("peg", mesh(PEG), {"block": mesh(BLOCK)}, finer=60)
    assert h.sampled == 86 and names(h.free) == {"+Z"}


# a dovetail key along Y, 30° flanks, 0.1 square to each flank, in a socket open upward at the neck
def dovetail(stop):
    s = 0.1 / np.cos(np.radians(30))
    flank = 4 * np.tan(np.radians(30))
    key = along_y([(-3, 6), (-3, 0), (-3 - flank, -4), (3 + flank, -4), (3, 0), (3, 6)], 20)
    body = box((-12, 0, -10), (12, 20, 0)) - along_y([(-3 - s, 0.001), (-3 - s, 0), (-3 - s - flank * 1.025, -4.1), (3 + s + flank * 1.025, -4.1), (3 + s, 0), (3 + s, 0.001)], 20)
    return key, body + box((-12, 20, -10), (12, 24, 0)) if stop else body


@pytest.mark.parametrize("stop, free", [(False, {"+Y", "-Y"}), (True, {"-Y"})])
def test_a_dovetail_leaves_along_its_slide_and_an_end_stop_shuts_one_end(stop, free):
    key, body = dovetail(stop)
    h = check_held("key", mesh(key), {"socket": mesh(body)}, loads={"lift": (0, 0, 1)})
    assert names(h.free) == free
    assert h.way("-Y").unhooked == pytest.approx(20, abs=0.1) and h.way("-Y").clear == pytest.approx(20)
    assert h.loads[0].verdict == "blocked"
    agrees_with_the_kernel(h, key, {"socket": body})


def test_a_slide_that_falls_between_the_26_directions_is_found_from_the_joints_own_faces():
    key, body = dovetail(stop=True)
    turn = turned((0, 0, 0), (0, 0, 1), 27) @ turned((0, 0, 0), (1, 0, 0), 12)
    h = check_held("key", mesh(key), {"socket": mesh(body.transform(turn[:3]))}, pose=turn)
    (w,) = h.free
    assert h.joint > 0 and np.allclose(w.direction, turn[:3, :3] @ (0, -1, 0), atol=1e-3)


# a cleat hung on a cleat: 45° tongue 4 deep behind a 45° lip, on a wall at X 0; 0.1 off the wall
WALL = box((-5, 0, -20), (0, 30, 20)) + along_y([(-1, -6), (0, -6), (4, -2), (4, 2), (0, -2), (-1, -2)], 30)
HUNG = along_y([(0.1, -1.7), (4.2, 2.4), (4.2, -8), (8, -8), (8, 8), (0.1, 8)], 30)


def test_a_cleat_on_a_cleat_leaves_up_and_along():
    h = check_held("hung", mesh(HUNG), {"wall": mesh(WALL)}, loads={"gravity": (0, 0, -1), "pull": (1, 0, 0), "push": (-1, 0, 0)})
    assert {"+Z", "+Y", "-Y"} <= names(h.free)
    assert names(h.blocked) >= {"+X", "-X", "-Z", "+X-Z", "-X-Z"}
    up = h.way("+Z")
    assert up.unhooked == pytest.approx(3.7, abs=0.1) and up.clear > 25        # off its lip long before it is past the wall
    gravity, pull, push = h.loads
    assert gravity.verdict == "blocked" and push.verdict == "blocked"
    assert pull.verdict == "friction" and pull.angle == pytest.approx(45) and pull.nearest.name in ("+X+Z", "+X+Y", "+X-Y")
    agrees_with_the_kernel(h, HUNG, {"wall": WALL})


def test_a_hook_narrower_than_the_play_does_not_count_as_held():
    """A lip that catches by 0.1 with 0.2 of slip beside it: straight up it is caught, shifted over it is out."""
    post = box((-10, 0, -10), (10, 10, 0)) + box((-2, 0, 0), (2, 10, 6)) + box((2, 0, 5), (2.3, 10, 6))
    cap = box((2.2, 0, 1), (6, 10, 4.8)) + box((-6, 0, 1), (-2.2, 10, 4.8)) + box((-6, 0, 6.2), (6, 10, 8)) + box((4, 0, 4), (6, 10, 7)) + box((-6, 0, 4), (-4, 10, 7))
    h = check_held("cap", mesh(cap), {"post": mesh(post)})
    up = h.way("+Z")
    assert up.free and up.after[0] == "+X" and up.after[1] == pytest.approx(0.2, abs=0.01)
    wide = post + box((2, 0, 5), (3, 10, 6))                                      # caught by 0.8, no slip clears it
    assert h.way("+Y").free and not check_held("cap", mesh(cap), {"post": mesh(wide)}).way("+Z").free


def test_no_wall_is_too_thin_to_stop_the_part():
    h = check_held("cube", mesh(box((0, 0, 0), (5, 5, 5))), {"film": mesh(box((8, -5, -5), (8.001, 10, 10)))})
    assert h.way("+X").play == pytest.approx(3.0, abs=0.001)
    assert names(h.loose) >= {"+X"} and not h.blocked                          # 3 mm of travel is no fit's play


def test_a_part_that_only_rests_is_unhooked_from_the_start():
    h = check_held("cube", mesh(box((0, 0, 0), (5, 5, 5))), {"table": mesh(box((-20, -20, -2), (20, 20, 0)))})
    assert h.way("-Z").play == 0 and h.way("+X").free and all(w.unhooked == 0 for w in h.free)


def test_a_seat_that_overlaps_is_warned_about():
    h = check_held("cube", mesh(box((0, 0, 0), (5, 5, 5))), {"table": mesh(box((-20, -20, -2), (20, 20, 0.2)))})
    assert h.seated == {"table": 5.0} and "WARNING" in format_held(h)


def test_an_open_mesh_is_refused_by_name():
    m = mesh(box((0, 0, 0), (5, 5, 5)))
    m.faces = m.faces[1:]
    with pytest.raises(ValueError, match="left-bracket is not a closed solid"):
        check_held("cube", mesh(PEG), {"left-bracket": m})


def test_a_pose_that_mirrors_is_refused():
    with pytest.raises(ValueError, match="mirrors"):
        check_held("peg", mesh(PEG), {"block": mesh(BLOCK)}, pose=np.diag([-1, 1, 1, 1]))


def test_the_report_says_what_holds_and_what_does_not(peg):
    text = format_held(peg)
    for said in ("held: peg on block · 26 directions", "play up to 0.1", "FREE  +Z", "gravity (-Z) blocked", "tug (+Z) FREE: friction only", "no march step"):
        assert said in text, said
