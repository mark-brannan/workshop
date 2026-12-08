"""K2 Plus Y: two closed bodies, size and volume, both named, and the deep variant's PTFE pockets."""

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
    d = tmp_path_factory.mktemp("y")
    (d / "model.scad").write_bytes((HERE / "model.scad").read_bytes())
    return build_scad(d / "model.scad", d, "plate", render=False, threemf=True)


def _bodies(built):
    parts = trimesh.load(built["stl"]).split(only_watertight=False)
    return sorted(parts, key=lambda m: m.bounds[1][1])    # printed bore first (the mirrored Y curves to -Y; deep sits behind at +Y)


def test_two_closed_bodies_on_the_bed(built):
    a, b = _bodies(built)
    for m in (a, b):
        assert m.is_watertight
        assert m.bounds[0][2] == pytest.approx(0, abs=1e-6)
        assert m.extents[2] == pytest.approx(16, abs=0.05)          # the boss, 3 mm round the M10
        assert 98 < m.extents[0] < 100
        assert 13 < m.volume / 1000 < 19                          # cm3; 1166317 is 16.2
    assert a.volume > b.volume                                     # the deep pockets take plastic out


def test_bore_and_pockets_upstream_of_the_merge(built):
    """40 mm upstream of the merge, on the straight leg: a 2.5 printed bore, or the deep variant's 4.3 PTFE pocket."""
    for m, want in zip(_bodies(built), (2.5, 4.3)):
        x = m.bounds[1][0] - 31 - 40          # outlet mouth is 31 past the merge
        seg = trimesh.intersections.mesh_plane(m, [1, 0, 0], [x, 0, 0]).reshape(-1, 3)
        y0 = _straight_axis_y(m)
        bore = seg[(np.abs(seg[:, 1] - y0) < 3) & (np.abs(seg[:, 2] - 8) < 3)]   # the hole round the axis, nothing else
        assert np.ptp(bore[:, 2]) == pytest.approx(want, abs=0.25)


def _straight_axis_y(m):
    # the outlet socket sits on the straight axis: centre of the +X end face
    end = m.vertices[m.vertices[:, 0] > m.bounds[1][0] - 0.05]
    return float((end[:, 1].min() + end[:, 1].max()) / 2)


def test_3mf_names_both(built):
    xml = zipfile.ZipFile(built["3mf"]).read("3D/3dmodel.model").decode()
    assert xml.count("<object ") == 2
    assert 'name="y-printed-bore"' in xml and 'name="y-ptfe-deep"' in xml
