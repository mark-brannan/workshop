"""Tests for the nozzle wiper: bounding box, volume window, feature counts."""

import zipfile
from pathlib import Path

import numpy as np
import pytest
import trimesh
from shapely.geometry import Point, box
from shop.overhang import flat_spans
from shop.scad import build_scad, find_openscad
from shop.testing import seated_overlap
from shop.thinwall import section

HERE = Path(__file__).parent
pytestmark = pytest.mark.skipif(find_openscad() is None, reason="openscad not found")


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    d = tmp_path_factory.mktemp("wiper")
    return built_from(d)


@pytest.fixture(scope="module")
def bare(tmp_path_factory):
    return built_from(tmp_path_factory.mktemp("wiper-bare"), props=False)


def built_from(d, props=True):
    for f in ("model.scad", "ref_mount.stl", "ref_spring.stl"):
        (d / f).write_bytes((HERE / f).read_bytes())
    if not props:
        scad = (d / "model.scad").read_text()
        assert "with_props = true;" in scad
        (d / "model.scad").write_text(scad.replace("with_props = true;", "with_props = false;"))
    return build_scad(d / "model.scad", d, "wiper", render=False, threemf=True)


def wiper_of(path):   # the wiper alone: the wall gauge prints beside it as a second body
    return max(trimesh.load(path).split(), key=lambda b: b.volume)


def solid_at(m, x, y, z):
    return section(m, z).contains(Point(x, y).buffer(0.15))


def crossings(m, z, x0):
    # print pose: the tube's axis stands up; installed Z is print X - 9. Walk across the jaws at one height, print x0.
    segs = trimesh.intersections.mesh_plane(m, [0, 0, 1], [0, 0, z])
    return sorted(a[1] + (b[1] - a[1]) * (x0 - a[0]) / (b[0] - a[0]) for a, b in segs if (a[0] - x0) * (b[0] - x0) < 0)


def test_one_closed_body_standing_on_its_end(built):
    m = wiper_of(built["stl"])
    whole = trimesh.load(built["stl"])
    assert whole.is_watertight and len(whole.split()) == 2   # the wiper and the wall gauge
    # 20 up, as published; 23.81 from the front jaw's foot (installed Z -17.41) to the ears' tops, full 6.7 discs round the M2 hole
    # (axis installed Z 3.05); 63.55 from the cradle's open end to the spring (drawn 0.02 into the jaw's face), the slot 4.0
    assert np.allclose(m.extents, [23.81, 63.55, 32.9], atol=0.1)   # 20, the forward wall's slot 4.0 and the wrap's 8.9
    assert m.bounds[1][0] - 9 == pytest.approx(6.4, abs=0.05)   # the ears' discs stand highest of the part, 1.4 over the tube's top
    assert m.bounds[0][2] == pytest.approx(0, abs=1e-6)
    assert 9350 < m.volume < 9700  # mm3: the wiper alone, with the cradle's fins, the deck at the main edge, the front end's wrap and nothing under the tube ear (9518)


def test_the_slot_over_the_lip_is_open_4_wide(built):
    ys = crossings(wiper_of(built["stl"]), 10.0, 7.5)   # installed Z -3: above the head's pocket, between the screws' pills
    assert ys[1] - ys[0] == pytest.approx(3.8, abs=0.05)  # back jaw, as published
    assert ys[2] - ys[1] == pytest.approx(4.0, abs=0.05)  # slot, widened from 3.0: the wall gauge's slip fit (owner, 2026-12-01)
    assert ys[3] - ys[2] == pytest.approx(3.9, abs=0.05)  # front jaw, as published


def test_the_upper_tube_ear_prints_bare(built):
    # print x = installed Z + 9, print y = installed Y + 1.3. The ears' discs stand out past the wall behind the tube, one at each
    # end; between them is the tube's bay, and nothing stands in it: no fin, no spine, nothing to break away.
    m = wiper_of(built["stl"])
    bay = box(10.6, 8.0, 14.0, 15.6)
    assert all(section(m, z).intersection(bay).area > 15 for z in (1.0, 19.0))   # an ear at each end, 2.0 thick
    assert all(section(m, z).intersection(bay).area == pytest.approx(0, abs=0.01) for z in (2.2, 6.0, 10.0, 14.0, 17.8))


def test_the_spring_and_tube_holder_are_the_published_ones(built, bare):
    ref = trimesh.load(HERE / "ref_spring.stl")
    r = ref.vertices[ref.vertices[:, 2] > 4.2 + 0.4]
    # without its props: every vertex past the front jaw's chute face, turned back into the published frame, is a published vertex
    m = wiper_of(bare["stl"])
    v = m.vertices[m.vertices[:, 1] > 5.2 + 0.5]
    back = unlift(v)
    back = back[~in_recess(back) & ~((back[:, 0] > 2.4) & (back[:, 0] < 17.6)) & (back[:, 1] < CAP - 0.01)]   # the ears are full discs; the spring's middle is its end section drawn through; the cap is new
    assert len(np.unique(back.round(3), axis=0)) > 800   # the ears, the drawn-through middle and the capped tops taken out
    assert all(np.abs(r - p).sum(axis=1).min() < 0.01 for p in back)
    # as printed, with the cradle's fins: the published spring and holder are still all there
    m = wiper_of(built["stl"])
    back = unlift(m.vertices)
    r = r[~in_recess(r) & ~((r[:, 0] > 2.4) & (r[:, 0] < 17.6)) & (r[:, 1] < CAP)]   # above the cap is gone by design
    found = [np.abs(back - p).sum(axis=1).min() < 0.01 for p in r]
    assert all(found)   # 1081 of 1081: nothing joins the holder now


RISE = 3.8   # the spring, ears and tube, raised: tube top 5.0 (nozzle_z 4.5 + tube_press 0.5) less the published 1.2
LIFT_IN = 0.02   # and drawn this far into the front jaw's chute face
CAP = 4.8 - RISE + 24   # the ears' caps, published frame before the lift


def unlift(v):   # print pose to the published frame, the lift taken off
    return np.column_stack([v[:, 2], v[:, 0] + 15 - RISE, v[:, 1] - 1.0 + LIFT_IN])


def in_recess(p):   # published frame: within the ears, drawn out to a 6.7 disc round the M2 hole, 2.0 thick at either end
    near = np.hypot(p[:, 1] - 23.25, p[:, 2] - 11.13) < 3.4
    return near & ((p[:, 0] < 2.05) | (p[:, 0] > 17.95))


def test_one_flat_deck_closes_the_slot_its_whole_length_and_nothing_stands_on_it(bare):
    # print x = installed Z + 9, print y = installed Y + 1.3: the deck is installed Z 0 to 3.1, the chute's main edge; the slot's middle installed Y -2
    b = wiper_of(bare["stl"])
    for z in (0.3, 5.0, 10.0, 15.0, 19.7):
        assert solid_at(b, 9.65, -0.7, z) and solid_at(b, 11.9, -0.7, z)   # the deck, over the slot, 3.1 thick
        assert z > 18 or not solid_at(b, 12.3, -0.7, z)       # nothing of the mount above it but the mound's ramp, in the last 1.9 at the front end: the published end walls stood 2 and 4


def test_the_front_end_wraps_the_chutes_corner_under_a_mound(built):
    # print x = installed Z + 9, print y = installed Y + 1.3, print z = 20 - installed X. The deck's top is installed Z 3.1, its
    # edges Y -7.8 and 3.9, the front jaw's chute face; the forward wall's slot X -4.0 to 0; the mound's crown Z 4.4, 0.3 over the
    # wall's top. Past the slot the screw wall turns the corner: a wrap 6 deep like it, grown at 45° across from the screw wall
    # (lip face Y -4.0) and down from the mound, whole to the front jaw's face from X -11.9 to its end, X -12.9
    m = wiper_of(built["stl"])
    for z in (20.5, 22.0, 23.5):   # the slot: the screw wall outside the lip's line, the mound over it, nothing between
        assert solid_at(m, 10.0, -4.5, z)
        assert not any(solid_at(m, x, y, z) for x in (5.0, 9.5, 12.0) for y in (-2.4, 1.0, 3.0))
        assert not solid_at(m, 12.25, -1.0, z) and solid_at(m, 13.0, -1.0, z) and not solid_at(m, 13.6, -1.0, z)
    for z in (27.5, 28.7):         # past the slot: a rectangle to both edges, flat on top
        assert all(solid_at(m, 11.9, y, z) for y in (-6.2, -1.0, 3.0)) and not solid_at(m, 12.3, -1.0, z)
        assert solid_at(m, 11.9, 5.0, z) and not solid_at(m, 11.9, 5.5, z)   # to the front jaw's chute face, no further
    assert solid_at(m, 13.0, 5.0, 22.0) and solid_at(m, 11.9, 5.0, 10.0)   # the mound and the deck reach that face the part's length too
    # the wrap, 4.7 past the slot: 4.7 across from the screw wall and 4.7 down from the deck's top, the rest still to grow
    assert solid_at(m, 6.5, -1.5, 28.7) and solid_at(m, 6.5, 1.5, 28.7) and solid_at(m, 8.5, 3.8, 28.7) and not solid_at(m, 6.5, 3.8, 28.7)
    for x in (3.5, 6.5, 11.9):     # at its end: whole, the screw wall's height, from the screw wall to the front jaw's face
        assert all(solid_at(m, x, y, 32.5) for y in (-6.2, -2.4, 1.0, 5.0)) and not solid_at(m, x, 5.5, 32.5)
    assert not any(solid_at(m, 2.5, y, 32.5) for y in (-5.0, 1.0))   # and no deeper: 6 below the cut-out's floor
    assert solid_at(m, 4.5, -4.5, 28.7)    # the screw wall beside it


def test_the_tube_ears_are_whole_discs(built):
    # print x = installed Z + 9, print y = installed Y + 1.3; the M2 hole's axis at installed (Y 10.81, Z 3.05)
    m = wiper_of(built["stl"])
    for z in (1.0, 19.0):   # each ear, 2.0 thick at either end
        assert all(solid_at(m, 12.05 + 2.6 * np.cos(a), 12.11 + 2.6 * np.sin(a), z) for a in np.linspace(0, 2 * np.pi, 12, endpoint=False))
        assert not solid_at(m, 12.05, 12.11, z)   # the hole
    assert not solid_at(m, 14.65, 12.11, 10.0)   # the tube's bay between them


# The brush in its cradle. Print x = installed Z + 9, print y = installed Y + 1.3, print z = 20 - installed X. The head's slot runs
# installed X 4.5 to 15.5 (print z 4.5 to 15.5), floor installed Z -14.0 (x -5.0) to -6.2 (x 2.8). The cradle is 40.4 long from the
# back jaw's face (installed Y -7.8, print y -6.5): floor only for the first 20, then a tall wall with a lip on the bed side and a
# wall with a lip each long side, the same on both, joined in print by five thin fins across the head's slot.
def test_the_brush_lies_whole_in_a_cradle_open_at_the_far_end(built, bare):
    m = wiper_of(built["stl"])
    assert m.bounds[0][1] == pytest.approx(-7.8 - 40.4 + 1.3, abs=0.05)   # the head's 40 and 0.4 of play
    for y in (-32.0, -42.0):
        assert all(solid_at(m, 0.0, y, z) for z in (3.5, 16.5))           # a wall each long side, the same on both
        assert not any(solid_at(m, 0.0, y, z) for z in (5.0, 10.0, 15.0))  # the head's slot
        assert solid_at(m, 3.2, y, 5.0) and solid_at(m, 3.2, y, 15.0)     # the lips over its shoulders, 1.0 in
        assert solid_at(m, 3.2, y, 10.0)    # in print, one breakaway fin between the lips, the walls' length, props the upper one
        assert solid_at(m, -6.0, y, 10.0) and not solid_at(m, -4.0, y, 10.0)   # the floor under it
    # the clear run in front of the mount screws: floor only, nothing at any height a screw or its driver passes
    assert solid_at(m, -6.0, -15.0, 10.0)
    assert not any(solid_at(m, x, -15.0, z) for x in (-4.5, 0.0, 3.2, 6.0) for z in (1.0, 3.5, 5.0, 15.0, 16.5, 19.0))
    assert not solid_at(m, 0.0, -46.6, 10.0)   # the far end open: the head slides in there
    fins = [y for y in np.arange(-46.0, -26.5, 0.25) if solid_at(m, -3.0, y, 10.0)]
    assert len(fins) == 5 and np.allclose(np.diff(fins), 4.0)   # one line thick, 4 apart, joining the walls
    bare_m = wiper_of(bare["stl"])
    assert not any(solid_at(bare_m, 3.2, y, 10.0) for y in (-32.0, -42.0))   # as used: the bristles' way out between the lips
    assert solid_at(m, 0.5, -6.0, 10.0)        # its near end butts the back jaw's face, between two grooves of the scale: no pocket
    for y in (-6.0, -3.2):   # the back jaw and the cradle's base are one, down to the base (installed Z -16.5)
        assert all(solid_at(m, x, y, 19.5) for x in (-5.2, -6.1, -6.8, -7.3))


# A millimetre scale between the pills, on the face the screw heads rest on: grooves at installed Z -4 to -11.
def test_a_millimetre_scale_stands_between_the_pills(built):
    m = wiper_of(built["stl"])
    for zi in range(-11, -3):
        assert not solid_at(m, zi + 9, -6.25, 10.0) and solid_at(m, zi + 9.5, -6.25, 10.0)


# The wall gauge: a comb printed flat, slots 3.0 to 7.5 wide for the chute wall.
def test_the_wall_gauge_is_a_comb_of_ten_slots(built):
    g = min(trimesh.load(built["stl"]).split(), key=lambda b: b.volume)
    assert np.allclose(g.extents, [17.0, 85.5, 3.0], atol=0.05) and g.bounds[0][2] == pytest.approx(0, abs=1e-6)
    x = g.bounds[0][0] + 5.0   # across the teeth, 7 from the spine
    segs = trimesh.intersections.mesh_plane(g, [0, 0, 1], [0, 0, 1.5])
    ys = sorted(a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in segs if (a[0] - x) * (b[0] - x) < 0)
    assert np.allclose(np.diff(ys)[1::2], [3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5], atol=0.02)


def test_3mf_holds_two_named_objects(built):
    model = zipfile.ZipFile(built["3mf"]).read("3D/3dmodel.model").decode()
    assert model.count("<object ") == 2
    assert 'name="nozzle-wiper"' in model and 'name="wall-gauge"' in model


# The mount screws run in vertical pills as on the stock K2 Plus wiper (parts.md): 3.8 across, 7.5 of travel, countersunk; the
# front jaw's self-tapped holes 2.8 across, drawn out the same, blind 0.9 short of the chute face. Print x = installed Z + 9,
# print y = installed Y + 1.3, print z = 20 - installed X. The screws are at installed X 5 and 15; the pills run from installed
# Z -4.0 to -11.5.
SCREW_X = 5.0
TRAVEL = 7.5
MID = SCREW_X - TRAVEL / 2   # the pill's middle
JAWS = {"back jaw": (-4.6, 3.8), "front jaw": (3.0, 2.8)}   # print y mid jaw, pill width


@pytest.mark.parametrize("jaw", JAWS)
@pytest.mark.parametrize("z", (5.0, 15.0))
def test_each_mount_screw_runs_in_a_pill(built, jaw, z):
    m = wiper_of(built["stl"])
    y, w = JAWS[jaw]
    reach = TRAVEL / 2 + w / 2          # half the travel and the screw's radius
    assert not any(solid_at(m, MID + s * (reach - 0.25), y, z) for s in (-1, 0, 1))   # a round hole is solid at the ends
    assert all(solid_at(m, MID + s * (reach + 0.3), y, z) for s in (-1, 1))
    for s in (-1, 1):   # across
        assert not solid_at(m, MID, y, z + s * (w / 2 - 0.25)) and solid_at(m, MID, y, z + s * (w / 2 + 0.3))

@pytest.mark.parametrize("z", (5.0, 15.0))
def test_the_countersink_runs_the_pills_length(built, z):
    m = wiper_of(built["stl"])
    for s in (-1, 1):
        assert not solid_at(m, MID + s * 6.75, -6.3, z)   # just inside the back jaw's face: 3.75 of travel and the countersink (round: 3.0)
        assert solid_at(m, MID + s * 6.75, -4.5, z)       # past its depth, the jaw


def test_the_raised_spring_grows_from_the_front_jaws_chute_face_and_hangs_clear_below(bare):
    # print x = installed Z + 9, print y = installed Y + 1.3, print z = 20 - installed X
    b = wiper_of(bare["stl"])
    for z in (1.0, 10.0, 19.0):
        # the W's root, raised 3.8 (published -17.4 to -11 at the face, now -13.6 to -7.2, its fillet -8.6 at 0.2 out), one solid with the jaw across the face
        assert all(solid_at(b, x, 4.1 + 1.3, z) for x in (-4.4, -3.0, -1.0))   # 0.2 past the face
        assert not solid_at(b, -5.0, 6.0 + 1.3, z)   # under the W, where it stood: air, so nothing stops its travel
    # the tap pills stop 0.9 short of the chute face: the root stands on whole jaw there
    for z in (5.0, 15.0):
        assert solid_at(b, MID, 3.45 + 1.3, z) and not solid_at(b, MID, 2.6 + 1.3, z)


# print pose back to installed: the turn a hand makes, undone
INSTALLED = "rotate([0, -90, 0]) translate([-9, -1.3, -20])"


@pytest.fixture(scope="module")
def chute(tmp_path_factory):
    d = tmp_path_factory.mktemp("chute")
    for f in ("model.scad", "ref_mount.stl", "ref_spring.stl"):
        (d / f).write_bytes((HERE / f).read_bytes())
    scad = (d / "model.scad").read_text()
    assert 'part = "print";' in scad
    (d / "model.scad").write_text(scad.replace('part = "print";', 'part = "chute";'))
    return trimesh.load(build_scad(d / "model.scad", d, "chute", render=False)["stl"])


def test_the_part_seats_on_the_chute_stand_in(built, chute, tmp_path):
    # lip, cut-out, forward wall, the lip past the step: the printed part shares their space in one place only, the published
    # fillet in the slot's closed end on the back jaw's side (0.3 across, 0.5 down, the part's length), against a lip drawn
    # square-cornered. 0.02 up: the deck is drawn 0.01 into the slot's closed end.
    shared = seated_overlap(tmp_path, chute, wiper_of(built["stl"]), "translate([0, 0, 0.02]) " + INSTALLED)
    assert shared < 0.2
    assert seated_overlap(tmp_path, chute, wiper_of(built["stl"]), "translate([0, 0, 0.5]) " + INSTALLED) < 0.001


def test_the_stand_in_is_the_chute_as_read(chute):
    # installed frame: the cut-out's floor Z 0, 20.4 long about the 20.0 part; the main edge 3.1 up; the lip 3.6 from Y -4.0
    assert chute.bounds[1][2] == pytest.approx(3.1, abs=0.01)
    assert solid_at(chute, 10, -2.0, -0.2) and not solid_at(chute, 10, -2.0, 0.2)     # the cut-out's floor
    assert solid_at(chute, -1.0, -2.0, 2.9) and solid_at(chute, 21.0, -2.0, 2.9)       # the post, and past the step
    assert not solid_at(chute, 10, -0.2, -5) and not solid_at(chute, 10, -4.2, -5)     # the lip, 3.6
    assert solid_at(chute, -2.0, 15, 2.9) and not solid_at(chute, 2.0, 15, -5)         # the forward wall runs into the chute


@pytest.mark.parametrize("x", [4.6, 14.6])
def test_an_m3_at_each_insert_passes_its_pill_with_the_part_resting_on_the_floor(built, x):
    # inserts 4.8 and 14.8 past the post's cut-out side (X -0.2), 3.9 below the floor: photo reads. 1.45: an M3's shank, just under
    m = wiper_of(built["stl"])
    for dx, dz in ((0, 0), (-1.45, 0), (1.45, 0), (0, 1.45), (0, -1.45)):
        ix, iy, iz = x + dx, -6.0, -3.9 + dz           # in the back jaw
        assert not solid_at(m, iz + 9, iy + 1.3, 20 - ix)
