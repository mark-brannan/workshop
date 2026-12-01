"""Tests for the nozzle wiper: bounding box, volume window, feature counts."""

import zipfile
from pathlib import Path

import numpy as np
import pytest
import trimesh
from shapely.geometry import Point
from shop.overhang import flat_spans
from shop.scad import build_scad, find_openscad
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


def built_from(d, props=False):   # no supports are modelled until the owner says so
    for f in ("model.scad", "ref_mount.stl", "ref_spring.stl"):
        (d / f).write_bytes((HERE / f).read_bytes())
    return build_scad(d / "model.scad", d, "wiper", render=False, threemf=True)


def solid_at(m, x, y, z):
    return section(m, z).contains(Point(x, y).buffer(0.15))


def crossings(m, z, x0):
    # print pose: the tube's axis stands up; installed Z is print X - 9. Walk across the jaws at one height, print x0.
    segs = trimesh.intersections.mesh_plane(m, [0, 0, 1], [0, 0, z])
    return sorted(a[1] + (b[1] - a[1]) * (x0 - a[0]) / (b[0] - a[0]) for a, b in segs if (a[0] - x0) * (b[0] - x0) < 0)


def test_one_closed_body_standing_on_its_end(built):
    m = trimesh.load(built["stl"])
    assert m.is_watertight and len(m.split()) == 1
    # 20 up, as published; 22.21 from the front jaw's foot (installed Z -17.41) to the ears' caps (4.8, the tube's top 5.0 less 0.2);
    # 63.55 from the cradle's open end to the spring (drawn 0.02 into the jaw's face)
    assert np.allclose(m.extents, [22.21, 63.55, 20.0], atol=0.1)
    assert m.bounds[1][0] - 9 == pytest.approx(4.8, abs=0.01)   # nothing of the part above the ears' caps: the tube stands highest
    assert m.bounds[0][2] == pytest.approx(0, abs=1e-6)
    assert 7100 < m.volume < 7400  # mm3: 7245, the brush in a full-length cradle, no supports


def test_the_slot_over_the_lip_is_open_4_wide(built):
    ys = crossings(trimesh.load(built["stl"]), 10.0, 6.0)   # installed Z -3: above the head's pocket, between the screws' pills
    assert ys[1] - ys[0] == pytest.approx(3.8, abs=0.05)  # back jaw, as published
    assert ys[2] - ys[1] == pytest.approx(4.0, abs=0.05)  # slot, widened from 3.0
    assert ys[3] - ys[2] == pytest.approx(3.9, abs=0.05)  # front jaw, as published


def test_the_spring_and_tube_holder_are_the_published_ones(built, bare):
    ref = trimesh.load(HERE / "ref_spring.stl")
    r = ref.vertices[ref.vertices[:, 2] > 4.2 + 0.4]
    # without its props: every vertex past the front jaw's chute face, turned back into the published frame, is a published vertex
    m = trimesh.load(bare["stl"])
    v = m.vertices[m.vertices[:, 1] > 5.2 + 0.5]
    back = unlift(v)
    back = back[~in_recess(back) & ~((back[:, 0] > 2.4) & (back[:, 0] < 17.6)) & (back[:, 1] < CAP - 0.01)]   # the ears are full discs; the spring's middle is its end section drawn through; the cap is new
    assert len(np.unique(back.round(3), axis=0)) > 800   # the ears, the drawn-through middle and the capped tops taken out
    assert all(np.abs(r - p).sum(axis=1).min() < 0.01 for p in back)
    # with them: the published spring and holder are still all there (a few vertices go where a prop joins)
    m = trimesh.load(built["stl"])
    back = unlift(m.vertices)
    r = r[~in_recess(r) & ~((r[:, 0] > 2.4) & (r[:, 0] < 17.6)) & (r[:, 1] < CAP)]   # above the cap is gone by design
    r = r[~((np.abs(r[:, 0] - 2) < 0.01) & (np.hypot(r[:, 1] - 23.2, r[:, 2] - 11.05) < 1.1))]   # the lower hole's rim, where the fins cross it
    found = [np.abs(back - p).sum(axis=1).min() < 0.01 for p in r]
    assert np.mean(found) > 0.98   # 99.9 %: 5 of 3396 are gone


RISE = 3.8   # the spring, ears and tube, raised: tube top 5.0 (nozzle_z 4.5 + tube_press 0.5) less the published 1.2
LIFT_IN = 0.02   # and drawn this far into the front jaw's chute face
CAP = 4.8 - RISE + 24   # the ears' caps, published frame before the lift


def unlift(v):   # print pose to the published frame, the lift taken off
    return np.column_stack([v[:, 2], v[:, 0] + 15 - RISE, v[:, 1] - 1.0 + LIFT_IN])


def in_recess(p):   # published frame: within the ears, drawn out to a 6.7 disc round the M2 hole, 2.0 thick at either end
    near = np.hypot(p[:, 1] - 23.25, p[:, 2] - 11.13) < 3.4
    return near & ((p[:, 0] < 2.05) | (p[:, 0] > 17.95))


def test_one_flat_deck_closes_the_slot_its_whole_length_and_nothing_stands_on_it(bare):
    # print x = installed Z + 9, print y = installed Y + 1.3: the deck is installed Z 0 to 1.3, the slot's middle installed Y -2
    b = trimesh.load(bare["stl"])
    for z in (0.3, 5.0, 10.0, 15.0, 19.7):
        assert solid_at(b, 9.65, -0.7, z)           # the deck, over the slot
        assert not solid_at(b, 10.6, -0.7, z)       # nothing of the mount above it: the published end walls stood 2 and 4


# The brush in its cradle (brush-head-holder session, owner 2026-12-01). Print x = installed Z + 9, print y = installed Y + 1.3,
# print z = 20 - installed X. The head's slot runs installed X 4.5 to 15.5 (print z 4.5 to 15.5), floor installed Z -14.0 (x -5.0)
# to -6.2 (x 2.8); the lips 0.8 over it; the walls 2.0 each side; the cradle 40.4 long from the back jaw's face (installed Y -7.8).
def test_the_brush_lies_whole_in_a_cradle_open_at_the_far_end(built):
    m = trimesh.load(built["stl"])
    assert m.bounds[0][1] == pytest.approx(-7.8 - 40.4 + 1.3, abs=0.05)   # the head's 40 and 0.4 of play
    for y in (-20.0, -40.0):
        assert all(solid_at(m, 0.0, y, z) for z in (3.5, 16.5))           # a wall each long side
        assert not any(solid_at(m, 0.0, y, z) for z in (5.0, 10.0, 15.0))  # the head's slot
        assert solid_at(m, 3.2, y, 5.0) and solid_at(m, 3.2, y, 15.0)     # the lips over its shoulders, 1.0 in
        assert not solid_at(m, 3.2, y, 10.0)                                # the bristles' way out between them
        assert solid_at(m, -6.0, y, 10.0) and not solid_at(m, -4.0, y, 10.0)   # the floor under it
    assert not solid_at(m, 0.0, -46.6, 10.0)   # the far end open: the head slides in there
    assert solid_at(m, 0.0, -6.0, 10.0)        # its near end butts the back jaw's face: no pocket
    # the back jaw and the cradle's base are one, down to the base (installed Z -16.5), clear of the countersink
    for y in (-6.0, -3.2):
        assert all(solid_at(m, x, y, 19.5) for x in (-5.2, -6.1, -6.8, -7.3))


def test_3mf_holds_one_named_object(built):
    model = zipfile.ZipFile(built["3mf"]).read("3D/3dmodel.model").decode()
    assert model.count("<object ") == 1
    assert 'name="nozzle-wiper"' in model


# The mount screws run in vertical pills as on the stock K2 Plus wiper (parts.md): 3.45 across, 6.0 of travel, countersunk; the
# front jaw's self-tapped holes 2.8 across, drawn out the same, blind 0.9 short of the chute face. Print x = installed Z + 9,
# print y = installed Y + 1.3, print z = 20 - installed X. Resting on the lip the screws are at installed X 5 and 15, Z -6.25,
# the pills' top ends; the part slides up, so the pills run down from there.
SLOTS = 252  # mm3 the pills take beyond round holes (the part built with screw_travel 0)
SCREW_X = 2.75
TRAVEL = 6.0
MID = SCREW_X - TRAVEL / 2   # the pill's middle
JAWS = {"back jaw": (-4.5, 3.45), "front jaw": (3.0, 2.8)}   # print y mid jaw, pill width


@pytest.mark.parametrize("jaw", JAWS)
@pytest.mark.parametrize("z", (5.0, 15.0))
def test_each_mount_screw_runs_in_a_pill_with_2_of_travel(built, jaw, z):
    m = trimesh.load(built["stl"])
    y, w = JAWS[jaw]
    reach = TRAVEL / 2 + w / 2          # half the travel and the screw's radius
    assert not any(solid_at(m, MID + s * (reach - 0.25), y, z) for s in (-1, 0, 1))   # a round hole is solid at the ends
    assert all(solid_at(m, MID + s * (reach + 0.3), y, z) for s in (-1, 1))
    for s in (-1, 1):   # across
        assert not solid_at(m, MID, y, z + s * (w / 2 - 0.25)) and solid_at(m, MID, y, z + s * (w / 2 + 0.3))

@pytest.mark.parametrize("z", (5.0, 15.0))
def test_the_countersink_runs_the_pills_length(built, z):
    m = trimesh.load(built["stl"])
    for s in (-1, 1):
        assert not solid_at(m, MID + s * 5.65, -6.3, z)   # just inside the back jaw's face: 3.0 of travel and the countersink (round: 3.0)
        assert solid_at(m, MID + s * 5.65, -4.5, z)       # past its depth, the jaw


def test_the_raised_spring_grows_from_the_front_jaws_chute_face_and_hangs_clear_below(bare):
    # print x = installed Z + 9, print y = installed Y + 1.3, print z = 20 - installed X
    b = trimesh.load(bare["stl"])
    for z in (1.0, 10.0, 19.0):
        # the W's root, raised 3.8 (published -17.4 to -11 at the face, now -13.6 to -7.2, its fillet -8.6 at 0.2 out), one solid with the jaw across the face
        assert all(solid_at(b, x, 4.1 + 1.3, z) for x in (-4.4, -3.0, -1.0))   # 0.2 past the face
        assert not solid_at(b, -5.0, 6.0 + 1.3, z)   # under the W, where it stood: air, so nothing stops its travel
    # the tap pills stop 0.9 short of the chute face: the root stands on whole jaw there
    for z in (5.0, 15.0):
        assert solid_at(b, MID, 3.45 + 1.3, z) and not solid_at(b, MID, 2.6 + 1.3, z)
