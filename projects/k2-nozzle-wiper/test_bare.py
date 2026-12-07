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
    return _build(tmp_path_factory, "spring=false")


@pytest.fixture(scope="module")
def sprung(tmp_path_factory):
    return _build(tmp_path_factory, 'piece="spring"')


@pytest.fixture(scope="module")
def mount(tmp_path_factory):
    return _build(tmp_path_factory, 'piece="mount"')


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


def test_s_spring_holds_the_tube_at_the_spec_between_its_ears(sprung):
    assert sprung.is_watertight and len(sprung.split()) == 1
    (x0, y0, z0), (x1, y1, z1) = sprung.bounds
    assert round(x0, 2) == round(-9.5 - 6.7 / 2, 2)      # the ears, centred on the tube's axis
    assert (round(y0, 2), round(y1, 2)) == (0.0, 20.2)
    assert round(z1, 2) == round(1.7 - 2.0 + 6.7 / 2, 2)  # ear tops over the crown
    bay = sprung.slice_plane([-7.5, 0, 0], [-1, 0, 0]).slice_plane([0, 2.3, 0], [0, 1, 0]).slice_plane([0, 18.1, 0], [0, -1, 0])
    assert bay.bounds[1][2] < -0.3 - 2.0 - 1.0           # nothing in the bay under a 1.0 drop of the tube
    assert 900 < sprung.volume < 1150


def test_the_mount_has_a_dovetail_notch_down_each_plate_end_to_a_floor(mount):
    assert mount.is_watertight and len(mount.split()) == 1
    from shapely.geometry import Point, Polygon

    def solid(x, y, z):
        loops = mount.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1]).discrete
        return any(Polygon(loop[:, :2]).contains(Point(x, y)) for loop in loops)
    assert not solid(-4.5, 1.0, -8) and not solid(-4.5, 19.0, -8)   # inside each notch, behind the chute face
    assert solid(-5.0, 1.0, -15)                                      # the floor under it
    assert solid(-6.0 + 0.1, 1.6, -8)                                 # the plate's end at the chute face, past the 1.4 set-in


# The S on the mount, the meshes that get printed, as installed. The arms wrap both ends of one plate, so the joint is its own
# mirror left to right; what engages is probed instead: each arm caught behind its neck pulled into the chute, both ends
# caught along the wipe, the floors under it, and nothing over it.
def test_the_s_seats_clear_and_holds_on_its_dovetails(tmp_path, mount, sprung):
    from shop.testing import seated_overlap
    assert seated_overlap(tmp_path, mount, sprung, "translate([0, 0, 0])") == 0
    assert seated_overlap(tmp_path, mount, sprung, "translate([-0.5, 0, 0])") > 1      # pulled 0.5 into the chute: caught behind the neck
    assert seated_overlap(tmp_path, mount, sprung, "translate([0, 0.5, 0])") > 1       # along the wipe, each way
    assert seated_overlap(tmp_path, mount, sprung, "translate([0, -0.5, 0])") > 1
    assert seated_overlap(tmp_path, mount, sprung, "translate([0, 0, -0.1])") > 0.1    # stands on the floors
    assert seated_overlap(tmp_path, mount, sprung, "translate([0, 0, 5])") == 0        # lifts off up its notches
