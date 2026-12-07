"""part-bare.scad: the two plates and the deck, 2.0 thick, clear of the tube at the Spec."""
import shutil
import subprocess
from pathlib import Path

import pytest
import trimesh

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


def test_the_mount_with_its_rail_is_one_closed_body(mount):
    assert mount.is_watertight and len(mount.split()) == 1
    (x0, _, z0), _ = mount.bounds
    assert (round(x0, 2), round(z0, 2)) == (-15.8, -19.15)   # the shelf, 9.8 out from the inner plate's chute face, at its foot


@pytest.mark.parametrize("drop", [0.0, 1.0, 2.5, 4.0])
def test_past_the_s_the_band_falls_at_45_so_nothing_flat_faces_up(sprung, drop):
    base_top = 1.7 - 2.0 - 6.7 / 2 - 2 * (1.8 + 2.5)          # the S's foot, the band's top
    z = base_top - drop
    s = sprung.slice_plane([0, 0, z], [0, 0, -1]).slice_plane([0, 0, z - 0.05], [0, 0, 1])
    assert s.bounds[0][0] >= -11.5 - drop - 0.06              # the S's chute face at X -11.5, then 45° down and out


@pytest.mark.parametrize("move, engaged", [
    ("", False),                         # seated: clear on every face
    ("translate([-0.5, 0, 0])", True),   # the wipe's pull off the face: the lip catches under the lean
    ("translate([0, 0, 0.5])", True),    # lifted: the lip again
    ("translate([0.5, 0, 0])", True),    # toward the plate: its face
    ("translate([0, 0, -0.5])", True),   # the nozzle's push down: the shelf
    ("translate([0, 25, 0])", False),    # slid off along Y, its one way off
])
def test_the_spring_piece_rides_the_rail(tmp_path, mount, sprung, move, engaged):
    from shop.testing import seated_overlap
    assert (seated_overlap(tmp_path, mount, sprung, move) > 0.001) == engaged


@pytest.fixture(scope="module")
def holder(tmp_path_factory):
    return _build(tmp_path_factory, 'piece="brush"')


@pytest.fixture(scope="module")
def brush(tmp_path_factory):
    return _build(tmp_path_factory, 'piece="brush_standin"')


def test_the_brush_holder_is_one_closed_body_off_the_screw_plate(holder):
    assert holder.is_watertight and len(holder.split()) == 1
    (x0, y0, _), (x1, y1, _) = holder.bounds
    assert (round(x0, 2), round(x1, 2)) == (2.2, 42.4)   # 0.2 off the plate's outer face; the head's 40 and 0.4 end play
    assert (round(y0, 2), round(y1, 2)) == (0.0, 20.0)   # the hook band, the mount's length
    assert 2000 < holder.volume < 3500


def test_the_brush_head_touches_the_screw_plate_with_its_tips_5_over_the_crown(brush):
    (x0, _, _), (_, _, z1) = brush.bounds
    assert round(x0, 2) == 2.0                            # the plate's outer face; the M3 heads flush in their countersinks
    assert round(z1 - 1.7, 2) == 5.0                      # over the tube's crown at the Spec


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
    ("translate([0.5, 0, 0])", True),    # the wipe's pull off the plate: the lip catches under the lean
    ("translate([0, 0, 0.5])", True),    # lifted: the lip again
    ("translate([-0.5, 0, 0])", True),   # toward the plate: its face
    ("translate([0, 0, -0.5])", True),   # the nozzle's push down: the shelf
    ("translate([0, 25, 0])", False),    # slid off along Y, its one way off
])
def test_the_brush_holder_rides_the_rail(tmp_path, mount, holder, move, engaged):
    from shop.testing import seated_overlap
    assert (seated_overlap(tmp_path, mount, holder, move) > 0.001) == engaged


def test_the_head_rests_on_the_rail_and_clears_the_rest_of_the_mount(tmp_path, mount, brush):
    from shop.testing import seated_overlap
    assert seated_overlap(tmp_path, mount, brush, "") < 0.001
    assert seated_overlap(tmp_path, mount, brush, "translate([0, 0, -0.3])") > 0.001   # the rail's top under it
