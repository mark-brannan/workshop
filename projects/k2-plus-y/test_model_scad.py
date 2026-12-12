"""K2 Plus Y: one closed body, size and volume, named, and its PTFE pocket upstream of the merge."""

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


@pytest.fixture(scope="module")
def mesh(built):
    return trimesh.load(built["stl"])


def test_one_closed_body_on_the_bed(mesh):
    assert len(mesh.split(only_watertight=False)) == 1
    assert mesh.is_watertight
    assert mesh.bounds[0][2] == pytest.approx(0, abs=1e-6)
    assert mesh.extents[2] == pytest.approx(13.3, abs=0.05)        # the boss, 1.6 round the M10, its underside cut flat at the bed
    assert 97 < mesh.extents[0] < 100
    assert 8 < mesh.volume / 1000 < 10                            # cm3; the 3 mm-wall Y was 17.5


def test_ptfe_pocket_upstream_of_the_merge(mesh):
    """40 mm upstream of the merge, on the straight leg: the 4.3 PTFE pocket."""
    x = mesh.bounds[1][0] - 31 - 40          # outlet mouth is 31 past the merge
    seg = trimesh.intersections.mesh_plane(mesh, [1, 0, 0], [x, 0, 0]).reshape(-1, 3)
    end = mesh.vertices[mesh.vertices[:, 0] > mesh.bounds[1][0] - 0.05]   # outlet face sits on the straight axis
    y0 = (end[:, 1].min() + end[:, 1].max()) / 2
    bore = seg[(np.abs(seg[:, 1] - y0) < 2.3) & (np.abs(seg[:, 2] - 6.6) < 2.3)]   # inside the tube wall, even in tie B's groove
    assert np.ptp(bore[:, 2]) == pytest.approx(4.3, abs=0.25)


def test_3mf_names_it(built):
    xml = zipfile.ZipFile(built["3mf"]).read("3D/3dmodel.model").decode()
    assert xml.count("<object ") == 1
    assert 'name="y-coupler"' in xml


def test_tie_grooves_wrap_the_tube_and_leave_the_foot_whole(mesh):
    """At ties A and B the tube's top sits 0.4 lower than beside the groove, and the section is solid from the bed up."""
    merge_x = mesh.bounds[1][0] - 31
    def top_and_bottom(x):
        seg = trimesh.intersections.mesh_plane(mesh, [1, 0, 0], [x, 0, 0]).reshape(-1, 3)
        return seg[np.abs(seg[:, 1]) < 0.3][:, 2].max(), seg
    for dx in (5, -40):
        top_in, seg = top_and_bottom(merge_x + dx)
        top_out, _ = top_and_bottom(merge_x + dx + 4)
        assert top_out - top_in == pytest.approx(0.4, abs=0.1)
        assert seg[:, 2].min() == pytest.approx(0, abs=0.01)
        under = seg[(np.abs(seg[:, 1]) < 0.5) & (seg[:, 2] > 0.05) & (seg[:, 2] < 4)]
        assert len(under) == 0      # no slit: plastic unbroken from the bed to the PTFE pocket

