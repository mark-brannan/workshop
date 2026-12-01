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


def built_from(d, props=True):
    for f in ("model.scad", "ref_mount.stl", "ref_spring.stl"):
        (d / f).write_bytes((HERE / f).read_bytes())
    if not props:
        scad = (d / "model.scad").read_text()
        assert "with_props = true;" in scad
        (d / "model.scad").write_text(scad.replace("with_props = true;", "with_props = false;"))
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
    # 43.15 from the brush channel's end to the spring (drawn 0.02 into the jaw's face)
    assert np.allclose(m.extents, [22.21, 43.15, 20.0], atol=0.1)
    assert m.bounds[1][0] - 9 == pytest.approx(4.8, abs=0.01)   # nothing of the part above the ears' caps: the tube stands highest
    assert m.bounds[0][2] == pytest.approx(0, abs=1e-6)
    assert 7000 < m.volume < 7450  # mm3: 7216, of which the fins and props are a share (test below)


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


# What starts in mid-air on end, in print x, y: the probe, the height its underside starts at, the prop's gap below it.
BARE = 7261   # mm3, the part as used, round screw holes (was 5153: +545 the filled recesses, boxed trough and seam fill; +383 the full-disc ears and full-length hairpin; +151 the deck; +1671 the brush channel along the wipe with its full-height wall, for the boxed trough; +313 the wall up to the deck and the far wall, for the rail; -200 the keeper bar sunk into the jaw as a pocket; -783 the spring raised 3.8 and the channel 3.3 with it, so a shorter tall wall and back jaw carry-down, the ears capped, the far wall sloped, the published tap holes closed at the chute face)
UPPER = {
    "tube ear": (10.6, 12.0, 18.0, 0.2),   # installed Z 1.6, below the M2 hole (published Y 21.8, raised 3.8)
}


def test_one_flat_deck_closes_the_slot_its_whole_length_and_nothing_stands_on_it(bare):
    # print x = installed Z + 9, print y = installed Y + 1.3: the deck is installed Z 0 to 1.3, the slot's middle installed Y -2
    b = trimesh.load(bare["stl"])
    for z in (0.3, 5.0, 10.0, 15.0, 19.7):
        assert solid_at(b, 9.65, -0.7, z)           # the deck, over the slot
        assert not solid_at(b, 10.6, -0.7, z)       # nothing of the mount above it: the published end walls stood 2 and 4


@pytest.mark.parametrize("name", UPPER)
def test_each_upper_end_feature_has_a_prop_one_layer_under_it(built, bare, name):
    x, y, under, gap = UPPER[name]
    m, b = trimesh.load(built["stl"]), trimesh.load(bare["stl"])
    assert solid_at(m, x, y, under + 0.05)                 # the feature
    assert not solid_at(m, x, y, under - 0.05)             # air, one layer
    assert not solid_at(m, x, y, under - gap + 0.03)
    assert solid_at(m, x, y, under - gap - 0.03)           # the prop's top
    assert not solid_at(b, x, y, under - gap - 0.03)       # nothing there without it


def test_the_props_are_thin_and_leave_no_flat_overhang(built, bare):
    m, b = trimesh.load(built["stl"]), trimesh.load(bare["stl"])
    assert b.volume == pytest.approx(BARE - SLOTS, abs=30)  # the part as used
    assert 150 < m.volume - b.volume < 350                 # mm3 of fins (207, their heads kept 0.5 under the ears' caps)
    # the far wall's 45° slope holds itself up. Left (raised with the owner): the self-tapped pills' flat sides, 6 long now, one
    # ceiling each in print; a roof there would take away the face the screw bites
    spans = flat_spans(m)
    assert [(round(f["z"], 1), round(f["span"])) for f in spans] == [(6.4, 3), (16.4, 3)]   # installed X 13.6 and 3.6
    # the lower ear's screw-head face is flat on the bed: no recess, no puck
    assert all(solid_at(m, 12.0, 13.6, z) for z in (0.1, 0.5, 0.9, 1.1))
    # along the mid span the props cross nothing: the bare part's outline is all still there, and what is added stays 0.25 clear of it
    for z in (5.0, 10.0, 15.0):
        was, now = section(b, z), section(m, z)
        assert was.difference(now.buffer(0.01)).area < 0.01
        assert now.difference(was.buffer(0.25)).area == pytest.approx(now.area - was.area, abs=0.05)


def test_the_tube_ear_fins_stand_on_the_lower_ear_and_are_seven(built, bare):
    m, b = trimesh.load(built["stl"]), trimesh.load(bare["stl"])
    added = section(m, 10.0).difference(section(b, 10.0).buffer(0.01))
    ear = [g for g in getattr(added, "geoms", [added]) if g.centroid.y > 5 and g.centroid.x > 7]
    assert len(ear) == 1                                    # seven fins tied by a spine: one piece
    assert ear[0].area == pytest.approx(7 * 0.9 * 2.3, rel=0.25)


def test_the_brush_channel_runs_20_back_from_the_jaw(built):
    m = trimesh.load(built["stl"])
    assert m.bounds[0][1] == pytest.approx(-27.8 + 1.3, abs=0.05)  # 7.8 to the jaw's back, 20 of channel; the brush stands out past it


def test_the_channel_has_a_deck_high_wall_on_the_bed_a_low_far_wall_and_the_back_jaw_has_no_seam(built):
    m = trimesh.load(built["stl"])
    # print x is installed Z + 9, print y installed Y + 1.3, print z 20 - installed X. The floor is at x -8.7, the head's top at -1.3.
    y = -20.0   # clear of the screw
    # the floor is at x -5.4 (installed Z -14.4: bristle tips 7.0, 2.0 over the tube's top 5.0), the head's slot up to 2.4
    assert solid_at(m, -0.7, y, 2.0)                                           # the wall, on the bed
    assert solid_at(m, 10.0, y, 2.0) and not solid_at(m, 10.6, y, 2.0)       # as tall as the deck, installed Z 1.3, and no taller
    assert not any(solid_at(m, -0.7, y, z) for z in (5.0, 10.0, 15.0))          # the head's slot
    assert solid_at(m, 3.4, y, 5.0) and not solid_at(m, 3.4, y, 6.0)         # the lip over the head's shoulder, 1.0
    # the far wall, its inner face a 45° slope from the slot's edge (installed X 4.45 at the floor) to 4.0 up at X 0.45
    assert solid_at(m, -3.7, y, 17.5) and not solid_at(m, -3.2, y, 17.5)       # installed X 2.5: 1.95 up
    assert solid_at(m, -1.6, y, 19.75) and not solid_at(m, -1.2, y, 19.75)     # out to the part's end, 4.0 up from the floor
    assert not solid_at(m, -5.2, y, 15.8)                                      # installed X 4.2: the slope's foot, clear of the head
    # the head's end tucks 1.0 into the back jaw (installed Y -7.8 to -6.8), under the jaw's face, and nothing stands proud of it
    assert not any(solid_at(m, x, -6.0, z) for x in (1.3, -2.7) for z in (6.0, 10.0, 14.0))   # the pocket, the head's outline
    assert solid_at(m, 1.3, -5.2, 10.0)                                        # its back, 1.0 in
    assert solid_at(m, 2.8, -6.0, 10.0) and solid_at(m, 2.8, -5.2, 10.0)       # its roof, the keeper: installed Z -6.2, over the head's top
    assert not any(solid_at(m, x, -8.0, 10.0) for x in (3.9, 2.8))             # no bar proud of the jaw's face
    assert solid_at(m, -2.9, -16.5, 2.0)                                       # no screw through the wall: the head is not pinched
    # the back jaw and the channel's base are one, down to the base (installed Z -16.9), on both faces, clear of the countersink
    for y in (-6.0, -3.2):
        assert all(solid_at(m, x, y, 19.5) for x in (-5.6, -6.5, -7.2, -7.7))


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
