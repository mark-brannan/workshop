"""part-bare.scad: the two plates and the deck, 2.0 thick, clear of the tube at the Spec."""
import math
import shutil
import subprocess
from pathlib import Path

import pytest
import trimesh

HERE = Path(__file__).parent
pytestmark = pytest.mark.skipif(shutil.which("openscad") is None, reason="no openscad on this box")


@pytest.fixture(scope="module")
def bare(tmp_path_factory):
    return _build(tmp_path_factory, "spring=false")


@pytest.fixture(scope="module")
def sprung(tmp_path_factory):
    return _build(tmp_path_factory, 'piece="spring"')


def _build(tmp_path_factory, define):
    out = tmp_path_factory.mktemp("bare") / "bare.stl"
    subprocess.run(["openscad", "-q", "--backend=manifold", "-D", define, "-o", str(out), str(HERE / "part-bare.scad")], check=True)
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
def test_past_the_s_the_band_falls_at_30_so_nothing_flat_faces_up(sprung, drop):
    base_top = 1.7 - 2.0 - 6.7 / 2 - 2 * (1.8 + 2.5)          # the S's foot, the band's top
    z = base_top - drop
    s = sprung.slice_plane([0, 0, z], [0, 0, -1]).slice_plane([0, 0, z - 0.05], [0, 0, 1])
    assert s.bounds[0][0] >= max(-15.8, -11.5 - drop / math.tan(math.radians(30))) - 0.1   # the S's chute face at X -11.5, then 30° down and out


def test_the_spring_lies_flat_on_its_back(sprung):
    back = sprung.bounds[1][0]
    assert abs(back + 6.2) <= 0.011                           # 0.2 off the inner plate's chute face
    s = sprung.section(plane_origin=[back - 0.05, 0, 0], plane_normal=[1, 0, 0])
    lying = s.to_2D()[0]
    (_, z0), (_, z1) = s.bounds[:, [1, 2]]
    assert abs(z0 + 16.45) < 0.05 and z1 > -0.5               # band foot to the ears all on the bed
    assert lying.area > 0.6 * 20 * 4.2                        # the band's whole back and the S's on the bed, not a few points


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
