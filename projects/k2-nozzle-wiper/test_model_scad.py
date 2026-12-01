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
    return built_from(d)


def built_from(d):
    for f in ("model.scad", "ref_mount.stl", "ref_spring.stl"):
        (d / f).write_bytes((HERE / f).read_bytes())
    return build_scad(d / "model.scad", d, "wiper", render=False, threemf=True)


def crossings(m, z, below_top):
    # print pose: X up in print is the tube's axis; installed Z is print -X. Walk across the jaws at one height.
    segs = trimesh.intersections.mesh_plane(m, [0, 0, 1], [0, 0, z])
    x0 = m.bounds[1][0] - 4 - below_top  # the end walls stand 4 above the slot's closed end
    return sorted(a[1] + (b[1] - a[1]) * (x0 - a[0]) / (b[0] - a[0]) for a, b in segs if (a[0] - x0) * (b[0] - x0) < 0)


def test_one_closed_body_standing_on_its_end(built):
    m = trimesh.load(built["stl"])
    assert m.is_watertight and len(m.split()) == 1
    assert np.allclose(m.extents, [25.5, 36.16, 20.0], atol=0.1)  # 20 up, as published; 36.16 from the trough's far wall to the spring
    assert m.bounds[0][2] == pytest.approx(0, abs=1e-6)
    assert 4800 < m.volume < 5500  # mm3


def test_the_slot_over_the_lip_is_open_4_wide(built):
    ys = crossings(trimesh.load(built["stl"]), 10.0, 11)
    assert ys[1] - ys[0] == pytest.approx(3.8, abs=0.05)  # back jaw, as published
    assert ys[2] - ys[1] == pytest.approx(4.0, abs=0.05)  # slot, widened from 3.0
    assert ys[3] - ys[2] == pytest.approx(3.9, abs=0.05)  # front jaw, as published


def test_the_spring_and_tube_holder_are_the_published_ones(built):
    m = trimesh.load(built["stl"])
    ref = trimesh.load(HERE / "ref_spring.stl")
    # every vertex past the front jaw's chute face, turned back into the published frame, is a published vertex
    v = m.vertices[m.vertices[:, 1] > 5.2 + 0.5]
    back = np.column_stack([20 - v[:, 2], 15 - v[:, 0], v[:, 1] - 1.0])
    r = ref.vertices[ref.vertices[:, 2] > 4.2 + 0.4]
    assert len(np.unique(back.round(3), axis=0)) > 3000
    assert all(np.abs(r - p).sum(axis=1).min() < 0.01 for p in back)


def test_the_brush_trough_is_behind_the_back_jaw(built):
    m = trimesh.load(built["stl"])
    assert m.bounds[0][1] == pytest.approx(-20.8 + 1.3, abs=0.05)  # far wall: 7.8 to the jaw's back, 11 trough, 2 wall


def test_3mf_holds_one_named_object(built):
    model = zipfile.ZipFile(built["3mf"]).read("3D/3dmodel.model").decode()
    assert model.count("<object ") == 1
    assert 'name="nozzle-wiper"' in model
