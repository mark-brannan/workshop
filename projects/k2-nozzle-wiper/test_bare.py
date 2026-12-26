"""part-bare.scad: the two plates and the deck, 2.0 thick, clear of the tube at the Spec."""
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest
import trimesh
from functools import reduce

HERE = Path(__file__).parent
pytestmark = pytest.mark.skipif(shutil.which("openscad") is None, reason="no openscad on this box")


@pytest.fixture(scope="module")
def bare(tmp_path_factory):
    return _build(tmp_path_factory, "spring=false", "brush=false")


@pytest.fixture(scope="module")
def sprung(tmp_path_factory):
    return _build(tmp_path_factory, 'piece="spring"', 'spring_joint="cleat"')   # the S on the 2026-12-13 cleat, kept as an option


def _build(tmp_path_factory, *defines):
    out = tmp_path_factory.mktemp("bare") / "bare.stl"
    defs = [a for d in defines for a in ("-D", d)]
    subprocess.run(["openscad", "-q", "--backend=manifold", *defs, "-o", str(out), str(HERE / "part-bare.scad")], check=True)
    return trimesh.load(out)


def test_one_closed_body_with_the_deck_at_the_main_edge(bare):
    assert bare.is_watertight and len(bare.split()) == 1
    (x0, y0, z0), (x1, y1, z1) = bare.bounds
    assert (round(x0, 2), round(x1, 2)) == (-6.0, 2.0)
    assert (round(y0, 2), round(y1, 2)) == (0.0, 20.0)
    assert round(z1, 2) == 0.0           # the deck's top, level with the main edge
    assert 1000 < bare.volume < 1300


def test_nothing_within_a_line_of_the_spec_tube(bare):
    tube_edge = -9.5 + 2.0               # the tube's near edge at the Spec's crown
    assert bare.bounds[0][0] - tube_edge > 0.45


def test_two_screw_pills_through_the_outer_plate(bare):
    s = bare.section(plane_origin=[1.0, 0, 0], plane_normal=[1, 0, 0])
    assert len(s.discrete) == 3          # the plate's outline and two pills


def test_a_round_head_has_a_flat_seat_round_its_slot(bare):
    s = bare.section(plane_origin=[1.99, 0, 0], plane_normal=[1, 0, 0])
    pills = sorted(s.discrete, key=lambda d: (d[:, 1].max() - d[:, 1].min()))[:2]
    assert all(round(d[:, 1].max() - d[:, 1].min(), 1) == 3.8 for d in pills)   # the slot is as narrow at the face as inside


def test_s_spring_holds_the_tube_at_the_spec_between_its_ears(sprung):
    assert sprung.is_watertight and len(sprung.split()) == 1
    (x0, y0, z0), (x1, y1, z1) = sprung.bounds
    assert (round(y0, 2), round(y1, 2)) == (0.2, 20.2)
    assert round(z1, 2) == round(1.7 - 2.0 + 6.7 / 2, 2)  # ear tops over the crown
    ears = sprung.slice_plane([0, 0, -0.3], [0, 0, 1])
    assert round(ears.bounds[0][0], 2) == -11.5          # the ears, trimmed flat on the S's front
    bay = sprung.slice_plane([-7.5, 0, 0], [-1, 0, 0]).slice_plane([0, 2.3, 0], [0, 1, 0]).slice_plane([0, 18.1, 0], [0, -1, 0])
    assert bay.bounds[1][2] < -0.3 - 2.0 - 1.0           # nothing in the bay under a 1.0 drop of the tube


@pytest.fixture(scope="module")
def mount(tmp_path_factory):
    return _build(tmp_path_factory, 'piece="mount"')


@pytest.fixture(scope="module")
def dt_mount(mount):   # option A, the S on its flared tail: the default again (owner, 2026-12-22)
    return mount


@pytest.fixture(scope="module")
def cl_mount(tmp_path_factory):   # the S's cleat and shelf
    return _build(tmp_path_factory, 'piece="mount"', 'spring_joint="cleat"')


@pytest.fixture(scope="module")
def dt_sprung(tmp_path_factory):
    return _build(tmp_path_factory, 'piece="spring"')


BASE_TOP = 1.7 - 2.0 - 6.7 / 2 - 2 * (1.8 + 2.5)    # -12.25: the S's base and the L's foot, from here down 9.31


def test_option_a_mount_is_one_closed_body_with_its_tail_2_past_the_foot(dt_mount):
    assert dt_mount.is_watertight and len(dt_mount.split()) == 1
    (x0, _, z0), _ = dt_mount.bounds
    assert (round(x0, 2), round(z0, 2)) == (-9.5, -21.56)   # the tail's tip; the S's foot, now the lowest (the brush shelf gone)


def _z_span(mesh, x):
    s = mesh.section(plane_origin=[x, 0, 0], plane_normal=[1, 0, 0])
    return s.bounds[1][2] - s.bounds[0][2]


def test_the_tail_flares_so_the_s_cannot_pull_off_chute_ward(dt_mount):
    assert round(_z_span(dt_mount, -7.55), 1) == 3.1     # the neck, at the foot's end face
    assert round(_z_span(dt_mount, -9.45), 1) == 5.3     # the tip


def test_option_a_s_is_flat_front_and_back(dt_sprung):
    assert round(dt_sprung.bounds[1][0], 2) == -7.5       # limbs, base and trimmed ears all end on X -7.5, the clamp face
    assert round(dt_sprung.bounds[0][0], 2) == -11.5      # and on X -11.5, the bed face
    base = dt_sprung.slice_plane([0, 0, BASE_TOP - 0.1], [0, 0, -1])
    assert round(base.bounds[0][0], 2) == -11.5        # nothing chute-ward of the base


@pytest.mark.parametrize("move, engaged", [
    ("", False),                          # seated: the back face in contact, clear on flanks and tip
    ("translate([0.05, 0, 0])", True),    # toward the plate: the full-contact face takes it at once
    ("translate([-0.5, 0, 0])", True),    # the wipe's pull chute-ward: the flare catches (0.4 of play)
    ("translate([0, 0, 0.5])", True),     # lifted: the upper flank
    ("translate([0, 0, -0.5])", True),    # the nozzle's push down: the lower flank
    ("translate([0, 25, 0])", False),     # slid off along Y, its one way off
])
def test_option_a_s_rides_the_dovetail(tmp_path, dt_mount, dt_sprung, move, engaged):
    from shop.testing import seated_overlap
    assert (seated_overlap(tmp_path, dt_mount, dt_sprung, move) > 0.001) == engaged


@pytest.fixture(scope="module")
def holder(tmp_path_factory):
    return _build(tmp_path_factory, 'piece="brush"')


@pytest.fixture(scope="module")
def brush(tmp_path_factory):
    return _build(tmp_path_factory, 'piece="brush_standin"')


def test_the_brush_holder_is_one_closed_body_off_the_screw_plate(holder):
    assert holder.is_watertight and len(holder.split()) == 1
    (x0, y0, _), (x1, y1, _) = holder.bounds
    assert (round(x0, 2), round(x1, 2)) == (2.0, 27.0)   # on the plate's outer face; the cradle 25 from it
    assert (round(y0, 2), round(y1, 2)) == (0.0, 20.0)   # the block over the head's near end, the mount's length
    assert 2900 < holder.volume < 3400


def test_the_bristle_walls_slope_down_to_a_lip_that_runs_the_whole_length(holder):
    """Owner, 2026-12-22: "Half (or less) of the top that covers bristles", but "keep more of the lower level that has the lip"."""
    def height(x):   # each wall's top at x, over the head's shoulder
        loops = holder.section(plane_origin=[x, 0, 0], plane_normal=[1, 0, 0]).discrete
        return [max(z for d in loops for y, z in d[:, 1:] if (y < 10) == left) for left in (True, False)]
    for x, top in ((8.5, 1.1), (13.0, -2.9), (18.5, -7.8), (26.5, -7.8)):
        assert all(abs(h - top) < 0.05 for h in height(x)), x


def test_the_brush_head_stands_off_the_plate_with_its_tips_2_over_the_crown(brush):
    (x0, _, _), (_, _, z1) = brush.bounds
    assert round(x0, 2) == 5.05                           # just past the upper cleat, which runs under the bristles uncut
    assert round(z1 - 1.7, 2) == 2.0                      # over the tube's crown at the Spec: clear of the hotend body


@pytest.mark.parametrize("move, engaged", [
    ("", False),                         # seated: on its floor and the rail's top, clear on every other face
    ("translate([0, 0, -0.3])", True),   # down: the floor
    ("translate([0, 0.2, 0])", True),    # across: a cradle wall (0.1 a side)
    ("translate([-0.1, 0, 0])", True),   # toward the plate: the stop, before the screws' heads
    ("translate([0, 0, 0.6])", True),    # lifted: the lips' chamfers
    ("translate([0, 0, 0.6]) translate([0, 0, 50])", False),   # out the top, clear (control)
])
def test_the_brush_head_sits_in_its_cradle(tmp_path, holder, brush, move, engaged):
    from shop.testing import seated_overlap
    assert (seated_overlap(tmp_path, holder, brush, move) > 0.001) == engaged


def _roll(deg):   # clockwise seen from the front, about the upper cleat's outer top edge
    return f"translate([5, 0, -1.1]) rotate([0, {deg}, 0]) translate([-5, 0, 1.1])"


def test_the_low_cleat_pushes_the_foot_off_the_plate(mount, holder):
    """Owner, 2026-12-22: "flip the lower cleat". Rolling clockwise swings the foot toward the plate; the lean must meet that."""
    from shapely import affinity
    foot = [_xz(m, 2.0) for m in (mount, holder)]
    from shapely.geometry import box
    rail, lip = foot[0].intersection(box(2.2, -19.25, 13, -15)), foot[1].intersection(box(6.5, -19.25, 13, -17.3))
    assert rail.intersection(affinity.translate(lip, 0.05, 0)).area == 0
    assert rail.intersection(affinity.translate(lip, -0.3, 0)).area > 0.1    # toward the plate: the lip meets the rail
    assert rail.intersection(affinity.translate(lip, 0, 0.3)).area > 0.1     # lifted: under the lean


@pytest.mark.parametrize("move, engaged", [
    ("", False),                         # seated: touching on every face, overlapping on none
    ("translate([0.5, 0, 0])", True),    # the wipe's pull off the plate: the tongue on the bevel
    ("translate([-0.5, 0, 0])", True),   # toward the plate: its face
    ("translate([0, 0, -0.5])", True),   # the nozzle's push down: the bevel
    ("translate([0.4, 0, -0.4])", True), # rolled out and down: the bevel
    ("translate([1, 0, 1])", False),     # up and out along both leans: its way on and off
    ("translate([-1, 0, 1])", True),     # up and toward the plate: its face
    (_roll(2), True),                    # rolled clockwise from the front, about the upper cleat
    ("translate([0, 25, 0])", False),    # slid off along Y
])
def test_the_brush_holder_hangs_on_the_cleat(tmp_path, mount, holder, move, engaged):
    from shop.testing import seated_overlap
    assert (seated_overlap(tmp_path, mount, holder, move) > 0.001) == engaged


def test_the_screw_plate_turns_out_under_the_cradle_level_with_the_chute_side(mount, holder):
    assert round(mount.bounds[0][2], 2) == -21.56                       # one bottom plane, both sides
    shelf = mount.section(plane_origin=[11, 10, 0], plane_normal=[1, 0, 0]).bounds   # 9 out from the face, past the rail
    band = holder.section(plane_origin=[11, 2, 0], plane_normal=[1, 0, 0]).bounds    # the hook band over it
    assert round(shelf[1][2], 2) == round(band[0][2], 2)                # the shelf's top on the band's underside


def test_the_holder_hangs_on_two_cleats_top_and_bottom(mount):
    """Owner, 2026-12-12: "It should have two". The 45° strip at the top and the 2026-12-07 rail at the foot."""
    rail = mount.section(plane_origin=[8, 10, 0], plane_normal=[1, 0, 0]).bounds      # through the rail, 6 out
    assert round(rail[1][2], 2) == -17.3                                # its top: the head's underside
    strips = mount.section(plane_origin=[3.9, 2, 0], plane_normal=[1, 0, 0]).discrete   # 1.9 out: the top strip, and the shelf and rail
    top = max(strips, key=lambda d: d[:, 2].max())
    assert round(top[:, 2].min(), 2) == -5.8 and len(strips) == 2       # the strip near the deck, in one piece, and the rail at the foot


@pytest.mark.parametrize("move, engaged", [
    ("translate([0, 0, 0.5])", True),    # the head pushed up at the foot: the lip under the rail's lean
    ("translate([2, 0, 0])", True),      # pulled straight out
])
def test_the_hook_band_catches_the_rail(tmp_path, mount, holder, move, engaged):
    from shop.testing import seated_overlap
    assert (seated_overlap(tmp_path, mount, holder, move) > 0.001) == engaged


def _xz(m, y):
    """The mesh's section at one Y, as (X, Z) polygons."""
    from shapely.geometry import Polygon
    return reduce(lambda p, q: p.symmetric_difference(q),
                  [Polygon(d[:, [0, 2]]) for d in m.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0]).discrete])


def _yz(m, x):
    """The mesh's section at one X, as (Y, Z) polygons."""
    from shapely.geometry import Polygon
    loops = m.section(plane_origin=[x, 0, 0], plane_normal=[1, 0, 0]).discrete
    out = reduce(lambda p, q: p.symmetric_difference(q), [Polygon(d[:, [1, 2]]) for d in loops])
    assert out.area > 1      # an empty section would pass every "nothing in the way" test below
    return out


@pytest.mark.parametrize("t", [0, 0.2, 0.5, 1, 1.7, 3, 6])
def test_the_holder_goes_on_diagonally_past_the_screws_heads(tmp_path, heads, mount, holder, t):
    """Heads standing 1.65 proud stop it sliding on from the side; down and in along both 45° leans it clears them."""
    from shop.testing import seated_overlap
    for part in (heads, mount):
        assert seated_overlap(tmp_path, part, holder, f"translate([{t}, 0, {t}])") < 0.001


def test_the_heads_stop_the_holder_sliding_on_from_the_side(tmp_path, heads, holder):
    from shop.testing import seated_overlap
    assert seated_overlap(tmp_path, heads, holder, "translate([0, 3, 0])") > 1


@pytest.fixture(scope="module")
def heads(tmp_path_factory):
    return _build(tmp_path_factory, "screw_heads=true")


def test_the_round_heads_clear_the_holder_and_the_brush(tmp_path, heads, holder, brush):   # not the upper cleat: owner, 2026-12-22, "IGNORE the screw heads where ever the cleat bottom would collide"
    from shop.testing import seated_overlap
    assert round(heads.bounds[0][0], 2) == 2.0 and round(heads.bounds[1][0], 2) == 3.65
    for part in (holder, brush):
        assert seated_overlap(tmp_path, part, heads, "") < 0.001


@pytest.mark.parametrize("y", [0.1, 5.2, 10, 15.2, 19.9])
def test_the_upper_cleat_is_one_uncut_parallelogram_and_its_slot_the_same(mount, holder, y):
    """Owner, 2026-12-22: "parallel faces on top and bottom", "A FUCKING SHARP EDGE ON THE BOTTOM WITH NO RIGHT ANGLE", "TIGHT FIT"."""
    from shapely.geometry import Polygon, box
    want = Polygon([(2, -7.7), (5, -4.7), (5, -1.7), (2, -4.7)])
    assert _xz(mount, y).intersection(box(2.001, -10, 9, 3)).symmetric_difference(want).area < 0.02
    if y in (0.1, 19.9):                                                 # clear of the bristles' way
        assert box(2, -7.9, 5.2, -1.5).difference(_xz(holder, y)).symmetric_difference(want).area < 0.02


def test_the_head_clears_the_mount(tmp_path, mount, brush):
    from shop.testing import seated_overlap
    assert seated_overlap(tmp_path, mount, brush, "") < 0.001


@pytest.fixture(scope="module")
def print_plate(tmp_path_factory):
    """(parts, props): the plate as shop build exports it, the parts and their brims and fins as separate objects."""
    d = tmp_path_factory.mktemp("bare")
    halves = []
    for v in ("off", "only"):
        out = d / f"print-{v}.stl"
        subprocess.run(["openscad", "-q", "--backend=manifold", "-D", f'breakaway_fins="{v}"', "-o", str(out),
                        str(HERE / "part-bare-print.scad")], check=True)
        halves.append(sorted(trimesh.load(out).split(), key=lambda b: b.bounds[0][0]))   # left to right: the S, the mount, the holder
    return halves


def test_the_print_poses_are_the_parts_turned_each_on_the_bed(print_plate, mount, holder, dt_sprung):
    (s, m, h), _ = print_plate
    assert round(s.volume, 1) == round(dt_sprung.volume, 1) and round(s.bounds[0][2], 2) == 0          # the S, on its front
    assert round(m.volume, 1) == round(mount.volume, 1)                                                # turns only, nothing lost
    hook_fin = 0.45 * (31.04 - 29.12) * (5.9 + 5.9)                                                               # the in-part fin under the hook's edge (owner, 2026-12-12)
    assert 0 < holder.volume + hook_fin - h.volume < 0.6 * 0.3 / 2 * 20 + 0.1                          # but the 0.3 sunk under the bed edge
    assert round(m.bounds[0][2], 2) == 0 and round(m.bounds[1][2], 2) == 20.0                          # the mount on its end, 20 tall
    assert round(h.bounds[0][2], 2) == 0 and 31 < h.bounds[1][2] < 32.5                                # the holder turned 45°, 32 tall
    assert h.bounds[0][0] - m.bounds[1][0] > 35                                                        # apart by more than the taller


def test_the_s_prints_with_its_socket_open_upward(print_plate):
    """Owner, 2026-12-23: the dovetail "facing up on the print"; the socket's roof no longer bridges over the bed."""
    s = print_plate[0][0]
    from shapely.geometry import Polygon
    area = lambda z: reduce(lambda p, q: p.symmetric_difference(q),
                            [Polygon(d[:, :2]) for d in s.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1]).discrete]).area
    assert round(s.bounds[1][2], 2) == 4.0
    assert area(0.1) > area(3.9) + 50                     # whole at the bed, the socket's mouth at the top
    down = (s.face_normals[:, 2] < -0.75) & (s.triangles_center[:, 2] > 0.01)
    assert s.area_faces[down].sum() < 8                   # only the round roofs of the two M2 holes, 6.4; the socket's roof was 114


def test_the_tube_holder_alone_prints_as_on_the_bare_plate(tmp_path, print_plate):
    out = tmp_path / "s.stl"
    subprocess.run(["openscad", "-q", "--backend=manifold", "-D", 'breakaway_fins="off"', "-o", str(out), str(HERE / "part-s-print.scad")], check=True)
    alone, s = trimesh.load(out), print_plate[0][0]
    assert len(alone.split()) == 1 and np.allclose(alone.bounds, s.bounds) and round(alone.volume, 2) == round(s.volume, 2)


def test_the_holder_stands_on_its_fins_over_one_sheet(tmp_path, print_plate):
    from shop.testing import seated_overlap
    (_, _, h), props = print_plate
    fins = max(props, key=lambda b: b.bounds[0][0])
    assert len(props) == 3                                                            # the S's brim, the mount's and one fins object, nothing on the bed for the hook
    assert 15.5 < fins.bounds[1][2] < 15.8                                            # the tallest fin's ribs reach the flat over the low rail's way, 15.68; none climbs to the hook
    com = h.center_mass[0]
    foot = h.section(plane_origin=[0, 0, 0.1], plane_normal=[0, 0, 1]).bounds
    assert fins.bounds[0][0] < foot[0][0] - 4 and fins.bounds[1][0] > com + 5                           # props both sides, past the centre of mass
    area = lambda z: max(p.area for p in fins.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1]).to_planar()[0].polygons_closed)   # the outer loop
    assert area(0.5) < area(0.3) / 3   # a two-layer sheet, fins above
    assert seated_overlap(tmp_path, h, fins, "") < 0.05                                                          # touching at ribs, never welded


def test_the_mount_stands_in_its_own_brim_fused_to_it(print_plate):
    (_, p, _), props = print_plate
    b = sorted(props, key=lambda q: q.bounds[0][0])[1]
    assert round(b.bounds[1][2], 2) == 0.4                                                             # two layers
    foot = p.section(plane_origin=[0, 0, 0.1], plane_normal=[0, 0, 1]).bounds
    assert (b.bounds[0][:2] < foot[0][:2] - 5.9).all() and (b.bounds[1][:2] > foot[1][:2] + 5.9).all()   # 6 out from the foot
    for z, lap in ((0.1, 0.4), (0.3, 0.1)):   # layer 1 overlaps by twice Orca's elephant-foot 0.15 more, so both print 0.1 in
        flat = np.eye(4)
        flat[2, 3] = -z
        bs, ps = (reduce(lambda a, q: a.symmetric_difference(q),
                         m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1]).to_planar(to_2D=flat)[0].polygons_closed)
                  for m in (b, p))
        ring = bs.intersection(ps)
        assert ring.area > 0 and abs(ring.buffer(-lap / 2 + 0.02).area) > 0
        assert ring.buffer(-lap / 2 - 0.02).area < 0.05 * ring.area


def test_the_mounts_end_on_the_bed_is_its_whole_profile(print_plate, mount):
    m = print_plate[0][1]
    foot = m.section(plane_origin=[0, 0, 0.1], plane_normal=[0, 0, 1])
    profile = mount.section(plane_origin=[0, 0.1, 0], plane_normal=[0, 1, 0])
    assert abs(foot.to_planar()[0].area - profile.to_planar()[0].area) < 1.0   # every layer is the profile: nothing starts in mid-air


def test_the_hook_head_stands_on_one_line_fin_inside_the_holder(print_plate):
    """Owner, 2026-12-12: a fin one line thick from the groove's floor to a layer under the head's flat (Z 27.70)."""
    (_, _, h), _ = print_plate
    for y in (3.0, 17.0):
        cut = h.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0]).to_2D(to_2D=[[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1]])[0]
        from shapely.geometry import LineString
        across = LineString([(66.6, 26.5), (70.4, 26.5)])          # across the notch floor, mid-height
        hits = [p for p in cut.polygons_full if p.intersects(across)]
        inside = sum(p.intersection(across).length for p in hits)
        assert 0.4 < inside < 0.5                                   # the fin's one line, and nothing else in the notch
        gap = LineString([(67.93, 27.52), (67.93, 27.69)])             # the layer between its top and the head
        assert not any(p.intersects(gap) for p in cut.polygons_full)


def test_the_s_is_one_closed_body_where_option_a_put_it(sprung, dt_sprung):
    assert sprung.is_watertight and len(sprung.split()) == 1
    assert np.allclose(sprung.bounds[0][:2], dt_sprung.bounds[0][:2])   # the S's front face and its Y run, as option A's
    assert np.allclose(sprung.bounds[1][1:], dt_sprung.bounds[1][1:])   # its ears' tops the same: the tube where it was


@pytest.mark.parametrize("move, engaged", [
    ("", False),                          # seated: slip on every face of the cleat and over the shelf
    ("translate([-0.5, 0, 0])", True),    # the wipe's pull chute-ward: the cleat's bevel catches
    ("translate([0, 0, -0.5])", True),    # the nozzle's push down: the shelf takes it
    ("translate([0.5, 0, 0])", True),     # toward the plate
    ("translate([0, 25, 0])", False),     # slid off along Y; it also leaves up and chute-ward at 45°
])
def test_the_s_hangs_on_its_cleat_and_shelf(tmp_path, cl_mount, sprung, move, engaged):
    from shop.testing import seated_overlap
    assert (seated_overlap(tmp_path, cl_mount, sprung, move) > 0.001) == engaged


def test_the_holders_face_is_flat_on_the_plate_but_for_two_small_recesses(holder):
    """Owner, 2026-12-22: "FLATTEN The front face"; "only a very very small rounded recess for the screw heads"."""
    from shapely.geometry import Point, box
    from shapely.ops import unary_union
    face = box(0.9, -18.3, 19.1, -9.05)                                  # below the upper cleat's pocket and its fillet, inside the rounded corners
    recess = unary_union([Point(y, -9.2).buffer(5.7 / 2 + 0.25) for y in (5.2, 15.2)])
    cut = face.difference(_yz(holder, 2.06))
    assert cut.difference(recess).area < 0.01                            # nothing else is cut
    assert cut.area > 10                                                 # and the recesses are there
    assert _yz(holder, 3.95).intersection(face).area > 0.999 * face.area   # none deeper than the head and its slip


def test_the_brush_side_is_stout_where_it_takes_the_pull(mount, holder):
    from shapely.geometry import LineString, Polygon

    def xz(m, line):   # the length of a line, in (X, Z) at Y 2, that lies in the part
        loops = m.section(plane_origin=[0, 2.0, 0], plane_normal=[0, 1, 0]).discrete
        return reduce(lambda p, q: p.symmetric_difference(q), [Polygon(d[:, [0, 2]]) for d in loops]).intersection(LineString(line))
    wall = xz(holder, [(5.0, -2.5), (12, -2.5)])                 # in front of the cleat: was 1.2
    roof = xz(holder, [(4.9, -3), (4.9, 2)])                    # over the cleat's outer edge
    root = xz(mount, [(2.1, -8.5), (2.1, -2.5)])                  # the mount's cleat where it leaves the plate
    assert wall.length > 3.1 and roof.length > 2.8 and root.length > 2.9
