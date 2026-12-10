"""Tests for the nozzle wiper: bounding box, volume window, feature counts."""

import re
import zipfile
from pathlib import Path

import numpy as np
import pytest
import trimesh
from shapely.geometry import Point, box
from shop.overhang import flat_spans
from shop.scad import OpenSCAD, build_scad, find_openscad, split_bodies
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
    OpenSCAD().run(d / "model.scad", d / BARE, "-D", "with_supports=false", "--export-format", "asciistl")   # the plate, fins snapped off
    return paths


AS_INSTALLED = "wiper_installed.stl"
BRUSH_INSTALLED = "brush_installed.stl"
BARE = "print_bare.stl"   # the print pose without the breakaway fins: the parts as used, for every fit and size test


def bare(built):
    return built["stl"].with_name(BARE)
LIFT = 18.7   # the print pose: every part as installed, the jaws' feet (installed Z -18.7) on the bed
SEAT_TOP = 2.5 - LIFT   # installed Z of the shelves' tops, the rails' feet: -16.2
HEAD_X = 4.5 - LIFT + 9   # the brush head's floor, the brush rail's top (installed Z -14.2), in wiper_of()'s frame


def printed_wiper_of(path):   # the mount as it stands on the plate: of the bodies left of the spring, the one reaching furthest back
    return max((b for b in trimesh.load(path).split() if b.centroid[0] < 43), key=lambda b: b.bounds[1][1])


def printed_brush_of(path):   # the brush cartridge on the plate, 12 toward you of where it is used
    return min(trimesh.load(path).split(), key=lambda b: b.bounds[0][1])


# The installed outputs (part="wiper" and the rest) are in the datum frame: origin at the datum, machine axes (+X outward from the
# chute, +Y toward the back of the chamber). model.scad draws them in a construction frame and turns them once (to_datum()). These
# tests measure in the construction frame, as do the module calls below: "installed X, Y, Z" in them means construction X, Y, Z.
DATUM_C = (-0.2, -4.0, 3.1)   # the datum in the construction frame: the post's cut-out side, the chute wall's outer face, the main edge


def construction(m):   # an installed (datum-frame) mesh turned back into the construction frame: a quarter turn, never a mirror
    m = m.copy()
    v = m.vertices
    m.vertices = np.column_stack([v[:, 1] + DATUM_C[0], -v[:, 0] + DATUM_C[1], v[:, 2] + DATUM_C[2]])
    return m


def wiper_of(path, name=AS_INSTALLED):
    # The wiper stood on its end, the frame these tests measure in: x = installed Z + 9, y = installed Y + 1.3, z = 20 - installed X.
    # A turn of the installed part, never a mirror. test_the_printed_wiper_is_the_installed_one_turned ties it to the printed mesh.
    m = construction(trimesh.load(Path(path).with_name(name)))
    v = m.vertices
    m.vertices = np.column_stack([v[:, 2] + 9, v[:, 1] + 1.3, 20 - v[:, 0]])
    return m


def cartridge_of(path):   # the spring as it prints, behind the wiper: print x past 43
    return next(b for b in trimesh.load(path).split() if b.centroid[0] > 43)


@pytest.fixture(scope="module")
def gauge_built(tmp_path_factory):   # the wall gauge is its own print: part-gauge-wall.scad
    d = tmp_path_factory.mktemp("gauge")
    (d / "part-gauge-wall.scad").write_bytes((HERE / "part-gauge-wall.scad").read_bytes())
    return build_scad(d / "part-gauge-wall.scad", d, "gauge-wall", render=False, threemf=True)


# The main plate's spring is C, on the cleat (spring_c): printed as installed, its plate's underside (installed Z SEAT_TOP + 0.2) on the bed.
C_BOT = 2.5 - 18.7 + 0.2   # SEAT_TOP + c_slip
SPRING_SEATED = f"translate([-45, -25, {C_BOT + 18.7:.4f}])"   # the plate to the mount's print pose: a shift, no turn
TUBE_Y, TUBE_Z = 5.5, 2.8   # the lean tube's axis, installed: the README Spec's crown, X -9.5 and 1.7 over the main edge (Z 4.8 over the recess floor)
EAR_R = 3.35   # the ears' discs round the M2 hole on the tube's axis


def spring_installed(path):   # the spring from its print pose to installed: (px - 45, py - 25, pz + C_BOT), a shift
    c = cartridge_of(path).copy()
    c.vertices = np.column_stack([c.vertices[:, 0] - 45, c.vertices[:, 1] - 25, c.vertices[:, 2] + C_BOT])
    return c


def assembled(path):   # the spring, installed, in the wiper's stood-on-end frame: (Z + 9, Y + 1.3, 20 - X)
    c = spring_installed(path)
    c.vertices = np.column_stack([c.vertices[:, 2] + 9, c.vertices[:, 1] + 1.3, 20 - c.vertices[:, 0]])
    # turns only, never a mirror, so the mesh keeps its handedness
    return trimesh.util.concatenate([wiper_of(path), c])


def solid_at(m, x, y, z):
    return section(m, z).contains(Point(x, y).buffer(0.15))


def crossings(m, z, x0):
    # print pose: the tube's axis stands up; installed Z is print X - 9. Walk across the jaws at one height, print x0.
    segs = trimesh.intersections.mesh_plane(m, [0, 0, 1], [0, 0, z])
    return sorted(a[1] + (b[1] - a[1]) * (x0 - a[0]) / (b[0] - a[0]) for a, b in segs if (a[0] - x0) * (b[0] - x0) < 0)


@pytest.mark.parametrize("printed, name, dy", [(printed_wiper_of, AS_INSTALLED, 0.0), (printed_brush_of, BRUSH_INSTALLED, -12.0)])
def test_each_part_prints_as_installed(built, printed, name, dy):
    p, m = printed(bare(built)), construction(trimesh.load(built["stl"].with_name(name)))
    assert p.is_watertight and m.is_watertight and len(m.split()) == 1
    assert p.volume == pytest.approx(m.volume, rel=1e-4)
    assert p.bounds[0][2] == pytest.approx(0, abs=0.01)
    assert np.allclose(p.bounds, m.bounds + [0, dy, LIFT], atol=0.01)   # moved, never turned or mirrored


def test_one_closed_body_standing_on_its_end(built):
    m = wiper_of(built["stl"])
    whole = trimesh.load(built["stl"])
    assert whole.is_watertight and len(whole.split()) == 3   # the mount, the brush cartridge, the flat spring; the gauges print on their own
    # 20 up, as published; 23.81 from the front jaw's foot (installed Z -17.41) to the ears' tops, full 6.7 discs round the M2 hole
    # (axis installed Z 2.8); 63.55 from the cradle's open end to the spring (drawn 0.02 into the jaw's face), the slot 4.0
    assert np.allclose(m.extents, [LIFT + 4.4, 25.1, 27.2], atol=0.1)   # 23.1: the jaws' feet (installed Z -18.7) to the mound's crown (4.4); 25.1: the brush rails' shelves (Y -17.6) to the spring shelf's chute edge (7.5, flush with the S's front; 6.2 before); 27.2: the screw wall from X -5.7 to 21.5
    assert m.bounds[1][0] - 9 == pytest.approx(4.4, abs=0.05)   # the mound's crown stands highest of the wiper
    assert assembled(built["stl"]).bounds[1][0] - 9 == pytest.approx(TUBE_Z + EAR_R, abs=0.05)   # the spring's ear discs, 6.15: 1.35 over the tube's top
    assert m.bounds[0][2] == pytest.approx(-1.5, abs=1e-6)   # the screw wall carried 1.5 past X 20
    assert 4270 < m.volume < 4470  # mm3: the mount alone (4372: the spring's shelf out to the S's front face, 7.5; 4307 with it at 6.2, the front jaw 2.0; 5087 at 3.9 with the cleat; the spring's shelf and cleat in place of the rail seat; 5361 with the rail seat: the foot at Z -18.7, the notch under the lean tube at Y 5.5; 4789 with the foot at -15.7; 5173 with the foot at -18.5 and the tube at Y 3.5); the one-piece part was 7382
    assert 1020 < cartridge_of(bare(built)).volume < 1100   # C: the foot 5.3 on the cleat, flush with the S's front face (1060; 883 with the foot 4.0), the S 4.0 deep, centred under the tube 1.5 off the jaw, two bars and the tube bar, whole ear discs (883; the flat spring on the rail was 1642)


def test_the_slot_over_the_lip_is_open_4_wide(built):
    ys = crossings(wiper_of(built["stl"]), 10.0, 6.0)   # installed Z -3, under the tube's notch: above the head's pocket, between the screws' pills
    assert ys[1] - ys[0] == pytest.approx(3.8, abs=0.05)  # back jaw, as published
    assert ys[2] - ys[1] == pytest.approx(4.0, abs=0.05)  # slot, widened from 3.0: the wall gauge's slip fit (owner, 2026-12-01)
    assert ys[3] - ys[2] == pytest.approx(2.0, abs=0.05)  # front jaw, the bare's plate (owner, 2026-12-09: "match the bare"); 3.9 as published


def test_the_upper_tube_ear_prints_bare(built):
    # print x = installed Z + 9, print y = installed Y + 1.3. The ears' discs stand out past the wall behind the tube, one at each
    # end; between them is the tube's bay, and nothing stands in it: no fin, no spine, nothing to break away.
    m = assembled(built["stl"])
    cx, cy = TUBE_Z + 9, TUBE_Y + 1.3
    bay = box(cx - 1.45, cy - 2.0, cx + 1.95, cy + 1.4)   # round the lean tube, over the notched jaw
    assert all(section(m, z).intersection(bay).area > 8 for z in (1.0, 19.0))   # an ear at each end, 2.0 thick
    assert all(section(m, z).intersection(bay).area == pytest.approx(0, abs=0.01) for z in (2.2, 6.0, 10.0, 14.0, 17.8))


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
    # edges Y -7.8 and 3.9, the front jaw's chute face; the forward wall's slot X -3.7 to 0; the mound's crown Z 4.4, its ceiling on the
    # wall's top. Past the slot the screw wall (lip face Y -4.0) runs on its whole height, to X -5.7, and a gusset stands against
    # it, upright across the lip's line, its face whole against the forward wall's outside face
    m = wiper_of(built["stl"])
    for z in (20.5, 22.0, 23.5):   # the slot: the screw wall outside the lip's line, the mound over it, nothing between
        assert solid_at(m, 10.0, -4.5, z)
        assert not any(solid_at(m, x, y, z) for x in (5.0, 9.5, 12.0) for y in (-2.4, 1.0, 3.0))
        assert solid_at(m, 12.25, -1.0, z) and solid_at(m, 13.0, -1.0, z) and not solid_at(m, 13.6, -1.0, z)   # the mound's ceiling is the datum, flush: solid from the deck's top up to its crown
    assert solid_at(m, 12.6, -3.0, 22.0) and not solid_at(m, 13.6, -3.0, 22.0)   # over the screw wall the mound eases down, smooth, behind the lip's line
    assert solid_at(m, 12.6, 2.8, 22.0) and solid_at(m, 11.0, 2.0, 10.0)   # (12.6: under the mound's round at the chute face) the mound reaches the front jaw's chute face past the slot; the deck stops at the tube's notch
    assert not solid_at(m, 11.0, 5.0, 10.0)   # the notch under the lean tube
    # past the slot, the gusset: a plain wall 2.0 thick, whole from its face on the forward wall (X -3.7) to its end; its long edge
    # from the deck's top at the front jaw's chute face (Y 2.0, Z 3.1) to the screw wall's bottom (Y -4.0, Z -18.7)
    assert not solid_at(m, 12.3, -1.0, 25.5)   # flat on top, past the mound's ramp
    for z in (23.9, 24.7, 25.5):
        assert solid_at(m, 11.0, 2.6, z) and not solid_at(m, 11.0, 3.6, z)   # under the deck's top
        assert solid_at(m, 2.3, 0.3, z) and not solid_at(m, 2.3, 2.3, z)       # halfway down, halfway across
        assert solid_at(m, -6.0, -4.5, z) and not solid_at(m, -6.0, -1.2, z)   # near the bottom, the screw wall and little more
        assert solid_at(m, 9 - LIFT + 0.4, -4.5, z) and not solid_at(m, 9 - LIFT - 0.5, -4.5, z)   # the screw wall its whole height, to the cradle's base


def test_the_tube_ears_are_whole_discs(built):
    # print x = installed Z + 9, print y = installed Y + 1.3; the M2 hole's axis on the lean tube's
    m = assembled(built["stl"])
    cx, cy = TUBE_Z + 9, TUBE_Y + 1.3
    for z in (1.0, 19.0):   # each ear, 2.0 thick at either end
        assert all(solid_at(m, cx + 2.6 * np.cos(a), cy + 2.6 * np.sin(a), z) for a in np.linspace(0, 2 * np.pi, 12, endpoint=False))
        assert not solid_at(m, cx, cy, z)   # the hole
    assert not solid_at(m, cx + 2.6, cy, 10.0)   # the tube's bay between them


# The brush in its cradle. Print x = installed Z + 9, print y = installed Y + 1.3, print z = 20 - installed X. The head's slot runs
# installed X 4.5 to 15.5 (print z 4.5 to 15.5), floor installed Z -14.2 (HEAD_X, x -5.2, the brush rail's top) to -6.7 (x 2.3). The cradle is 40.4 long from the
# back jaw's face (installed Y -7.8, print y -6.5): floor only for the first 20, then a tall wall with a lip on the bed side and a
# wall with a lip each long side, the same on both: lips as thick as the walls, 2.0, and 1.25 over each shoulder. No fins.
def test_the_brush_lies_whole_in_a_cradle_open_at_the_far_end(built):
    m, h = wiper_of(built["stl"], BRUSH_INSTALLED), HEAD_X   # every x below is a height over the head's floor
    assert m.bounds[0][1] == pytest.approx(-48.21 + 1.3, abs=0.05)   # the far end, square: the head's 40 and 0.4 of play from the screw wall's face
    for y in (-32.0, -42.0):
        assert all(solid_at(m, h + 5.0, y, z) for z in (3.5, 16.5))           # a wall each long side, the same on both
        assert not any(solid_at(m, h + 5.0, y, z) for z in (5.0, 10.0, 15.0))  # the head's slot
        for x in (h + 8.0, h + 9.2):   # the lips, 2.0 thick from 7.5 up, 1.35 over its shoulders (9.2: under the 0.6 round on their inner top edges)
            assert solid_at(m, x, y, 5.2) and solid_at(m, x, y, 14.8)
            assert not any(solid_at(m, x, y, z) for z in (6.2, 10.0, 13.8))   # the bristles' way out between the lips, 6.0 to 14.0
        assert not solid_at(m, h + 10.5, y, 5.6)
        assert solid_at(m, h - 1.0, y, 10.0) and not solid_at(m, h + 1.0, y, 10.0)   # the floor under it
    # the clear run in front of the mount screws: the walls run up to the back jaw now (to Y + Z = -21.75), so between them only the floor
    assert solid_at(m, h - 1.0, -18.0, 10.0)   # the floor, past the shelf and rail cut through the cartridge (10 out from the wall)
    assert solid_at(m, h + 5.0, -15.0, 3.5) and solid_at(m, h + 5.0, -15.0, 16.5)   # a wall each side, up to the jaw
    assert not any(solid_at(m, h + dx, -15.0, z) for dx in (0.5, 5.0, 8.2, 11.0) for z in (7.0, 10.0, 13.0))
    assert not solid_at(m, h + 5.0, -46.6, 10.0)   # the far end open: the head slides in there
    assert not any(solid_at(m, h + 2.0, y, 10.0) for y in np.arange(-46.0, -26.5, 0.25))   # no fins across the head's slot
    assert solid_at(wiper_of(built["stl"]), 0.5, -6.0, 10.0)        # its near end butts the back jaw's face, between two grooves of the scale: no pocket
    w = wiper_of(built["stl"])
    for y in (-6.0, -3.2):   # the back jaw stands down to the base (installed Z -18.7), on the mount; the cradle is a part of its own
        assert all(solid_at(w, h - dx, y, 19.5) for dx in (0.2, 1.1, 1.8))
        assert not any(solid_at(m, h - dx, y, 19.5) for dx in (0.2, 1.1, 1.8))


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


def test_3mf_holds_three_named_objects(built):
    model = zipfile.ZipFile(built["3mf"]).read("3D/3dmodel.model").decode()
    assert model.count("<object ") == 3   # each a body of its own
    assert all(f'name="{n}"' in model for n in ("nozzle-wiper", "brush-cartridge", "spring-cartridge"))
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
JAWS = {"back jaw": (-4.6, 3.8), "front jaw": (2.0, 2.8)}   # the front jaw 2.0: its pill ends 1.1 in, construction Y 0.7 inside it   # print y mid jaw, pill width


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


def test_the_tap_pills_stop_short_of_the_front_jaws_chute_face(built):
    b = wiper_of(built["stl"])
    for z in (5.0, 15.0):
        assert solid_at(b, MID, 1.55 + 1.3, z) and not solid_at(b, MID, 0.8 + 1.3, z)   # tap_wall 0.9 left at the 2.0 jaw's chute face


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
    return construction(trimesh.load(build_scad(d / "model.scad", d, "chute", render=False)["stl"]))


def test_the_installed_frame_is_the_datum_in_machine_directions(chute):
    # README, Frame: the datum, the top outside corner of the chute wall at the forward wall's end, at the main edge, is the
    # origin; +X outward from the chute (machine +X), +Y toward the back of the chamber (machine +Y).
    d = chute.copy()   # the fixture turned it into the construction frame; turned forward again here, as model.scad's to_datum()
    v = d.vertices - DATUM_C
    d.vertices = np.column_stack([-v[:, 1], v[:, 0], v[:, 2]])
    assert np.allclose(d.bounds[1][[0, 2]], [0, 0], atol=1e-6)            # nothing outward of the wall's outer face or over the main edge
    assert solid_at(d, -1.0, -1.0, -0.2)                                  # the forward wall, chute-ward of the datum, toward the front door
    assert not solid_at(d, 0.2, -1.0, -0.2)                               # outward of the chute wall's outer face
    assert not solid_at(d, -1.0, 0.2, -0.2) and solid_at(d, -1.0, 0.2, -3.3)   # past the corner: the recess, its floor 3.1 down
    assert not solid_at(d, -1.0, -1.0, 0.2)                               # over the main edge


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


# The flat spring on the main mount's 45° rail, printed meshes in the pose used: it seats clear, cannot come off the jaw's face or
# lift off the rail, and the tube's crown stands clear between its ears. The set is uniform along X, so its mirror seats too; the
# ears and the tube's bay mirror onto themselves, so nothing that engages differs.
def test_the_spring_hangs_on_the_cleat_and_stands_on_the_shelf(built, tmp_path):
    # C (owner, 2026-12-09): the plate's pocket round the jaw's 45° cleat, its underside over the shelf, 0.2 slip on every face. It
    # slides on along X; the joint is the same along X, so the S turned end for end seats too, and the cleat is what engages.
    w, c = printed_wiper_of(built["stl"]), cartridge_of(bare(built))
    assert c.is_watertight and c.bounds[0][2] == pytest.approx(0, abs=1e-6)   # as installed, its plate on the bed
    assert seated_overlap(tmp_path, w, c, SPRING_SEATED) == pytest.approx(0, abs=0.01)
    assert seated_overlap(tmp_path, w, c, "translate([0, 1, 0]) " + SPRING_SEATED) > 0.5    # pulled off the face: the cleat holds it
    assert seated_overlap(tmp_path, w, c, "translate([0, 0, 0.5]) " + SPRING_SEATED) > 0.5  # lifted: the cleat's underside holds it
    assert seated_overlap(tmp_path, w, c, "translate([0, 0, -0.5]) " + SPRING_SEATED) > 0.5  # pushed down: the shelf and the cleat's bevel stop it
    assert seated_overlap(tmp_path, w, c, "translate([20, 0, 0]) " + SPRING_SEATED, mirror="[1, 0, 0]") == pytest.approx(0, abs=0.01)
    s = assembled(built["stl"])   # print x = installed Z + 9, print y = installed Y + 1.3, print z = 20 - installed X
    for z in (1.0, 19.0):   # an ear at each end round the M2 axis, the lean tube's
        assert solid_at(s, TUBE_Z + 9, TUBE_Y + 2.6 + 1.3, z) and not solid_at(s, TUBE_Z + 9, TUBE_Y + 1.3, z)
    assert not any(solid_at(s, TUBE_Z + dz + 9, TUBE_Y + 1.3, z) for z in (5.0, 10.0, 15.0) for dz in (2.1, 3.0))   # over the tube's crown: air


# The brush cartridge on the screw wall's two end rails (owner, 2026-12-04: B): a 45° rail on a shelf at the wall's foot beyond
# each of the cradle's walls, a hook block over each. Printed meshes, the pose used: it seats clear, cannot pull off the face or
# lift off the rails. The rails are uniform along X and the cradle centred on X 10, so its mirror about X 10 seats as cleanly;
# what engages then is the head's slot, which must lie under the tube, centred on X 10.
def test_the_brush_cartridge_seats_on_the_end_rails(built, tmp_path):
    wiper, brush = printed_wiper_of(built["stl"]), printed_brush_of(bare(built))
    assert seated_overlap(tmp_path, wiper, brush, "translate([0, 12, 0])") == pytest.approx(0, abs=0.01)
    assert seated_overlap(tmp_path, wiper, brush, "translate([0, 11, 0])") > 0.5   # pulled 1.0 off the wall's face
    for dx in (5, 12, 20, 30):   # slid on from the X 21.5 end: clear of both rails the whole way (owner, 2026-12-04: "cut the middle")
        assert seated_overlap(tmp_path, wiper, brush, f"translate([{dx}, 12, 0])") == pytest.approx(0, abs=0.01)
    assert seated_overlap(tmp_path, wiper, brush, "translate([0, 12, 0.5])") > 0.5   # lifted under the rails' lean
    assert seated_overlap(tmp_path, wiper, brush, "translate([20, 12, 0])", mirror="[1, 0, 0]") == pytest.approx(0, abs=0.01)
    seated = brush.copy(); seated.apply_translation([0, 12, 0])
    slot = seated.slice_plane([0, -30, 0], [0, 1, 0]).slice_plane([0, -29, 0], [0, -1, 0])
    inner = sorted(v for v in slot.vertices[:, 0] if 3 < v < 17)
    assert (inner[0] + inner[-1]) / 2 == pytest.approx(10.0, abs=0.01)   # the slot's walls centred on X 10, the tube's middle
    w = wiper_of(built["stl"])
    for x in (-5.0, 20.5):   # the wall whole at its ends, where the old dovetail's notches were (print x = Z + 9, y = Y + 1.3, z = 20 - X)
        assert solid_at(w, -10.0 + 9, -7.81 + 0.5 + 1.3, 20 - x)


# The breakaway fins under the two cartridges' hook lips (README, Supports): each is part of its cartridge's body on the plate,
# joined only through its ribs, and adds little. Between ribs the fin stands clear of the lip.
@pytest.mark.parametrize("printed, window, x, y_fin", [(printed_brush_of, (45, 75), 10.0, -21.86)])   # the spring on the cleat has no fin yet: its print stage is not opened
def test_each_cartridge_lip_has_one_breakaway_fin(built, printed, window, x, y_fin):
    with_fin, without = printed(built["stl"]), printed(bare(built))
    assert with_fin.is_watertight and len(with_fin.split()) == 1
    assert window[0] < with_fin.volume - without.volume < window[1]   # mm3 of fin
    cut = section(with_fin, 1.0)   # low down, between ribs: the fin is its own island beside the part
    islands = list(getattr(cut, "geoms", [cut]))
    fin = [g for g in islands if g.contains(Point(x, y_fin))]
    assert len(fin) == 1 and not any(g.intersects(fin[0]) for g in islands if g is not fin[0])
    assert not section(without, 1.0).contains(Point(x, y_fin))


def part_built(tmp_path, name):
    for f in ("model.scad", "ref_mount.stl", "ref_spring.stl", f"part-{name}.scad"):
        (tmp_path / f).write_bytes((HERE / f).read_bytes())
    paths = build_scad(tmp_path / f"part-{name}.scad", tmp_path, name, render=False, threemf=True)
    model = zipfile.ZipFile(paths["3mf"]).read("3D/3dmodel.model").decode()
    return dict(zip(re.findall(r'<object [^>]*name="([^"]+)"', model), split_bodies(paths["stl"])))


UNTILT = f"rotate([0, 45, 0]) translate([0, 0, {0.3 - LIFT / 2 ** 0.5:.4f}])"   # a tilted piece back as installed: LIFT / sqrt(2) less the 0.3 sink


# The 45° rail's gauge (README, The rail gauge): slices of the mount's rail and the cartridge's hook cut from the model itself, the
# hook and one rail tilted 45° on brimmed fins. The printed hook, turned back, seats on each printed rail with the model's
# clearance, cannot pull off the wall's face or lift under the lean, and slides. Uniform along the slide: its mirror is itself.
def test_the_rail_gauge_is_the_models_own_rail_and_hook(tmp_path):
    g = part_built(tmp_path, "gauge-dovetail")
    assert list(g) == ["hook-props", "hook-slice", "rail-props", "rail-slice-upright", "rail-slice-tilted"]
    assert all(b.is_watertight for b in g.values())
    hook, upright, leaning = g["hook-slice"], g["rail-slice-upright"], g["rail-slice-tilted"]
    assert upright.extents == pytest.approx([12.0, 13.6, 8.9], abs=0.05) and 740 < upright.volume < 800
    assert hook.bounds[1][2] == pytest.approx((12 + 6.9) / 2 ** 0.5 - 0.3, abs=0.05) and 750 < hook.volume < 800
    assert leaning.volume == pytest.approx(upright.volume, abs=2) and hook.bounds[0][2] == leaning.bounds[0][2] == 0
    for props, window, top in (("hook-props", (150, 220), 3.0), ("rail-props", (180, 280), 6.5)):   # mm3: two fins and a brim each
        assert window[0] < g[props].volume < window[1] and g[props].bounds[1][2] < top
    assert section(g["hook-props"], 0.3).buffer(-2.4).area > 0   # the brim, 5 wider than its fins all round
    for mate, on_upright in ((upright, f"translate([0, 0, {LIFT}]) {UNTILT} translate([-14, 0, 0])"), (leaning, "translate([20, 0, 0])")):
        assert seated_overlap(tmp_path, mate, hook, on_upright) == pytest.approx(0, abs=0.01)
    seat = f"{UNTILT} translate([-14, 0, 0])"
    assert seated_overlap(tmp_path, upright, hook, f"translate([0, -1, {LIFT}]) {seat}") > 0.5   # pulled 1.0 off the wall's face
    assert seated_overlap(tmp_path, upright, hook, f"translate([0, 0, {LIFT + 0.5}]) {seat}") > 0.5    # lifted under the rail's lean
    assert seated_overlap(tmp_path, upright, hook, f"translate([6, 0, {LIFT}]) {seat}") == pytest.approx(0, abs=0.01)   # slid along
    assert seated_overlap(tmp_path, g["hook-props"], hook, "translate([0, 0, 0])") == pytest.approx(0, abs=0.01)   # ribs touch, never weld
    assert seated_overlap(tmp_path, g["rail-props"], leaning, "translate([0, 0, 0])") == pytest.approx(0, abs=0.01)


# The brush cartridge's two print poses for the confidence plate (README, Supports): tilted 45° on four brimmed fins, and as
# installed over a brimmed block. Each is the cartridge as used, turned, and seats on the printed mount; its props are a body apart.
@pytest.mark.parametrize("name, part, props, place, lost", [
    ("brush-tilted", "brush-cartridge-tilted", "brush-tilted-props", f"translate([21.5, 0, {LIFT}]) rotate([0, 0, 180]) {UNTILT}", 3.0),
    ("brush-upright", "brush-cartridge-upright", "brush-upright-block", "translate([0, 0, 0])", 0.1)])
def test_each_brush_print_pose_is_the_cartridge_turned_on_props_of_its_own(built, tmp_path, name, part, props, place, lost):
    g = part_built(tmp_path, name)
    assert list(g) == sorted([part, props], key=[props, part].index if name == "brush-tilted" else [part, props].index)
    brush, wiper = g[part], printed_wiper_of(built["stl"])
    assert brush.is_watertight and g[props].is_watertight and brush.bounds[0][2] == pytest.approx(0, abs=1e-6)
    as_used = trimesh.load(built["stl"].with_name(BRUSH_INSTALLED))
    assert 0 <= as_used.volume - brush.volume < lost   # the tilted one loses its bed edge's 0.6 flat, nothing else
    assert seated_overlap(tmp_path, wiper, brush, place) == pytest.approx(0, abs=0.01)
    assert seated_overlap(tmp_path, wiper, brush, "translate([0, 0, 0.5]) " + place) > 0.5   # lifted under the rail's lean
    assert seated_overlap(tmp_path, g[props], brush, "translate([0, 0, 0])") == pytest.approx(0, abs=0.01)
    assert section(g[props], 0.3).buffer(-2.4).area > 0 and g[props].volume < 1100


def test_the_mount_prints_alone_as_on_the_main_plate(built, tmp_path):
    g = part_built(tmp_path, "mount")
    assert list(g) == ["nozzle-wiper"] and g["nozzle-wiper"].volume == pytest.approx(printed_wiper_of(built["stl"]).volume, abs=0.5)


def test_the_spring_prints_alone_on_its_back(built, tmp_path):
    for f in ("model.scad", "ref_mount.stl", "ref_spring.stl", "part-spring.scad"):
        (tmp_path / f).write_bytes((HERE / f).read_bytes())
    paths = build_scad(tmp_path / "part-spring.scad", tmp_path, "spring", render=False, threemf=True)
    bodies = trimesh.load(paths["stl"]).split()
    assert len(bodies) == 1 and bodies[0].is_watertight and bodies[0].bounds[0][2] == pytest.approx(0, abs=1e-6)
    assert bodies[0].volume == pytest.approx(cartridge_of(built["stl"]).volume, rel=1e-4)   # the same part as on the main plate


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


# The flat spring turned round (spring_style): the S on the block's far side, a gap behind it toward the jaw. "lean": ears lean
# back in to the tube at the README Spec's Y 5.5, over the notched jaw; "up": the ears in the S's slab, the tube over it at
# Y 11.5. Each seats clear and holds as "jaw" does.
@pytest.mark.parametrize("style, tube_y", [("lean", 5.5), ("up", 11.5)])
def test_the_turned_springs_seat_clear_with_a_gap_behind(tmp_path, style, tube_y):
    cart = f'spring_a("{style}", {tube_y})'
    assert overlap(tmp_path, f'intersection() {{ wiper("rail"); {cart}; }}') == pytest.approx(0, abs=0.01)
    assert overlap(tmp_path, f'intersection() {{ wiper("rail"); translate([0, 1, 0]) {cart}; }}') > 0.5   # pulled off the face
    assert overlap(tmp_path, f'intersection() {{ wiper("rail"); translate([0, 0, 0.5]) {cart}; }}') > 0.5   # lifted under the ridge
    assert overlap(tmp_path, f'intersection() {{ {cart}; translate([3.01, 4.5, 5.05]) cube([13.98, 10, 5]); }}') == pytest.approx(0, abs=0.01)   # the crown's clear
    assert overlap(tmp_path, f'intersection() {{ {cart}; translate([0, 4.2, -8.3]) cube([20, 5.2, {TUBE_Z - EAR_R + 8.3}]); }}') == pytest.approx(0, abs=0.01)   # the gap behind the S, up to the ears' undersides
    for x in (1.0, 19.0):   # an ear at each end, the M2 hole on the tube's axis (TUBE_Z)
        assert overlap(tmp_path, f'intersection() {{ {cart}; translate([{x - 0.1}, {tube_y - 0.5}, {TUBE_Z - 0.5}]) cube([0.2, 1, 1]); }}') == pytest.approx(0, abs=1e-3)
        assert overlap(tmp_path, f'intersection() {{ {cart}; translate([{x - 0.1}, {tube_y - 1.9}, {TUBE_Z - 0.1}]) cube([0.2, 0.2, 0.2]); }}') > 0.007


# README, Spec, in the datum frame: the crown at X -9.5 (machine X149.7), 1.7 over the main edge, the part resting in the
# recess; invariant (owner, 2026-12-06). Along the lip it spans Y 5.2 to 13.2 (machine Y372 to 380), the wipe lines 2 each way.
def test_the_tube_crown_sits_where_the_stock_blade_crest_stood(tmp_path):
    tube = "to_datum() tube_standin()"
    slab = lambda x0, x1, z0, z1: f"translate([{x0}, 5.2, {z0}]) cube([{x1 - x0}, 8, {z1 - z0}])"
    assert overlap(tmp_path, f"intersection() {{ {tube}; {slab(-9.6, -9.4, 1.6, 1.7)}; }}") > 0.01   # the crown reaches Z 1.7 at X -9.5
    assert overlap(tmp_path, f"intersection() {{ {tube}; {slab(-12, -7, 1.7, 2.0)}; }}") == pytest.approx(0, abs=1e-6)   # and no higher
    for x0, x1 in ((-12.0, -11.52), (-7.48, -7.0)):   # 4.0 across, centred on X -9.5
        assert overlap(tmp_path, f"intersection() {{ {tube}; {slab(x0, x1, -3, 2)}; }}") == pytest.approx(0, abs=1e-6)


# The lean tube over the front jaw: the notch lets the tube and both ears drop the pencil travel (2.5) with the mount untouched,
# at both lean settings. Only the part over Z -1 moves with the crown; the S's lower bars and block stay.
@pytest.mark.parametrize("tube_y", [5.5])
def test_the_lean_tube_and_ears_drop_clear_of_the_notched_jaw(tmp_path, tube_y):
    top = f'intersection() {{ spring_a("lean", {tube_y}); translate([-1, -5, -1]) cube([22, 20, 20]); }}'
    assert overlap(tmp_path, f'intersection() {{ wiper("rail"); translate([0, 0, -2.4]) {top}; }}') == pytest.approx(0, abs=0.01)
    assert overlap(tmp_path, f'intersection() {{ wiper("rail"); translate([0, 0, -2.4]) tube_standin({tube_y}); }}') == pytest.approx(0, abs=0.01)
