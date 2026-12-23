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
    assert round(ears.bounds[0][0], 2) == round(-9.5 - 6.7 / 2, 2)   # the ears, centred on the tube's axis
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
    assert (round(x0, 2), round(x1, 2)) == (2.05, 32.0)   # 0.05 off the plate's outer face; the cradle 30 from it
    assert (round(y0, 2), round(y1, 2)) == (0.0, 20.0)   # the block over the head's near end, the mount's length
    assert 3000 < holder.volume < 4500


def test_the_brush_head_stands_off_the_plate_with_its_tips_2_over_the_crown(brush):
    (x0, _, _), (_, _, z1) = brush.bounds
    assert round(x0, 2) == 3.9                            # the round heads' 1.65 and 0.25 over them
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
    ("", False),                         # seated: clear on every face
    ("translate([0.5, 0, 0])", True),    # the wipe's pull off the plate: the tongue on the bevel
    ("translate([-0.5, 0, 0])", True),   # toward the plate: its face
    ("translate([0, 0, -0.5])", True),   # the nozzle's push down: the bevel
    ("translate([0.4, 0, -0.4])", True), # rolled out and down: the bevel
    ("translate([1, 0, 1])", True),      # up and out along both leans: the solid front end, under the upper cleat's flat foot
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
    assert round(shelf[1][2], 2) == round(band[0][2] - 0.1, 2)          # the shelf's top 0.1 under the band


def test_the_holder_hangs_on_two_cleats_top_and_bottom(mount):
    """Owner, 2026-12-12: "It should have two". The 45° strip at the top and the 2026-12-07 rail at the foot."""
    rail = mount.section(plane_origin=[8, 10, 0], plane_normal=[1, 0, 0]).bounds      # through the rail, 6 out
    assert round(rail[1][2], 2) == -17.3                                # its top: the head's underside
    strips = mount.section(plane_origin=[3.9, 2, 0], plane_normal=[1, 0, 0]).discrete   # 1.9 out: the top strip, and the shelf and rail
    top = max(strips, key=lambda d: d[:, 2].max())
    assert top[:, 2].min() > -8.1 and len(strips) == 3                  # the strip near the deck, cut over the bristles, and the rail at the foot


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


@pytest.mark.parametrize("y", [5.2, 15.2])
def test_a_round_head_goes_straight_in_to_its_seat_under_the_cleat(mount, y):
    from shapely.geometry import LineString
    for x in (2.05, 3.0, 4.95):                                          # out from the plate, past the cleat's edge
        assert _yz(mount, x).intersection(LineString([(y, -12.15), (y, -8.85)]).buffer(5.7 / 2 + 0.35)).area < 0.01   # a 5.7 head and its slip, the slot's whole travel


@pytest.fixture(scope="module")
def heads(tmp_path_factory):
    return _build(tmp_path_factory, "screw_heads=true")


def test_the_round_heads_clear_the_mount_the_holder_and_the_brush(tmp_path, heads, mount, holder, brush):
    from shop.testing import seated_overlap
    assert round(heads.bounds[0][0], 2) == 2.0 and round(heads.bounds[1][0], 2) == 3.65
    for part in (mount, holder, brush):
        for dz in (0, -3.3):                                             # the slot's top end and its bottom end
            assert seated_overlap(tmp_path, part, heads, f"translate([0, 0, {dz}])") < 0.001


def test_the_cleat_stands_on_the_plate_its_whole_length(mount):
    from shapely.geometry import box
    for y0, y1, z in ((0.1, 5.4, -5.55), (14.6, 19.9, -5.55), (0.1, 1.9, -7.9), (18.5, 19.9, -7.9)):   # over the heads' arches, and beside them
        root = box(y0, z, y1, -3.5)
        for x in (1.95, 2.1):
            assert _yz(mount, x).intersection(root).area > 0.99 * root.area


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
        halves.append(sorted(trimesh.load(out).split(), key=lambda b: b.bounds[0][0]))   # left to right: the S, the mount, the holder
    return halves


def test_the_print_poses_are_the_parts_turned_each_on_the_bed(print_plate, mount, holder, dt_sprung):
    (s, m, h), _ = print_plate
    assert round(s.volume, 1) == round(dt_sprung.volume, 1) and round(s.bounds[0][2], 2) == 0          # the S, on its back
    assert round(m.volume, 1) == round(mount.volume, 1)                                                # turns only, nothing lost
    hook_fin = 0.45 * (31.56 - (28.14 + 0.225)) * (5.9 + 5.9)                                                               # the in-part fin under the hook's edge (owner, 2026-12-12)
    assert 0 < holder.volume + hook_fin - h.volume < 0.6 * 0.3 / 2 * 20 + 0.1                          # but the 0.3 sunk under the bed edge
    assert round(m.bounds[0][2], 2) == 0 and round(m.bounds[1][2], 2) == 20.0                          # the mount on its end, 20 tall
    assert round(h.bounds[0][2], 2) == 0 and 34 < h.bounds[1][2] < 36                                  # the holder turned 45°, 35 tall
    assert h.bounds[0][0] - m.bounds[1][0] > 35                                                        # apart by more than the taller


def test_the_holder_stands_on_its_fins_over_one_sheet(tmp_path, print_plate):
    from shop.testing import seated_overlap
    (_, _, h), props = print_plate
    fins = max(props, key=lambda b: b.bounds[0][0])
    assert len(props) == 3                                                            # the S's brim, the mount's and one fins object, nothing on the bed for the hook
    assert 19.2 < fins.bounds[1][2] < 19.4                                            # the tallest fin's ribs reach the flat over the low rail's way, 19.32; none climbs to the hook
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
    """Owner, 2026-12-12: a fin one line thick from the groove's floor to a layer under the head's flat (Z 31.76)."""
    (_, _, h), _ = print_plate
    for y in (3.0, 17.0):
        cut = h.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0]).to_2D(to_2D=[[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1]])[0]
        from shapely.geometry import LineString
        across = LineString([(64.5, 31.1), (66.4, 31.1)])          # across the notch floor, mid-height
        hits = [p for p in cut.polygons_full if p.intersects(across)]
        inside = sum(p.intersection(across).length for p in hits)
        assert 0.4 < inside < 0.5                                   # the fin's one line, and nothing else in the notch
        gap = LineString([(65.6, 31.57), (65.6, 31.75)])             # the layer between its top and the head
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
def test_the_s_hangs_on_its_cleat_and_shelf(tmp_path, cl_mount, sprung, move, engaged):
    from shop.testing import seated_overlap
    assert (seated_overlap(tmp_path, cl_mount, sprung, move) > 0.001) == engaged


def _slides_on_past(tmp_path, holder, proud, way):
    """The two screw heads, swept the whole slide along Y, cut with the holder: the mm3 in the way."""
    (tmp_path / "holder.stl").write_bytes(holder.export(file_type="stl"))
    out = tmp_path / "hit.stl"
    (tmp_path / "hit.scad").write_text(f"""intersection() {{ import("holder.stl");
        for (y = [5.2, 15.2], z = [-12.15, -8.6]) hull() for (t = [0, {way * 25}])
            translate([2, y + t, z]) rotate([0, 90, 0]) cylinder(d = 5.7, h = {proud}, $fn = 40); }}
        translate([100, 0, 0]) cube(1);""")
    subprocess.run(["openscad", "-q", "--backend=manifold", "-o", str(out), str(tmp_path / "hit.scad")], check=True)
    return trimesh.load(out).volume - 1


def test_the_holder_slides_on_from_the_front_over_proud_button_heads(tmp_path, holder):
    assert _slides_on_past(tmp_path, holder, 1.65, 1) < 0.01
    assert _slides_on_past(tmp_path, holder, 2.2, 1) > 1          # control: a head past the groove's depth is met
    assert _slides_on_past(tmp_path, holder, 1.65, -1) > 1        # the front end is solid


def test_the_front_end_bears_on_the_plate_its_whole_height(holder):
    from shapely.geometry import box
    face = box(0.1, -18, 1.8, -8.6)
    assert _yz(holder, 2.2).intersection(face).area > 0.99 * face.area


def test_the_brush_side_is_stout_where_it_takes_the_pull(mount, holder):
    from shapely.geometry import LineString, Polygon

    def xz(m, line):   # the length of a line, in (X, Z) at Y 2, that lies in the part
        loops = m.section(plane_origin=[0, 2.0, 0], plane_normal=[0, 1, 0]).discrete
        return reduce(lambda p, q: p.symmetric_difference(q), [Polygon(d[:, [0, 2]]) for d in loops]).intersection(LineString(line))
    wall = xz(holder, [(5.0, -2.5), (12, -2.5)])                 # in front of the cleat: was 1.2
    roof = xz(holder, [(4.9, -1.4), (4.9, 2)])                    # over the cleat's outer edge
    root = xz(mount, [(2.1, -8.5), (2.1, -2.5)])                  # the mount's cleat where it leaves the plate, 2.0 clear of the end: was 1.45
    assert wall.length > 3.1 and roof.length > 1.5 and root.length > 4
