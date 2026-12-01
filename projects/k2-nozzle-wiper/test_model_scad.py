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


def crossings(m, z, below_top):
    # print pose: the tube's axis stands up; installed Z is print X - 9. Walk across the jaws at one height.
    segs = trimesh.intersections.mesh_plane(m, [0, 0, 1], [0, 0, z])
    x0 = m.bounds[0][0] + 2.6 + below_top  # up from the channel floor's underside
    return sorted(a[1] + (b[1] - a[1]) * (x0 - a[0]) / (b[0] - a[0]) for a, b in segs if (a[0] - x0) * (b[0] - x0) < 0)


def test_one_closed_body_standing_on_its_end(built):
    m = trimesh.load(built["stl"])
    assert m.is_watertight and len(m.split()) == 1
    assert np.allclose(m.extents, [22.8, 43.17, 20.0], atol=0.1)  # 20 up, as published; 22.8 from the channel's base to the tube ears' tops; 43.17 from the brush channel's end to the spring
    assert m.bounds[0][2] == pytest.approx(0, abs=1e-6)
    assert 7900 < m.volume < 8400  # mm3: 8135, of which the fins and props are a share (test below)


def test_the_slot_over_the_lip_is_open_4_wide(built):
    ys = crossings(trimesh.load(built["stl"]), 10.0, 11)
    assert ys[1] - ys[0] == pytest.approx(3.8, abs=0.05)  # back jaw, as published
    assert ys[2] - ys[1] == pytest.approx(4.0, abs=0.05)  # slot, widened from 3.0
    assert ys[3] - ys[2] == pytest.approx(3.9, abs=0.05)  # front jaw, as published


def test_the_spring_and_tube_holder_are_the_published_ones(built, bare):
    ref = trimesh.load(HERE / "ref_spring.stl")
    r = ref.vertices[ref.vertices[:, 2] > 4.2 + 0.4]
    # without its props: every vertex past the front jaw's chute face, turned back into the published frame, is a published vertex
    m = trimesh.load(bare["stl"])
    v = m.vertices[m.vertices[:, 1] > 5.2 + 0.5]
    back = np.column_stack([v[:, 2], v[:, 0] + 15, v[:, 1] - 1.0])
    back = back[~in_recess(back) & ~((back[:, 0] > 2.4) & (back[:, 0] < 17.6))]   # the ears are full discs; the spring's middle is its end section drawn through
    assert len(np.unique(back.round(3), axis=0)) > 900   # the ears and the drawn-through middle taken out
    assert all(np.abs(r - p).sum(axis=1).min() < 0.01 for p in back)
    # with them: the published spring and holder are still all there (a few vertices go where a prop joins)
    m = trimesh.load(built["stl"])
    back = np.column_stack([m.vertices[:, 2], m.vertices[:, 0] + 15, m.vertices[:, 1] - 1.0])
    r = r[~in_recess(r) & ~((r[:, 0] > 2.4) & (r[:, 0] < 17.6))]
    r = r[~((np.abs(r[:, 0] - 2) < 0.01) & (np.hypot(r[:, 1] - 23.2, r[:, 2] - 11.05) < 1.1))]   # the lower hole's rim, where the fins cross it
    found = [np.abs(back - p).sum(axis=1).min() < 0.01 for p in r]
    assert np.mean(found) > 0.98   # 99.9 %: 5 of 3396 are gone


def in_recess(p):   # published frame: within the ears, drawn out to a 6.7 disc round the M2 hole, 2.0 thick at either end
    near = np.hypot(p[:, 1] - 23.25, p[:, 2] - 11.13) < 3.4
    return near & ((p[:, 0] < 2.05) | (p[:, 0] > 17.95))


# What starts in mid-air on end, in print x, y: the probe, the height its underside starts at, the prop's gap below it.
BARE = 8044   # mm3, the part as used (was 5153: +545 the filled recesses, boxed trough and seam fill; +383 the full-disc ears and full-length hairpin; +151 the deck; +1671 the brush channel along the wipe with its full-height wall, for the boxed trough; +313 the wall up to the deck and the far wall, for the rail; -200 the keeper bar sunk into the jaw as a pocket)
UPPER = {
    "tube ear": (9.9, 12.0, 18.0, 0.2),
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
    assert 150 < m.volume - b.volume < 350                 # mm3 of fins (229; the spring loop and the end wall need none now)
    spans = flat_spans(m)   # one, left for now (owner): the far wall of the brush channel starts in mid-air over the head's slot, and the jaw's pocket 1.0 on
    assert [(round(f["z"], 1), round(f["span"])) for f in spans] == [(15.5, 4)]   # 4 out from the floor, 21 long
    # the lower ear's screw-head face is flat on the bed: no recess, no puck
    assert all(solid_at(m, 8.2, 13.6, z) for z in (0.1, 0.5, 0.9, 1.1))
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
    assert solid_at(m, -4.0, y, 2.0)                                           # the wall, on the bed
    assert solid_at(m, 10.0, y, 2.0) and not solid_at(m, 10.6, y, 2.0)       # as tall as the deck, installed Z 1.3, and no taller
    assert not any(solid_at(m, -4.0, y, z) for z in (5.0, 10.0, 15.0))          # the head's slot
    assert solid_at(m, 0.1, y, 5.0) and not solid_at(m, 0.1, y, 6.0)         # the lip over the head's shoulder, 1.0
    assert all(solid_at(m, x, y, 15.8) for x in (-5.2, -7.0, -8.4))               # the far wall, square against the head's side
    assert solid_at(m, -7.0, y, 19.5) and not solid_at(m, -4.2, y, 18.0)         # out to the part's end, and 4.0 up from the floor
    # the head's end tucks 1.0 into the back jaw (installed Y -7.8 to -6.8), under the jaw's face, and nothing stands proud of it
    assert not any(solid_at(m, x, -6.0, z) for x in (-2.0, -6.0) for z in (6.0, 10.0, 14.0))   # the pocket, the head's outline
    assert solid_at(m, -2.0, -5.2, 10.0)                                        # its back, 1.0 in
    assert solid_at(m, -0.5, -6.0, 10.0) and solid_at(m, -0.5, -5.2, 10.0)       # its roof, the keeper: installed Z -9.5, over the head's top
    assert not any(solid_at(m, x, -8.0, 10.0) for x in (0.6, -0.5))            # no bar proud of the jaw's face
    assert solid_at(m, -6.2, -16.5, 2.0)                                       # no screw through the wall: the head is not pinched
    # the back jaw is solid through the published jaw's rounded foot (installed Z -17), on both faces
    for y in (-6.0, -3.2):
        assert all(solid_at(m, x, y, 17.5) for x in (-7.0, -7.6, -8.0, -8.4, -9.0))   # beside the head's pocket


def test_3mf_holds_one_named_object(built):
    model = zipfile.ZipFile(built["3mf"]).read("3D/3dmodel.model").decode()
    assert model.count("<object ") == 1
    assert 'name="nozzle-wiper"' in model


# The mount screws run in vertical pills as on the stock K2 Plus wiper (parts.md): 3.45 across, 2.0 of travel, countersunk; the
# front jaw's self-tapped holes 2.8 across, drawn out the same. Print x = -9 - installed Z, print y = installed Y + 1.3, print
# z = installed X; the screws are at installed X 5 and 15, Z -6.25.
SLOTS = 111  # mm3 the pills take beyond the published round holes
SCREW_X = 2.75
JAWS = {"back jaw": (-4.5, 3.45), "front jaw": (3.0, 2.8)}   # print y mid jaw, pill width


@pytest.mark.parametrize("jaw", JAWS)
@pytest.mark.parametrize("z", (5.0, 15.0))
def test_each_mount_screw_runs_in_a_pill_with_2_of_travel(built, jaw, z):
    m = trimesh.load(built["stl"])
    y, w = JAWS[jaw]
    reach = 1.0 + w / 2                 # half the travel and the screw's radius
    assert not any(solid_at(m, SCREW_X + s * (reach - 0.25), y, z) for s in (-1, 0, 1))   # a round hole is solid here
    assert all(solid_at(m, SCREW_X + s * (reach + 0.3), y, z) for s in (-1, 1))
    for s in (-1, 1):   # across
        assert not solid_at(m, SCREW_X, y, z + s * (w / 2 - 0.25)) and solid_at(m, SCREW_X, y, z + s * (w / 2 + 0.3))

@pytest.mark.parametrize("z", (5.0, 15.0))
def test_the_countersink_runs_the_pills_length(built, z):
    m = trimesh.load(built["stl"])
    for s in (-1, 1):
        assert not solid_at(m, SCREW_X + s * 3.6, -6.3, z)   # just inside the back jaw's face: 1.0 of travel and the countersink (round: 3.0)
        assert solid_at(m, SCREW_X + s * 3.6, -4.5, z)       # past its depth, the jaw
