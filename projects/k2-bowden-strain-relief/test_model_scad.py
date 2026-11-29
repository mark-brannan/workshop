"""Tests for the published tube strain add-on: bounding box, volume window, part count, pose."""

import zipfile
from pathlib import Path

import numpy as np
import pytest
import trimesh
from shop.scad import build_scad, find_openscad

HERE = Path(__file__).parent
pytestmark = pytest.mark.skipif(find_openscad() is None, reason="openscad not found")
REF = "ref_bowden_strain_remover_v2.stl"   # Printables 1208583
VOL = 1313   # mm3, as published


def _build(d, **kw):
    for f in ("model.scad", REF):
        (d / f).write_bytes((HERE / f).read_bytes())
    return build_scad(d / "model.scad", d, "plate", render=False, **kw)


def test_one_closed_body_as_published_centred_on_the_bed(tmp_path):
    mesh = trimesh.load(_build(tmp_path)["stl"])
    assert len(mesh.split(only_watertight=False)) == 1
    assert mesh.is_watertight
    assert mesh.volume == pytest.approx(VOL, rel=0.01)
    assert np.allclose(mesh.extents, [24.0, 24.0, 7.5], atol=0.05)
    assert mesh.bounds[0][2] == pytest.approx(0, abs=1e-6)
    assert np.allclose(mesh.bounds.mean(axis=0)[:2], [0, 0], atol=0.05)


def test_3mf_holds_one_named_object(tmp_path):
    xml = zipfile.ZipFile(_build(tmp_path, threemf=True)["3mf"]).read("3D/3dmodel.model").decode()
    assert xml.count("<object ") == 1
    assert xml.count("<item ") == 1
    assert 'name="bowden-strain-relief"' in xml


def test_lies_plate_down_collar_up(tmp_path):
    mesh = trimesh.load(_build(tmp_path)["stl"])
    on_bed = mesh.area_faces[mesh.triangles[:, :, 2].max(axis=1) < 1e-3].sum()
    assert on_bed == pytest.approx(341.4, abs=3)
    collar = mesh.vertices[mesh.vertices[:, 2] > 4.01]
    assert np.allclose(np.ptp(collar[:, :2], axis=0), [7.72, 7.72], atol=0.05)
