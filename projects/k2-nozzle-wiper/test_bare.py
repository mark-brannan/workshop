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
    return _build(tmp_path_factory, 'piece="spring"')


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


def test_the_slots_are_countersunk_so_an_m3_head_sits_flush(bare):
    s = bare.section(plane_origin=[1.99, 0, 0], plane_normal=[1, 0, 0])
    pills = sorted(s.discrete, key=lambda d: (d[:, 1].max() - d[:, 1].min()))[:2]
    assert all(d[:, 1].max() - d[:, 1].min() >= 6.0 for d in pills)   # an M3 countersunk head, 6.0, fits in at the face


def test_s_spring_holds_the_tube_at_the_spec_between_its_ears(sprung):
    assert sprung.is_watertight and len(sprung.split()) == 1
    (x0, y0, z0), (x1, y1, z1) = sprung.bounds
    assert (round(y0, 2), round(y1, 2)) == (0.2, 20.2)
    assert round(z1, 2) == round(1.7 - 2.0 + 6.7 / 2, 2)  # ear tops over the crown
    ears = sprung.slice_plane([0, 0, -0.3], [0, 0, 1])
    assert round(ears.bounds[0][0], 2) == round(-9.5 - 6.7 / 2, 2)   # the ears, centred on the tube's axis
    bay = sprung.slice_plane([-7.5, 0, 0], [-1, 0, 0]).slice_plane([0, 2.3, 0], [0, 1, 0]).slice_plane([0, 18.1, 0], [0, -1, 0])
    assert bay.bounds[1][2] < -0.3 - 2.0 - 1.0           # nothing in the bay under a 1.0 drop of the tube


@pytest.fixture(scope="module")
def mount(tmp_path_factory):
    return _build(tmp_path_factory, 'piece="mount"')


@pytest.fixture(scope="module")
def dt_mount(tmp_path_factory):   # option A, the S on its flared tail, kept as spring_joint="dovetail"
    return _build(tmp_path_factory, 'piece="mount"', 'spring_joint="dovetail"')


@pytest.fixture(scope="module")
def dt_sprung(tmp_path_factory):
    return _build(tmp_path_factory, 'piece="spring"', 'spring_joint="dovetail"')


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


def test_option_a_s_stands_wholly_on_its_back_plane(dt_sprung):
    assert round(dt_sprung.bounds[1][0], 2) == -7.5       # limbs, base and trimmed ears all end on X -7.5: it prints flat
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
    assert (round(x0, 2), round(x1, 2)) == (2.2, 32.0)   # 0.2 off the plate's outer face; the cradle 30 from it
    assert (round(y0, 2), round(y1, 2)) == (0.0, 20.0)   # the block over the head's near end, the mount's length
    assert 3000 < holder.volume < 4500


def test_the_brush_head_touches_the_screw_plate_with_its_tips_2_over_the_crown(brush):
    (x0, _, _), (_, _, z1) = brush.bounds
    assert round(x0, 2) == 2.0                            # the plate's outer face; the M3 heads flush in their countersinks
    assert round(z1 - 1.7, 2) == 2.0                      # over the tube's crown at the Spec: clear of the hotend body


@pytest.mark.parametrize("move, engaged", [
    ("", False),                         # seated: on its floor and the rail's top, clear on every other face
    ("translate([0, 0, -0.3])", True),   # down: the floor
    ("translate([0, 0.2, 0])", True),    # across: a cradle wall (0.1 a side)
    ("translate([0, 0, 0.6])", True),    # lifted: the lips' chamfers
    ("translate([0, 0, 0.6]) translate([0, 0, 50])", False),   # out the top, clear (control)
])
def test_the_brush_head_sits_in_its_cradle(tmp_path, holder, brush, move, engaged):
    from shop.testing import seated_overlap
    assert (seated_overlap(tmp_path, holder, brush, move) > 0.001) == engaged


@pytest.mark.parametrize("move, engaged", [
    ("", False),                         # seated: clear on every face
    ("translate([0.5, 0, 0])", True),    # the wipe's pull off the plate: the tongue on the bevel
    ("translate([-0.5, 0, 0])", True),   # toward the plate: its face
    ("translate([0, 0, -0.5])", True),   # the nozzle's push down: the bevel
    ("translate([0.4, 0, -0.4])", True), # rolled out and down: the bevel
    ("translate([3, 0, 3])", False),     # up and out along the bevel, its way off
    ("translate([0, 25, 0])", False),    # slid off along Y
])
def test_the_brush_holder_hangs_on_the_cleat(tmp_path, mount, holder, move, engaged):
    from shop.testing import seated_overlap
    assert (seated_overlap(tmp_path, mount, holder, move) > 0.001) == engaged


def test_the_screw_plate_turns_out_under_the_cradle_level_with_the_chute_side(mount, holder):
    assert round(mount.bounds[0][2], 2) == -21.56                       # one bottom plane, both sides
    shelf = mount.section(plane_origin=[11, 10, 0], plane_normal=[1, 0, 0]).bounds   # 9 out from the face, past the rail
    band = holder.section(plane_origin=[11, 2, 0], plane_normal=[1, 0, 0]).bounds    # the hook band over it
    assert round(shelf[1][2], 2) == round(band[0][2] - 0.2, 2)          # the shelf's top 0.2 under the band


def test_the_holder_hangs_on_two_cleats_top_and_bottom(mount):
    """Owner, 2026-12-12: "It should have two". The 45° strip at the top and the 2026-12-07 rail at the foot."""
    rail = mount.section(plane_origin=[6.5, 10, 0], plane_normal=[1, 0, 0]).bounds    # through the rail, 4.5 out
    assert round(rail[1][2], 2) == -17.3                                # its top: the head's underside
    strips = mount.section(plane_origin=[3.9, 2, 0], plane_normal=[1, 0, 0]).discrete   # 1.9 out: the top strip, and the shelf and rail
    top = max(strips, key=lambda d: d[:, 2].max())
    assert top[:, 2].min() > -5.2 and len(strips) == 3                  # the strip near the deck, cut over the bristles, and the rail at the foot


@pytest.mark.parametrize("move, engaged", [
    ("translate([0, 0, 0.5])", True),    # the head pushed up at the foot: the lip under the rail's lean
    ("translate([2, 0, 0])", True),      # pulled straight out
])
def test_the_hook_band_catches_the_rail(tmp_path, mount, holder, move, engaged):
    from shop.testing import seated_overlap
    assert (seated_overlap(tmp_path, mount, holder, move) > 0.001) == engaged


def _yz(m, x):
    """The mesh's section at one X, as (Y, Z) polygons."""
    from shapely.geometry import LineString
    from shapely.ops import polygonize, unary_union
    segs = trimesh.intersections.mesh_plane(m, [1, 0, 0], [x, 0, 0])
    return unary_union(list(polygonize([LineString([(a[1], a[2]), (b[1], b[2])]) for a, b in segs])))


@pytest.mark.parametrize("y", [5.2, 15.2])
def test_a_driver_reaches_each_screw_head_through_the_cleat(mount, y):
    from shapely.geometry import Point
    for x in (2.05, 3.0, 3.95):                                          # out from the head, flush at the slot's top end
        assert _yz(mount, x).intersection(Point(y, -7.05).buffer(1.5)).area < 0.01   # a Ø3 shank's way


def test_the_cleat_is_cut_over_the_bristles(mount):
    from shapely.geometry import box
    for x in (2.05, 3.0, 3.95):
        assert _yz(mount, x).intersection(box(10 - 4.4, -7.5, 10 + 4.4, -0.5)).area < 0.01   # the bristles' 8 and slip, at the plate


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
        halves.append(sorted(trimesh.load(out).split(), key=lambda b: b.bounds[0][0]))   # left to right: the mount, the holder
    return halves


def test_the_print_poses_are_the_parts_turned_each_on_the_bed(print_plate, mount, holder):
    (m, h), _ = print_plate
    assert round(m.volume, 1) == round(mount.volume, 1)                                                # turns only, nothing lost
    hook_fin = 0.45 * 1.29 * (5.9 + 5.9)                                                               # the in-part fin under the hook's edge (owner, 2026-12-12)
    assert 0 < holder.volume + hook_fin - h.volume < 0.6 * 0.3 / 2 * 20 + 0.1                          # but the 0.3 sunk under the bed edge
    assert round(m.bounds[0][2], 2) == 0 and round(m.bounds[1][2], 2) == 20.0                          # the mount on its end, 20 tall
    assert round(h.bounds[0][2], 2) == 0 and 34 < h.bounds[1][2] < 36                                  # the holder turned 45°, 35 tall
    assert h.bounds[0][0] - m.bounds[1][0] > 35                                                        # apart by more than the taller


def test_the_holder_stands_on_its_fins_over_one_sheet(tmp_path, print_plate):
    from shop.testing import seated_overlap
    (_, h), props = print_plate
    fins = max(props, key=lambda b: b.bounds[0][0])
    assert len(props) == 2                                                            # the mount's brim and one fins object, nothing on the bed for the hook
    assert fins.bounds[1][2] < 19                                                     # the tallest fin, 18.8: none climbs to the hook (Z 32.57)
    com = h.center_mass[0]
    foot = h.section(plane_origin=[0, 0, 0.1], plane_normal=[0, 0, 1]).bounds
    assert fins.bounds[0][0] < foot[0][0] - 4 and fins.bounds[1][0] > com + 5                           # props both sides, past the centre of mass
    area = lambda z: max(p.area for p in fins.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1]).to_planar()[0].polygons_closed)   # the outer loop
    assert area(0.5) < area(0.3) / 3   # a two-layer sheet, fins above
    assert seated_overlap(tmp_path, h, fins, "") < 0.05                                                          # touching at ribs, never welded


def test_the_mount_stands_in_its_own_brim_fused_to_it(print_plate):
    (p, _), props = print_plate
    b = min(props, key=lambda q: q.bounds[0][0])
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
    m = print_plate[0][0]
    foot = m.section(plane_origin=[0, 0, 0.1], plane_normal=[0, 0, 1])
    profile = mount.section(plane_origin=[0, 0.1, 0], plane_normal=[0, 1, 0])
    assert abs(foot.to_planar()[0].area - profile.to_planar()[0].area) < 1.0   # every layer is the profile: nothing starts in mid-air


def test_the_hook_head_stands_on_one_line_fin_inside_the_holder(print_plate):
    """Owner, 2026-12-12: a fin one line thick from the notch floor (Z 30.37) to a layer under the head's flat (Z 31.86)."""
    (_, h), _ = print_plate
    for y in (3.0, 17.0):
        cut = h.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0]).to_2D(to_2D=[[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1]])[0]
        from shapely.geometry import LineString
        across = LineString([(64.5, 31.1), (66.4, 31.1)])          # across the notch floor, mid-height
        hits = [p for p in cut.polygons_full if p.intersects(across)]
        inside = sum(p.intersection(across).length for p in hits)
        assert 0.4 < inside < 0.5                                   # the fin's one line, and nothing else in the notch
        gap = LineString([(65.3, 31.67), (65.3, 31.85)])             # the layer between its top and the head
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
    ("translate([0, 25, 0])", False),     # slid off along Y, its one way off
])
def test_the_s_hangs_on_its_cleat_and_shelf(tmp_path, mount, sprung, move, engaged):
    from shop.testing import seated_overlap
    assert (seated_overlap(tmp_path, mount, sprung, move) > 0.001) == engaged
