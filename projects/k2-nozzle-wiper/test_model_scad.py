"""Tests for the nozzle wiper: bounding box, volume window, feature counts."""

import zipfile
from pathlib import Path

import numpy as np
import pytest
import trimesh
from shapely.geometry import Point, box
from shop.overhang import flat_spans
from shop.scad import OpenSCAD, build_scad, find_openscad
from shop.testing import seated_overlap
from shop.thinwall import section

HERE = Path(__file__).parent
pytestmark = pytest.mark.skipif(find_openscad() is None, reason="openscad not found")


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    d = tmp_path_factory.mktemp("wiper")
    return built_from(d)


def built_from(d):
    for f in ("model.scad", "ref_mount.stl", "ref_spring.stl"):
        (d / f).write_bytes((HERE / f).read_bytes())
    paths = build_scad(d / "model.scad", d, "wiper", render=False, threemf=True)
    OpenSCAD().run(d / "model.scad", d / AS_INSTALLED, "-D", 'part="wiper"', "--export-format", "asciistl")   # the wiper alone, as installed
    OpenSCAD().run(d / "model.scad", d / BRUSH_INSTALLED, "-D", 'part="brush_cartridge"', "--export-format", "asciistl")
    return paths


AS_INSTALLED = "wiper_installed.stl"
BRUSH_INSTALLED = "brush_installed.stl"
LIFT = 16.0   # the print pose: every part as installed, the jaws' feet (installed Z -16) on the bed


def printed_wiper_of(path):   # the mount as it stands on the plate: the only body reaching past installed Y 0
    return max(trimesh.load(path).split(), key=lambda b: b.bounds[1][1])


def printed_brush_of(path):   # the brush cartridge on the plate, 6 toward you of where it is used
    return min(trimesh.load(path).split(), key=lambda b: b.bounds[0][1])


def wiper_of(path, name=AS_INSTALLED):
    # The wiper stood on its end, the frame these tests measure in: x = installed Z + 9, y = installed Y + 1.3, z = 20 - installed X.
    # A turn of the installed part, never a mirror. test_the_printed_wiper_is_the_installed_one_turned ties it to the printed mesh.
    m = trimesh.load(Path(path).with_name(name))
    v = m.vertices
    m.vertices = np.column_stack([v[:, 2] + 9, v[:, 1] + 1.3, 20 - v[:, 0]])
    return m


def cartridge_of(path):   # on its end, beside the wiper: print x past 43
    return next(b for b in trimesh.load(path).split() if b.centroid[0] > 43)


@pytest.fixture(scope="module")
def gauge_built(tmp_path_factory):   # the wall gauge is its own print: part-gauge-wall.scad
    d = tmp_path_factory.mktemp("gauge")
    (d / "part-gauge-wall.scad").write_bytes((HERE / "part-gauge-wall.scad").read_bytes())
    return build_scad(d / "part-gauge-wall.scad", d, "gauge-wall", render=False, threemf=True)


def assembled(path):   # the cartridge turned from its print pose into the wiper's, on its pins: (59 - x, y + 31.3, 20 - z)
    c = cartridge_of(path).copy()
    c.vertices = np.column_stack([59 - c.vertices[:, 0], c.vertices[:, 1] + 31.3, 20 - c.vertices[:, 2]])
    # a half-turn about Y: a turn, never a mirror, so the mesh keeps its handedness
    return trimesh.util.concatenate([wiper_of(path), c])


def solid_at(m, x, y, z):
    return section(m, z).contains(Point(x, y).buffer(0.15))


def crossings(m, z, x0):
    # print pose: the tube's axis stands up; installed Z is print X - 9. Walk across the jaws at one height, print x0.
    segs = trimesh.intersections.mesh_plane(m, [0, 0, 1], [0, 0, z])
    return sorted(a[1] + (b[1] - a[1]) * (x0 - a[0]) / (b[0] - a[0]) for a, b in segs if (a[0] - x0) * (b[0] - x0) < 0)


@pytest.mark.parametrize("printed, name, dy", [(printed_wiper_of, AS_INSTALLED, 0.0), (printed_brush_of, BRUSH_INSTALLED, -6.0)])
def test_each_part_prints_as_installed(built, printed, name, dy):
    p, m = printed(built["stl"]), trimesh.load(built["stl"].with_name(name))
    assert p.is_watertight and m.is_watertight and len(m.split()) == 1
    assert p.volume == pytest.approx(m.volume, rel=1e-4)
    assert p.bounds[0][2] == pytest.approx(0, abs=0.01)
    assert np.allclose(p.bounds, m.bounds + [0, dy, LIFT], atol=0.01)   # moved, never turned or mirrored


def test_one_closed_body_standing_on_its_end(built):
    m = wiper_of(built["stl"])
    whole = trimesh.load(built["stl"])
    assert whole.is_watertight and len(whole.split()) == 4   # the mount, the brush cartridge, the spring cartridge and its ear fin; the gauges print on their own
    # 20 up, as published; 23.81 from the front jaw's foot (installed Z -17.41) to the ears' tops, full 6.7 discs round the M2 hole
    # (axis installed Z 3.05); 63.55 from the cradle's open end to the spring (drawn 0.02 into the jaw's face), the slot 4.0
    assert np.allclose(m.extents, [20.4, 14.41, 27.5], atol=0.1)   # 20.4: the jaws' feet (installed Z -16) to the mound's crown (4.4); 14.41: the screw wall's face (Y -7.81) to the seat's chute edge (6.6); 27.5: the screw wall from X -6 to 21.5
    assert m.bounds[1][0] - 9 == pytest.approx(4.4, abs=0.05)   # the mound's crown stands highest of the wiper
    assert assembled(built["stl"]).bounds[1][0] - 9 == pytest.approx(6.4, abs=0.05)   # the cartridge's ear discs, 1.4 over the tube's top
    assert m.bounds[0][2] == pytest.approx(-1.5, abs=1e-6)   # the screw wall carried 1.5 past X 20
    assert 3020 < m.volume < 3220  # mm3: the mount alone (3119, both walls' ends bevelled as the dovetails, the seat across the front jaw's foot); the cradle is the brush cartridge's, the spring and ears the spring cartridge's; the one-piece part was 7382
    assert 2300 < cartridge_of(built["stl"]).volume < 2500   # the cartridge: spring, ears, front wall, web, arms wrapping the jaw's whole ends


def test_the_slot_over_the_lip_is_open_4_wide(built):
    ys = crossings(wiper_of(built["stl"]), 10.0, 7.5)   # installed Z -3: above the head's pocket, between the screws' pills
    assert ys[1] - ys[0] == pytest.approx(3.8, abs=0.05)  # back jaw, as published
    assert ys[2] - ys[1] == pytest.approx(4.0, abs=0.05)  # slot, widened from 3.0: the wall gauge's slip fit (owner, 2026-12-01)
    assert ys[3] - ys[2] == pytest.approx(3.9, abs=0.05)  # front jaw, as published


def test_the_upper_tube_ear_prints_bare(built):
    # print x = installed Z + 9, print y = installed Y + 1.3. The ears' discs stand out past the wall behind the tube, one at each
    # end; between them is the tube's bay, and nothing stands in it: no fin, no spine, nothing to break away.
    m = assembled(built["stl"])
    bay = box(10.6, 8.0, 14.0, 15.6)
    assert all(section(m, z).intersection(bay).area > 15 for z in (1.0, 19.0))   # an ear at each end, 2.0 thick
    assert all(section(m, z).intersection(bay).area == pytest.approx(0, abs=0.01) for z in (2.2, 6.0, 10.0, 14.0, 17.8))


def test_the_spring_and_tube_holder_are_the_published_ones(built):
    ref = trimesh.load(HERE / "ref_spring.stl")
    r = ref.vertices[ref.vertices[:, 2] > 4.2 + 0.4]
    # every vertex past the front jaw's chute face, turned back into the published frame, is a published vertex
    m = assembled(built["stl"])
    v = m.vertices[(m.vertices[:, 1] > 7.02 + 0.05) & (m.vertices[:, 0] > -0.99)]   # past the web's face (installed Y 5.72), above installed Z -10
    back = unlift(v)
    back = back[~in_recess(back) & ~((back[:, 0] > 2.4) & (back[:, 0] < 17.6)) & (back[:, 1] < CAP - 0.01)]   # the ears are full discs; the spring's middle is its end section drawn through; the cap is new
    assert len(np.unique(back.round(3), axis=0)) > 700   # 760: the plate's region below installed Z -10 left out; the ears, the drawn-through middle and the capped tops taken out
    assert all(np.abs(r - p).sum(axis=1).min() < 0.01 for p in back)
    # wiper and cartridge together: the published spring and holder are still all there, above the plate's step
    back = unlift(m.vertices)
    r = r[~in_recess(r) & ~((r[:, 0] > 2.4) & (r[:, 0] < 17.6)) & (r[:, 1] < CAP) & (r[:, 1] > -10 + 24 - RISE + 0.01) & ~(r[:, 2] < 5.85)]   # nor what the web covers   # above the cap is gone by design
    found = [np.abs(back - p).sum(axis=1).min() < 0.01 for p in r]
    assert all(found)


RISE = 3.8   # the spring, ears and tube, raised: tube top 5.0 (nozzle_z 4.5 + tube_press 0.5) less the published 1.2
LIFT_IN = 0.02   # and drawn this far into the front jaw's chute face
CAP = 4.8 - RISE + 24   # the ears' caps, published frame before the lift


def unlift(v, off=0.2):   # print pose to the published frame, the lift taken off, and the cartridge's 0.2 off the jaw's face
    return np.column_stack([v[:, 2], v[:, 0] + 15 - RISE, v[:, 1] - 1.0 - off + LIFT_IN])


def in_recess(p):   # published frame: within the ears, drawn out to a 6.7 disc round the M2 hole, 2.0 thick at either end
    near = np.hypot(p[:, 1] - 23.25, p[:, 2] - 11.13) < 3.4
    return near & ((p[:, 0] < 2.05) | (p[:, 0] > 17.95))


def test_one_flat_deck_closes_the_slot_its_whole_length_and_nothing_stands_on_it(built):
    # print x = installed Z + 9, print y = installed Y + 1.3: the deck is installed Z 0 to 3.1, the chute's main edge; the slot's middle installed Y -2
    b = wiper_of(built["stl"])
    for z in (0.3, 5.0, 10.0, 15.0, 19.7):
        assert solid_at(b, 9.65, -0.7, z) and solid_at(b, 11.6, -0.7, z)   # the deck, over the slot, 3.1 thick (11.6: clear of the 1.0 round on its X 20 top edge)
        assert z > 18 or not solid_at(b, 12.3, -0.7, z)       # nothing of the mount above it but the mound's ramp, in the last 1.9 at the front end: the published end walls stood 2 and 4


def test_the_front_end_hugs_the_chutes_corner_with_a_gusset_under_a_mound(built):
    # print x = installed Z + 9, print y = installed Y + 1.3, print z = 20 - installed X. The deck's top is installed Z 3.1, its
    # edges Y -7.8 and 3.9, the front jaw's chute face; the forward wall's slot X -4.0 to 0; the mound's crown Z 4.4, 0.3 over the
    # wall's top. Past the slot the screw wall (lip face Y -4.0) runs on its whole height, to X -6.0, and a gusset stands against
    # it, upright across the lip's line, its face whole against the forward wall's outside face
    m = wiper_of(built["stl"])
    for z in (20.5, 22.0, 23.5):   # the slot: the screw wall outside the lip's line, the mound over it, nothing between
        assert solid_at(m, 10.0, -4.5, z)
        assert not any(solid_at(m, x, y, z) for x in (5.0, 9.5, 12.0) for y in (-2.4, 1.0, 3.0))
        assert solid_at(m, 12.25, -1.0, z) and solid_at(m, 13.0, -1.0, z) and not solid_at(m, 13.6, -1.0, z)   # the mound's ceiling is the datum, flush: solid from the deck's top up to its crown
    assert solid_at(m, 12.6, -3.0, 22.0) and not solid_at(m, 13.6, -3.0, 22.0)   # over the screw wall the mound eases down, smooth, behind the lip's line
    assert solid_at(m, 12.6, 5.0, 22.0) and solid_at(m, 11.0, 5.0, 10.0)   # (12.6: under the mound's round at the chute face) the mound and the deck reach the front jaw's chute face
    # past the slot, the gusset: a plain wall 2.0 thick, whole from its face on the forward wall (X -4.0) to its end; its long edge
    # from the deck's top at the front jaw's chute face (Y 3.9, Z 3.1) to the screw wall's bottom (Y -4.0, Z -16.0)
    assert not solid_at(m, 12.3, -1.0, 25.8)   # flat on top, past the mound's ramp
    for z in (24.2, 25.0, 25.8):
        assert solid_at(m, 11.0, 4.2, z) and not solid_at(m, 11.0, 5.5, z)   # under the deck's top
        assert solid_at(m, 2.3, 0.3, z) and not solid_at(m, 2.3, 2.3, z)       # halfway down, halfway across
        assert solid_at(m, -6.0, -4.5, z) and not solid_at(m, -6.0, -1.2, z)   # near the bottom, the screw wall and little more
        assert solid_at(m, -6.6, -4.5, z) and not solid_at(m, -7.5, -4.5, z)   # the screw wall its whole height, to the cradle's base


def test_the_tube_ears_are_whole_discs(built):
    # print x = installed Z + 9, print y = installed Y + 1.3; the M2 hole's axis at installed (Y 10.81, Z 3.05)
    m = assembled(built["stl"])
    for z in (1.0, 19.0):   # each ear, 2.0 thick at either end
        assert all(solid_at(m, 12.05 + 2.6 * np.cos(a), 12.11 + 2.6 * np.sin(a), z) for a in np.linspace(0, 2 * np.pi, 12, endpoint=False))
        assert not solid_at(m, 12.05, 12.11, z)   # the hole
    assert not solid_at(m, 14.65, 12.11, 10.0)   # the tube's bay between them


# The brush in its cradle. Print x = installed Z + 9, print y = installed Y + 1.3, print z = 20 - installed X. The head's slot runs
# installed X 4.5 to 15.5 (print z 4.5 to 15.5), floor installed Z -14.0 (x -5.0) to -6.2 (x 2.8). The cradle is 40.4 long from the
# back jaw's face (installed Y -7.8, print y -6.5): floor only for the first 20, then a tall wall with a lip on the bed side and a
# wall with a lip each long side, the same on both: lips as thick as the walls, 2.0, and 1.25 over each shoulder. No fins.
def test_the_brush_lies_whole_in_a_cradle_open_at_the_far_end(built):
    m = wiper_of(built["stl"], BRUSH_INSTALLED)
    assert m.bounds[0][1] == pytest.approx(-48.21 + 1.3, abs=0.05)   # the far end, square: the head's 40 and 0.4 of play from the screw wall's face
    for y in (-32.0, -42.0):
        assert all(solid_at(m, 0.0, y, z) for z in (3.5, 16.5))           # a wall each long side, the same on both
        assert not any(solid_at(m, 0.0, y, z) for z in (5.0, 10.0, 15.0))  # the head's slot
        for x in (3.0, 4.2):   # the lips, 2.0 thick, 1.35 over its shoulders (4.2: under the 0.6 round on their inner top edges)
            assert solid_at(m, x, y, 5.2) and solid_at(m, x, y, 14.8)
            assert not any(solid_at(m, x, y, z) for z in (6.2, 10.0, 13.8))   # the bristles' way out between the lips, 6.0 to 14.0
        assert not solid_at(m, 5.0, y, 5.6)
        assert solid_at(m, -6.0, y, 10.0) and not solid_at(m, -4.0, y, 10.0)   # the floor under it
    # the clear run in front of the mount screws: the walls run up to the back jaw now (to Y + Z = -21.75), so between them only the floor
    assert solid_at(m, -6.0, -15.0, 10.0)
    assert solid_at(m, 0.0, -15.0, 3.5) and solid_at(m, 0.0, -15.0, 16.5)   # a wall each side, up to the jaw
    assert not any(solid_at(m, x, -15.0, z) for x in (-4.5, 0.0, 3.2, 6.0) for z in (7.0, 10.0, 13.0))
    assert not solid_at(m, 0.0, -46.6, 10.0)   # the far end open: the head slides in there
    assert not any(solid_at(m, -3.0, y, 10.0) for y in np.arange(-46.0, -26.5, 0.25))   # no fins across the head's slot
    assert solid_at(wiper_of(built["stl"]), 0.5, -6.0, 10.0)        # its near end butts the back jaw's face, between two grooves of the scale: no pocket
    w = wiper_of(built["stl"])
    for y in (-6.0, -3.2):   # the back jaw stands down to the base (installed Z -16.0), on the mount; the cradle is a part of its own
        assert all(solid_at(w, x, y, 19.5) for x in (-5.2, -6.1, -6.8))
        assert not any(solid_at(m, x, y, 19.5) for x in (-5.2, -6.1, -6.8))


# A millimetre scale between the pills, on the face the screw heads rest on: grooves at installed Z -9 to -4, the length of the pills' travel.
def test_a_millimetre_scale_stands_between_the_pills(built):
    m = wiper_of(built["stl"])
    for zi in range(-9, -3):
        assert not solid_at(m, zi + 9, -6.25, 10.0) and solid_at(m, zi + 9.5, -6.25, 10.0)


# The wall gauge: a comb printed flat, slots 3.0 to 7.5 wide for the chute wall.
def test_the_wall_gauge_is_a_comb_of_ten_slots(gauge_built):
    g = trimesh.load(gauge_built["stl"])
    assert g.is_watertight and len(g.split()) == 1
    assert np.allclose(g.extents, [17.0, 85.5, 3.0], atol=0.05) and g.bounds[0][2] == pytest.approx(0, abs=1e-6)
    x = g.bounds[0][0] + 5.0   # across the teeth, 7 from the spine
    segs = trimesh.intersections.mesh_plane(g, [0, 0, 1], [0, 0, 1.5])
    ys = sorted(a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in segs if (a[0] - x) * (b[0] - x) < 0)
    assert np.allclose(np.diff(ys)[1::2], [3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5], atol=0.02)


def test_3mf_holds_four_named_objects(built):
    model = zipfile.ZipFile(built["3mf"]).read("3D/3dmodel.model").decode()
    assert model.count("<object ") == 4   # each a body of its own
    assert all(f'name="{n}"' in model for n in ("nozzle-wiper", "brush-cartridge", "spring-cartridge", "fin-ear"))
    assert 'name="wall-gauge"' not in model


def test_gauge_3mf_is_one_named_object(gauge_built):
    model = zipfile.ZipFile(gauge_built["3mf"]).read("3D/3dmodel.model").decode()
    assert model.count("<object ") == 1 and 'name="wall-gauge"' in model


# The mount screws run in vertical pills as on the stock K2 Plus wiper (parts.md): 3.8 across, 5.0 of travel, countersunk; the
# front jaw's self-tapped holes 2.8 across, drawn out the same, blind 0.9 short of the chute face. Print x = installed Z + 9,
# print y = installed Y + 1.3, print z = 20 - installed X. The screws are at installed X 5 and 15; the pills run from installed
# Z -4.0 to -9.0 (screw axes).
SCREW_X = 5.0
TRAVEL = 5.0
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
        assert not solid_at(m, MID + s * (TRAVEL / 2 + 3.0), -6.3, z)   # just inside the back jaw's face: half the travel and the countersink (round: 3.0)
        assert solid_at(m, MID + s * (TRAVEL / 2 + 3.0), -4.5, z)       # past its depth, the jaw


def test_the_raised_spring_grows_from_the_front_jaws_chute_face_and_hangs_clear_below(built):
    # print x = installed Z + 9, print y = installed Y + 1.3, print z = 20 - installed X
    b = assembled(built["stl"])
    for z in (1.0, 10.0, 19.0):
        # the W's root, raised 3.8 (published -17.4 to -11 at the face, now -13.6 to -7.2, its fillet -8.6 at 0.2 out), one solid with the jaw across the face
        assert all(solid_at(b, x, 4.3 + 1.3, z) for x in (-3.8, -3.0, -1.2))   # 0.4 past the face, in the cartridge's front wall and web
        assert not solid_at(b, -5.0, 7.0 + 1.3, z)   # under the W past the plate (installed Y 6.4): air, so nothing stops its travel
    # the tap pills stop 0.9 short of the chute face: the root stands on whole jaw there
    for z in (5.0, 15.0):
        assert solid_at(b, MID, 3.45 + 1.3, z) and not solid_at(b, MID, 2.6 + 1.3, z)


# the stood-on-end pose back to installed: the turn a hand makes, undone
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
    assert shared < 0.3   # 0.237 measured, all of it in the first 0.5 up: that fillet, as before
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


# The spring cartridge wraps the front jaw (owner, 2026-12-03): an arm at each end in a dovetail notch, the jaw set in 1.4 at its chute
# face (installed Y 3.9) and 2.9 at the slot face, 0.2 slip; a web across the face; its rim on a seat across the jaw's foot (installed
# Z -16 to -13.5). Print x = installed Z + 9, print y = installed Y + 1.3, print z = 20 - installed X.
def test_the_cartridge_wraps_the_front_jaw_on_two_dovetails_and_a_seat(built):
    w, c = wiper_of(built["stl"]), cartridge_of(built["stl"])
    assert c.is_watertight and c.bounds[0][2] == pytest.approx(0, abs=1e-6) and c.extents[2] == pytest.approx(20.0, abs=0.01)
    c = c.copy()
    c.vertices = np.column_stack([59 - c.vertices[:, 0], c.vertices[:, 1] + 31.3, 20 - c.vertices[:, 2]])
    for z in (19.5, 18.5, 10.0, 1.5, 0.5):   # through each arm, the middle, and the ears: nothing overlaps
        assert section(w, z).intersection(section(c, z)).area < 0.01
    P = lambda X, Y, Z: (Z + 9, Y + 1.3, 20 - X)
    for x, s in ((0, 1), (20, -1)):   # at each end, installed Z -12.5: the jaw widest at its chute face, the arm necked there
        X = lambda d: x + s * d
        assert solid_at(w, *P(X(2.0), 3.7, -12.5)) and not solid_at(c, *P(X(2.0), 3.7, -12.5))   # the jaw at the chute face
        assert solid_at(c, *P(X(0.6), 3.7, -12.5)) and not solid_at(w, *P(X(0.6), 3.7, -12.5))   # the arm's neck beside it
        assert solid_at(c, *P(X(2.0), 0.5, -12.5)) and not solid_at(w, *P(X(2.0), 0.5, -12.5))   # the arm behind the neck, wider
        assert solid_at(w, *P(X(3.2), 0.5, -12.5))   # the jaw beside it
        assert solid_at(c, *P(X(0.6), 3.7, 2.8))     # the arm the jaw's whole height
    assert solid_at(w, *P(10.0, 5.5, -14.5)) and not solid_at(c, *P(10.0, 5.5, -14.5))   # the seat, under the front wall
    assert solid_at(c, *P(10.0, 5.5, -13.0)) and solid_at(c, *P(10.0, 5.0, 2.8))   # the front wall on it, and the web up to the deck's top
    assert not solid_at(w, *P(10.0, 3.0, -16.5))   # nothing of the wiper below its foot


@pytest.mark.parametrize("pull", [1.0, 2.0])
def test_the_spring_cartridge_cannot_pull_off_the_jaws_face(built, pull):
    # the bevel's direction, flipped by three agents: moved straight off the face (+Y), each arm runs into the jaw behind its neck
    w, c = wiper_of(built["stl"]), cartridge_of(built["stl"])
    c = c.copy()
    c.vertices = np.column_stack([59 - c.vertices[:, 0], c.vertices[:, 1] + 31.3 + pull, 20 - c.vertices[:, 2]])
    for z in (18.0, 2.0):   # through each arm behind its neck and the jaw beside it, installed X 2.0 and 18.0 (0.2 slip is 0.56 along Y)
        assert section(w, z).intersection(section(c, z)).area > 0.1


def test_the_ear_fin_is_a_two_line_stub_between_the_ears_touching_only_at_its_ribs(built):
    ear = [b for b in trimesh.load(built["stl"]).split() if b.bounds[0][2] > 1.0]
    assert len(ear) == 1
    f = ear[0]
    assert f.is_watertight and f.bounds[0][2] == pytest.approx(1.98 + 0.2, abs=0.01) and f.bounds[1][2] == pytest.approx(18.02, abs=0.01)
    assert 40 < f.volume < 50   # mm3: a 1.0 x 3.0 stub, its top narrowed to 0.6
    top = f.section(plane_origin=[0, 0, 17.95], plane_normal=[0, 0, 1]).to_planar()[0]
    assert len(top.polygons_closed) == 3   # three ribs reach the upper ear; nothing else does




# The brush cartridge on the screw wall: two dovetails, the same section as the spring cartridge's, at the wall's two ends. The
# ends are 27.5 apart round a cradle centred at X 10, so the set is asymmetric: its mirror image must not seat.
def test_the_brush_cartridge_seats_on_the_screw_wall_one_way_round(built, tmp_path):
    from shop.testing import seated_overlap
    wiper, brush = printed_wiper_of(built["stl"]), printed_brush_of(built["stl"])
    assert seated_overlap(tmp_path, wiper, brush, "translate([0, 6, 0])") == pytest.approx(0, abs=0.01)
    # The two dovetails mirror each other about X 7.75, so the mirror image seats as cleanly; what engages then is the head's slot,
    # which must lie under the tube, centred on X 10, not 4.5 off.
    assert seated_overlap(tmp_path, wiper, brush, "translate([15.5, 6, 0])", mirror="[1, 0, 0]") == pytest.approx(0, abs=0.01)
    seated = brush.copy(); seated.apply_translation([0, 6, 0])
    slot = seated.slice_plane([0, -30, 0], [0, 1, 0]).slice_plane([0, -29, 0], [0, -1, 0])
    inner = sorted(v for v in slot.vertices[:, 0] if 3 < v < 17)
    assert (inner[0] + inner[-1]) / 2 == pytest.approx(10.0, abs=0.01)   # the slot's walls centred on X 10, the tube's middle
    for x in (-5.8, 21.3):   # each arm reaches into its notch, past the wall's face, and stands on the notch's floor
        arm = seated.slice_plane([x - 0.1, 0, 0], [1, 0, 0]).slice_plane([x + 0.1, 0, 0], [-1, 0, 0])
        assert arm.bounds[1][1] == pytest.approx(-7.81 + 3.8 - 0.2, abs=0.05)   # the wall's whole 3.8, less dt_clear
    for x0, s in ((-6.0, 1), (21.5, -1)):   # the hold: the wall wide at its outer face, the arm behind it; it cannot pull off the face
        X = x0 + s * 2.0
        assert solid_at(wiper, X, -7.81 + 0.3, 8.0) and not solid_at(seated, X, -7.81 + 0.3, 8.0)
        assert solid_at(seated, X, -7.81 + 3.3, 8.0) and not solid_at(wiper, X, -7.81 + 3.3, 8.0)
    arms = seated.slice_plane([0, -7.81, 0], [0, 1, 0])
    assert arms.bounds[0][2] == pytest.approx(2.0, abs=0.01)   # on the notch's floor, 2.0 over the bed


def test_one_gauge_for_both_cartridges(tmp_path):
    for f in ("model.scad", "ref_mount.stl", "ref_spring.stl", "part-gauge-dovetail.scad"):
        (tmp_path / f).write_bytes((HERE / f).read_bytes())
    paths = build_scad(tmp_path / "part-gauge-dovetail.scad", tmp_path, "gauge-dovetail", render=False, threemf=True)
    jaw, band = sorted(trimesh.load(paths["stl"]).split(), key=lambda b: b.bounds[0][1])
    assert jaw.is_watertight and band.is_watertight
    from shop.testing import seated_overlap
    assert seated_overlap(tmp_path, jaw, band, "translate([0, -12, 2.5])") == pytest.approx(0, abs=0.01)   # down onto the seat
    assert seated_overlap(tmp_path, jaw, band, "translate([0, -11, 2.5])") > 0.1   # pulled 1.0 off the jaw's face, each arm runs into the jaw


def test_the_spring_print_props_its_top_arm_and_keeps_the_brim_out_of_the_w(tmp_path):
    for f in ("model.scad", "ref_mount.stl", "ref_spring.stl", "part-spring.scad"):
        (tmp_path / f).write_bytes((HERE / f).read_bytes())
    paths = build_scad(tmp_path / "part-spring.scad", tmp_path, "spring", render=False, threemf=True)
    brim, part = sorted(trimesh.load(paths["stl"]).split(), key=lambda b: b.volume)
    assert brim.is_watertight and part.is_watertight
    assert brim.bounds[1][2] == pytest.approx(0.2, abs=0.01)   # one layer
    assert 2500 < part.volume < 2750   # the cartridge (2300 to 2500), its ear fin and three arm fins
    # no brim inside the foot's hull: none in the W's slots
    from shapely.geometry import MultiPoint, Point
    foot = part.vertices[part.vertices[:, 2] < 0.01][:, :2]
    hull = MultiPoint(foot).convex_hull.buffer(-0.05)   # the brim's inner edge lies on the hull
    assert not any(hull.contains(Point(*v[:2])) for v in brim.vertices)


def test_four_dovetails_seat_and_hold(tmp_path):
    for f in ("model.scad", "ref_mount.stl", "ref_spring.stl", "part-gauge-dovetails.scad"):
        (tmp_path / f).write_bytes((HERE / f).read_bytes())
    paths = build_scad(tmp_path / "part-gauge-dovetails.scad", tmp_path, "gauge-dovetails", render=False, threemf=True)
    bodies = sorted(trimesh.load(paths["stl"]).split(), key=lambda b: (b.bounds[0][0], b.bounds[0][1]))
    assert len(bodies) == 8 and all(b.is_watertight for b in bodies)
    from shop.testing import seated_overlap
    for socket, key in zip(bodies[::2], bodies[1::2]):
        assert seated_overlap(tmp_path, socket, key, "translate([0, -12, 2.5])") == pytest.approx(0, abs=0.01)   # down onto the floor
        assert seated_overlap(tmp_path, socket, key, "translate([0, -11, 2.5])") > 0.1   # pulled 1.0 off the face, the arms run into the wall


# The spring test plate (owner, 2026-12-03): two cartridges on one 45° rail along the front jaw's chute face. Each seats clear,
# cannot come off the face or lift off the rail, and nothing of either stands over the tube's crown between the ears.
def overlap(tmp_path, scad):   # volume of an OpenSCAD expression; a far 1 mm cube keeps the export from being empty
    src = tmp_path / "q.scad"
    src.write_text(f'use <{HERE / "model.scad"}>\nunion() {{ translate([500, 0, 0]) cube(1); {scad} }}\n')
    out = tmp_path / "q.stl"
    OpenSCAD().run(src, out, "--export-format", "asciistl")
    return trimesh.load(out).volume - 1.0


@pytest.mark.parametrize("cart", ["spring_a", "spring_b"])
def test_each_spring_cartridge_slides_on_the_rail_and_holds(tmp_path, cart):
    assert overlap(tmp_path, f'intersection() {{ wiper("rail"); {cart}(); }}') == pytest.approx(0, abs=0.01)
    assert overlap(tmp_path, f'intersection() {{ wiper("rail"); translate([0, 1, 0]) {cart}(); }}') > 0.5   # pulled off the face
    assert overlap(tmp_path, f'intersection() {{ wiper("rail"); translate([0, 0, 0.5]) {cart}(); }}') > 0.5   # lifted half the lip's 1.0 under the ridge
    assert overlap(tmp_path, f'intersection() {{ {cart}(); translate([3.01, 7, 5.05]) cube([13.98, 8, 5]); }}') == pytest.approx(0, abs=0.01)   # the crown's clear
