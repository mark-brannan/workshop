"""Tests for the nozzle wiper: bounding box, volume window, feature counts."""

import zipfile
from pathlib import Path

import numpy as np
import pytest
import trimesh
from shop.scad import build_scad, find_openscad

HERE = Path(__file__).parent
pytestmark = pytest.mark.skipif(find_openscad() is None, reason="openscad not found")


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    d = tmp_path_factory.mktemp("wiper")
    (d / "model.scad").write_bytes((HERE / "model.scad").read_bytes())
    return build_scad(d / "model.scad", d, "wiper", render=False, threemf=True)


def test_one_closed_body_standing_on_its_end(built):
    m = trimesh.load(built["stl"])
    assert m.is_watertight and len(m.split()) == 1
    assert np.allclose(m.extents, [20.1, 24.0, 37.0], atol=0.1)  # 37 up: 3 tail + 22 mount + 12 brush trough
    assert m.bounds[0][2] == pytest.approx(0, abs=1e-6)
    assert 9000 < m.volume < 10500  # mm3


def test_five_openings_pass_through(built):
    # two mount screws, the M2 into the tube channel, the pinch screw into the trough, the pocket between the two rests
    assert trimesh.load(built["stl"]).euler_number == 2 - 2 * 5


def test_the_slot_over_the_lip_is_open_4_wide_between_the_rests(built):
    m = trimesh.load(built["stl"])
    # print pose: X up. Cut at mid height, then walk across the jaws 10 below the lip's top (installed Z is print -X).
    segs = trimesh.intersections.mesh_plane(m, [0, 0, 1], [0, 0, 13.0])
    x0 = m.bounds[1][0] - 7
    ys = sorted(a[1] + (b[1] - a[1]) * (x0 - a[0]) / (b[0] - a[0]) for a, b in segs if (a[0] - x0) * (b[0] - x0) < 0)
    assert len(ys) == 4
    assert ys[1] - ys[0] == pytest.approx(4.0, abs=0.05)  # back jaw
    assert ys[2] - ys[1] == pytest.approx(4.0, abs=0.05)  # slot
    assert ys[3] - ys[2] == pytest.approx(16.0, abs=0.05)  # front block


def test_3mf_holds_one_named_object(built):
    model = zipfile.ZipFile(built["3mf"]).read("3D/3dmodel.model").decode()
    assert model.count("<object ") == 1
    assert 'name="nozzle-wiper"' in model
