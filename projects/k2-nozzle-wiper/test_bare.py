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
    return _build(tmp_path_factory, "spring=true")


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
    assert round(x0, 2) == round(-9.5 - 6.7 / 2, 2)      # the ears, centred on the tube's axis
    assert (round(y0, 2), round(y1, 2)) == (0.0, 20.2)
    assert round(z1, 2) == round(1.7 - 2.0 + 6.7 / 2, 2)  # ear tops over the crown
    bay = sprung.slice_plane([-7.5, 0, 0], [-1, 0, 0]).slice_plane([0, 2.3, 0], [0, 1, 0]).slice_plane([0, 18.1, 0], [0, -1, 0])
    assert bay.bounds[1][2] < -0.3 - 2.0 - 1.0           # nothing in the bay under a 1.0 drop of the tube
