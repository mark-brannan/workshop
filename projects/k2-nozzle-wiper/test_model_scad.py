"""Tests for the nozzle wiper: bounding box, volume window, feature counts."""

import zipfile
from pathlib import Path

import numpy as np
import pytest
import trimesh
from shapely.geometry import Point
from shop.overhang import flat_spans
from shop.scad import build_scad, find_openscad
from shop.thinwall import section

HERE = Path(__file__).parent
pytestmark = pytest.mark.skipif(find_openscad() is None, reason="openscad not found")


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    d = tmp_path_factory.mktemp("wiper")
    return built_from(d)


@pytest.fixture(scope="module")
def bare(tmp_path_factory):
    return built_from(tmp_path_factory.mktemp("wiper-bare"), props=False)


def built_from(d, props=True):
    for f in ("model.scad", "ref_mount.stl", "ref_spring.stl"):
        (d / f).write_bytes((HERE / f).read_bytes())
    if not props:
        scad = (d / "model.scad").read_text()
        assert "with_props = true;" in scad
        (d / "model.scad").write_text(scad.replace("with_props = true;", "with_props = false;"))
    return build_scad(d / "model.scad", d, "wiper", render=False, threemf=True)


def solid_at(m, x, y, z):
    return section(m, z).contains(Point(x, y).buffer(0.15))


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
    assert 5400 < m.volume < 6000  # mm3: 5711, of which 558 is props


def test_the_slot_over_the_lip_is_open_4_wide(built):
    ys = crossings(trimesh.load(built["stl"]), 10.0, 11)
    assert ys[1] - ys[0] == pytest.approx(3.8, abs=0.05)  # back jaw, as published
    assert ys[2] - ys[1] == pytest.approx(4.0, abs=0.05)  # slot, widened from 3.0
    assert ys[3] - ys[2] == pytest.approx(3.9, abs=0.05)  # front jaw, as published


def test_the_spring_and_tube_holder_are_the_published_ones(built, bare):
    ref = trimesh.load(HERE / "ref_spring.stl")
    r = ref.vertices[ref.vertices[:, 2] > 4.2 + 0.4]
    # without its props: every vertex past the front jaw's chute face, turned back into the published frame, is a published vertex
    m = trimesh.load(bare["stl"])
    v = m.vertices[m.vertices[:, 1] > 5.2 + 0.5]
    back = np.column_stack([20 - v[:, 2], 15 - v[:, 0], v[:, 1] - 1.0])
    assert len(np.unique(back.round(3), axis=0)) > 3000
    assert all(np.abs(r - p).sum(axis=1).min() < 0.01 for p in back)
    # with them: the published spring and holder are still all there (a few vertices go where a prop joins)
    m = trimesh.load(built["stl"])
    back = np.column_stack([20 - m.vertices[:, 2], 15 - m.vertices[:, 0], m.vertices[:, 1] - 1.0])
    found = [np.abs(back - p).sum(axis=1).min() < 0.01 for p in r]
    assert np.mean(found) > 0.98   # 99.9 %: 5 of 3396 are gone


# What starts in mid-air on end, in print x, y: the probe, the height its underside starts at, the prop's gap below it.
UPPER = {
    "end wall": (-12.0, 4.0, 18.7, 0.25),   # its underside is mid-layer, so the gap is a layer and a bit
    "tube ear": (-9.9, 12.0, 18.0, 0.2),
    "spring loop": (4.425, 12.0, 17.0, 0.2),
}


@pytest.mark.parametrize("name", UPPER)
def test_each_upper_end_feature_has_a_prop_one_layer_under_it(built, bare, name):
    x, y, under, gap = UPPER[name]
    m, b = trimesh.load(built["stl"]), trimesh.load(bare["stl"])
    assert solid_at(m, x, y, under + 0.05)                 # the feature
    assert not solid_at(m, x, y, under - 0.05)             # air, one layer
    assert not solid_at(m, x, y, under - gap + 0.03)
    assert solid_at(m, x, y, under - gap - 0.03)           # the prop's top
    assert not solid_at(b, x, y, under - gap - 0.03)       # nothing there without it


def test_the_props_are_thin_and_leave_no_flat_overhang(built, bare):
    m, b = trimesh.load(built["stl"]), trimesh.load(bare["stl"])
    assert b.volume == pytest.approx(5153, abs=30)         # the part as used
    assert 450 < m.volume - b.volume < 650                 # mm3 of props: 558, 11 % of the part
    assert flat_spans(b) and not flat_spans(m)             # bare: the lower ear's head recess over the bed, 4.0 across
    assert solid_at(m, -8.2, 13.6, 0.4) and not solid_at(m, -8.2, 13.6, 0.9) and solid_at(m, -8.2, 13.6, 1.1)   # the puck under that recess
    # along the mid span the props cross nothing: the bare part's outline is all still there, and what is added stays 0.25 clear of it
    for z in (5.0, 10.0, 15.0):
        was, now = section(b, z), section(m, z)
        assert was.difference(now.buffer(0.01)).area < 0.01
        assert now.difference(was.buffer(0.25)).area == pytest.approx(now.area - was.area, abs=0.05)


def test_the_brush_trough_is_behind_the_back_jaw(built):
    m = trimesh.load(built["stl"])
    assert m.bounds[0][1] == pytest.approx(-20.8 + 1.3, abs=0.05)  # far wall: 7.8 to the jaw's back, 11 trough, 2 wall


def test_3mf_holds_one_named_object(built):
    model = zipfile.ZipFile(built["3mf"]).read("3D/3dmodel.model").decode()
    assert model.count("<object ") == 1
    assert 'name="nozzle-wiper"' in model
