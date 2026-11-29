"""Tests for the drag chain link plate: bounding box, volume window, feature counts."""

import zipfile
from pathlib import Path

import numpy as np
import pytest
import trimesh
from shop.scad import build_scad, find_openscad

HERE = Path(__file__).parent
pytestmark = pytest.mark.skipif(find_openscad() is None, reason="openscad not found")
FILES = ("model.scad", "ref_k2_chain_link_v2.stl", "ref_k2_chain_clip_v2.stl")
LINK_VOL, CLIP_VOL = 1630, 200  # mm3, Printables 1704451 as published


def _copy(d):
    for f in FILES:
        (d / f).write_bytes((HERE / f).read_bytes())


@pytest.fixture(scope="module")
def plate(tmp_path_factory):
    d = tmp_path_factory.mktemp("plate")
    _copy(d)
    return trimesh.load(build_scad(d / "model.scad", d, "plate", render=False)["stl"])


def test_one_link_and_one_clip_on_the_bed(plate):
    parts = sorted(plate.split(only_watertight=False), key=lambda p: -p.volume)
    assert len(parts) == 2
    link, clip = parts
    assert link.volume == pytest.approx(LINK_VOL, rel=0.01)
    assert clip.volume == pytest.approx(CLIP_VOL, rel=0.02)
    assert np.allclose(link.extents, [27.5, 17.5, 15.0], atol=0.1)
    assert np.allclose(clip.extents, [7.75, 19.0, 3.8], atol=0.1)
    assert np.allclose(plate.extents, [41.25, 19.0, 15.0], atol=0.1)
    assert plate.bounds[0][2] == pytest.approx(0, abs=1e-6)
    assert np.allclose(plate.bounds.mean(axis=0)[:2], [0, 0], atol=0.1)  # centred on the bed


def test_link_and_clip_do_not_touch(plate):
    link, clip = sorted(plate.split(only_watertight=False), key=lambda p: -p.volume)
    assert clip.bounds[0][0] - link.bounds[1][0] == pytest.approx(6, abs=0.1)


def test_3mf_holds_the_link_and_the_clip_as_two_objects(tmp_path):
    _copy(tmp_path)
    tmf = build_scad(tmp_path / "model.scad", tmp_path, "plate", render=False, threemf=True)["3mf"]
    model = zipfile.ZipFile(tmf).read("3D/3dmodel.model").decode()
    assert model.count("<object ") == 2
    assert model.count("<item ") == 2
