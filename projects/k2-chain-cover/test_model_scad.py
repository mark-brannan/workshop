"""Tests for the published chain cover and its breakaway fins: bounding box, volume window, object count, pose, gap."""

import zipfile
from pathlib import Path

import numpy as np
import pytest
import trimesh
from shop.scad import build_scad, find_openscad, part_names, split_bodies
from shop.testing import ray_hits

HERE = Path(__file__).parent
pytestmark = pytest.mark.skipif(find_openscad() is None, reason="openscad not found")
REF = "ref_cable_chain_cap_v05.stl"   # Printables 1211984
VOL = 10225   # mm3, as published
NAMES = ["chain-cover", "box-fin-1", "tab-fin-1", "box-fin-2", "box-fin-3", "tab-fin-2", "box-fin-4"]


def _build(d, layer_h=0.2, **kw):
    (d / REF).write_bytes((HERE / REF).read_bytes())
    text = (HERE / "model.scad").read_text()
    assert text.count("layer_h = 0.2;") == 1
    (d / "model.scad").write_text(text.replace("layer_h = 0.2;", f"layer_h = {layer_h};"))
    return build_scad(d / "model.scad", d, "plate", render=False, **kw)


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    return _build(tmp_path_factory.mktemp("cover"), threemf=True)


@pytest.fixture(scope="module")
def bodies(built):
    return dict(zip(NAMES, split_bodies(built["stl"]), strict=True))


def test_the_cover_is_as_published_centred_on_the_bed(bodies):
    mesh = bodies["chain-cover"]
    assert mesh.is_watertight
    assert mesh.volume == pytest.approx(VOL, rel=0.01)
    assert np.allclose(mesh.extents, [65.8, 37.45, 18.59], atol=0.05)
    assert mesh.bounds[0][2] == pytest.approx(0, abs=1e-6)
    assert np.allclose(mesh.bounds.mean(axis=0)[:2], [0, 0], atol=0.05)


def test_3mf_holds_the_cover_and_six_named_fins(built):
    assert part_names(HERE / "model.scad") == NAMES
    xml = zipfile.ZipFile(built["3mf"]).read("3D/3dmodel.model").decode()
    assert xml.count("<item ") == len(NAMES)
    for n in NAMES:
        assert f'name="{n}"' in xml


def test_stands_as_the_author_sliced_it(bodies):
    mesh = bodies["chain-cover"]
    on_bed = mesh.area_faces[mesh.triangles[:, :, 2].max(axis=1) < 1e-3].sum()
    assert on_bed == pytest.approx(593.5, abs=3)   # the screw-head face down, the box open upward


def test_fins_are_solid_on_the_bed_and_small(bodies):
    fins = [b for n, b in bodies.items() if n != "chain-cover"]
    for b in fins:
        assert b.is_watertight
        assert b.bounds[0][2] == pytest.approx(0, abs=1e-6)
    assert sum(b.volume for b in fins) < 0.12 * VOL


@pytest.mark.parametrize("layer_h", [0.2, 0.24])   # shop slice asa, asa-cf
def test_one_empty_layer_between_each_fin_and_the_cover_but_at_the_ribs(tmp_path, layer_h):
    cover, *fins = split_bodies(_build(tmp_path, layer_h=layer_h)["stl"])
    assert len(fins) == 6
    for fin in fins:
        y = fin.bounds.mean(axis=0)[1] + 0.013
        gaps = []
        for x in np.arange(fin.bounds[0][0] + 0.05, fin.bounds[1][0], 0.1):
            top = ray_hits(fin, (x, y, 50), (0, 0, -1))[0][2]
            under = ray_hits(cover, (x, y, -1), (0, 0, 1))[0][2]
            gaps.append(under - top)
        gaps = np.array(gaps)
        rib = np.isclose(gaps, 0.02, atol=0.005)          # apart in the mesh, touching once sliced
        assert np.allclose(gaps[~rib], layer_h, atol=0.005)   # one layer: exactly one slice falls in it
        ribs = int(np.sum(np.diff(np.r_[False, rib].astype(int)) == 1))
        assert ribs >= 3
        assert rib.mean() < 0.2
