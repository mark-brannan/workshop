"""The alarm box: sizes, every mating pair with its clearance and its held check, the buzzer in the open, and the gauge."""
import numpy as np
import pytest
import trimesh
from build123d import Pos, Rot

from shop import threemf
from shop.held import check_held, format_held
from shop.scad import find_openscad
from shop.testing import load_model, ray_hits, seated_overlap

M = load_model(__file__)
p = M.p
LOADS = {"gravity": (0, -1, 0), "engine, out": (0, 0, 1), "engine, up": (0, 1, 0), "engine, across": (1, 0, 0)}


@pytest.fixture(scope="module")
def S():
    """Everything as mounted."""
    return {"base": M.base(), "cover": M.cover(), "board": M.board(), "buzzer": M.buzzer()}


def overlap(a, b) -> float:
    q = a & b
    return 0.0 if q is None else sum(s.volume for s in q.solids())


def coarse(s, ang=0.2):
    return M.mesh(s, 0.05, ang)


def corner(solid, turn=0.0):
    return np.array(tuple((Rot(turn, 0, 0) * solid).bounding_box().min))


def test_size_and_volume(S):
    for name, size, lo, hi in (("base", (80, 54.4, 37.05), 16_000, 21_000), ("cover", (56, 50.4, 38.1), 11_500, 15_500)):
        s = S[name]
        assert len(s.solids()) == 1 and M.mesh(s).is_watertight, name
        assert np.allclose(tuple(s.bounding_box().size), size, atol=0.1), name
        assert lo < s.volume < hi, name


def test_nothing_overlaps(S):
    names = list(S)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            assert overlap(S[a], S[b]) < 0.01, (a, b)


def test_board_drops_in_with_its_clearance_and_no_more(S):
    for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        assert overlap(Pos((p.fit - 0.05) * x, (p.fit - 0.05) * y, 0) * S["board"], S["base"]) < 0.01
        assert overlap(Pos((p.fit + 0.2) * x, (p.fit + 0.2) * y, 0) * S["board"], S["base"]) > 0.5
    assert overlap(Pos(0, 0, 5) * S["board"], S["cover"]) < 0.01      # its height is a listing's: 5 to spare


def test_no_plastic_below_the_buzzers_flange(S):
    """The round side past the ear flange, and the face, hang lower than anything printed."""
    lowest = min(S[n].bounding_box().min.Y for n in ("base", "cover"))
    assert lowest > -p.floor - p.ear_t


def test_buzzer_swaps_with_the_cover_on(S):
    for sx in (-1, 1):
        shaft = M.rod((sx * p.ear_pitch / 2, -p.floor - p.ear_t - 0.1, p.bz_z), (sx * p.ear_pitch / 2, -90, p.bz_z), 3.5)
        assert all(overlap(shaft, S[n]) < 0.01 for n in ("base", "cover"))
    for d in (2, 8, 20):
        assert all(overlap(Pos(0, -d, 0) * S["buzzer"], S[n]) < 0.01 for n in ("base", "cover"))


def test_mounting_and_board_screws_are_in_reach(S):
    for sx in (-1, 1):
        mount = M.rod((sx * p.tab_x, p.tab_y, p.floor + 0.1), (sx * p.tab_x, p.tab_y, 90), 4.25)
        assert all(overlap(mount, S[n]) < 0.01 for n in ("base", "cover"))                      # without opening the box
        small = M.rod((sx * p.hole_pitch / 2, M.HOLE_Y, M.RIM_Z + 0.1), (sx * p.hole_pitch / 2, M.HOLE_Y, 90), 2.5)
        assert overlap(small, S["base"]) < 0.01


def test_cover_tilts_off_hook_last(S):
    """As a hand does it: at each angle some small shift, up to 2 mm out and 2 mm up, clears the base and the board."""
    for a in (2, 5, 10, 20):
        turned = Rot(a, 0, 0) * Pos(0, -1.5, -33.6) * S["cover"]
        tries = (sum(overlap(Pos(0, 1.5 + dy, 33.6 + dz) * turned, S[n]) for n in ("base", "board")) for dz in (0, 0.5, 1, 2) for dy in (0, 1, 2))
        assert any(v < 0.01 for v in tries), a


@pytest.mark.skipif(find_openscad() is None, reason="openscad not found")
def test_printed_cover_seats_on_the_printed_base_and_its_mirror_image_misses_the_screw(S, tmp_path):
    """Turned over by hand from its print pose. The hook and the walls are symmetric; only the screw tells left from right."""
    at_b, at_c = -corner(S["base"]), corner(S["cover"], M.COVER_TURN)
    base, cover = coarse(M.printed(S["base"])), coarse(M.printed(S["cover"], M.COVER_TURN))
    vec = "translate([{:.4f}, {:.4f}, {:.4f}])".format
    place = f"{vec(*(at_b + (0, 0, 0.01)))} rotate([{-M.COVER_TURN:.6f}, 0, 0]) {vec(*at_c)}"
    assert seated_overlap(tmp_path, base, cover, place) < 0.05
    bolt = coarse(Pos(*at_b) * M.rod(M.post_point(8), M.post_point(0), 1.5))
    assert seated_overlap(tmp_path, bolt, cover, place) < 0.05
    assert seated_overlap(tmp_path, bolt, cover, f"{place} translate([{p.w}, 0, 0])", mirror="[1, 0, 0]") > 5


def test_cover_clamps_on_its_back_edge_and_keeps_its_gap_elsewhere(S):
    """Along the screw's axis: the back edge lands on the plate; the post stands ``gap`` short of the front."""
    assert overlap(Pos(0, 0, -0.1) * S["cover"], S["base"]) > 1
    post = M.rod(M.post_point(p.wall + p.gap + 1), M.post_point(p.wall + p.gap), 4)
    out = np.array(M.SCREW)
    assert overlap(Pos(*(out * (p.gap - 0.05))) * post, S["cover"]) < 0.01
    assert overlap(Pos(*(out * (p.gap + 0.1))) * post, S["cover"]) > 0.5


@pytest.mark.parametrize("part,screws", [("cover", lambda: [M.cover_screw()]), ("buzzer", M.buzzer_screws), ("board", M.board_screws)])
def test_held_against_gravity_and_the_engine(S, part, screws):
    base, seated, bolts = coarse(S["base"], 0.6), coarse(S[part], 0.6), [coarse(s, 0.6) for s in screws()]     # few facets: each one costs time
    h = check_held(part, seated, {"base": base, "screws": trimesh.util.concatenate(bolts)}, loads=LOADS)
    print(format_held(h))
    assert h.form_closed and all(x.verdict == "blocked" for x in h.loads)


def test_screws_do_not_bottom_out():
    grip = 8 - p.ear_t                                                    # buzzer: M3 x 8 through the ear
    assert 3 < grip < p.ins_l
    assert 4 < 8 - p.wall - p.gap < p.post_l                              # cover: M3 x 8
    assert 3 < 5 - p.board_t < p.pilot_l and M.SEAT_Z - p.pilot_l > 0.6   # board: M2.5 x 5, and floor left under it


def test_ties_pass_and_cables_enter(S):
    m = coarse(S["base"])
    for x, y in p.ties:
        assert np.isclose(ray_hits(m, (x, y, 60), (0, 0, -1))[0][2], p.floor + p.tie_gap + 2.2, atol=0.05)
        for d in (-1, 1):                                                 # the tunnel runs across, the cable along
            assert all(abs(q[0] - x) > 4 for q in ray_hits(m, (x, y, p.floor + p.tie_gap / 2), (d, 0, 0)))
    for x in p.cable_x:
        assert not [q for q in ray_hits(m, (x, -20, p.cable_z), (0, 1, 0)) if q[1] < p.term_y - 2]


def test_gauge_is_cut_from_the_model(S):
    for name, (s, _) in M.gauges(S["base"], S["cover"]).items():
        whole = S["cover" if "cover" in name else "base"]
        assert len(s.solids()) == 1 and np.isclose(overlap(s, whole), s.volume, rtol=1e-4), name


def test_the_3mfs_hold_todays_model_one_named_object_a_part(S):
    want = {"": {"base": S["base"].volume, "cover": S["cover"].volume},
            "_gauge": {k: s.volume for k, (s, _) in M.gauges(S["base"], S["cover"]).items()}}
    for tail, parts in want.items():
        got = {o.name: o.mesh.volume for o in threemf.objects(M.OUT / f"{M.NAME}{tail}.3mf")}
        assert got.keys() == parts.keys()
        assert all(np.isclose(got[k], v, rtol=2e-3) for k, v in parts.items())
