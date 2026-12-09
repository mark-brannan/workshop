"""Nozzle camera sleeve and its bore gauge: bounding box, volume window, feature counts."""

import math
from pathlib import Path

import pytest
import trimesh
from shop.scad import build_scad, find_openscad

HERE = Path(__file__).parent
pytestmark = pytest.mark.skipif(find_openscad() is None, reason="openscad not found")


def _build(tmp_path_factory, name, stem):
    d = tmp_path_factory.mktemp(stem)
    (d / name).write_bytes((HERE / name).read_bytes())
    return trimesh.load(build_scad(d / name, d, stem, render=False)["stl"])


@pytest.fixture(scope="module")
def sleeve(tmp_path_factory):
    return _build(tmp_path_factory, "model.scad", "sleeve")


@pytest.fixture(scope="module")
def gauge(tmp_path_factory):
    return _build(tmp_path_factory, "part-gauge.scad", "gauge")


def test_sleeve_box_and_volume(sleeve):
    assert sleeve.is_watertight
    assert sleeve.extents == pytest.approx([15.8, 15.8, 22.0], abs=0.15)
    assert sleeve.bounds[0][2] == pytest.approx(0, abs=1e-6)
    ideal = math.pi * (15.8**2 - 5.8**2) / 4 * 22
    assert sleeve.volume == pytest.approx(ideal, rel=0.04)


def test_sleeve_has_one_through_bore(sleeve):
    # mid-height section: one outer circle and one bore circle, the bore 5.8 across
    sec = sleeve.section(plane_origin=[0, 0, 11], plane_normal=[0, 0, 1])
    widths = sorted(float(p[:, 0].max() - p[:, 0].min()) for p in sec.discrete)
    assert widths == pytest.approx([5.8, 15.8], abs=0.1)


def test_gauge_three_rings_with_graded_bores(gauge):
    rings = gauge.split(only_watertight=False)
    assert len(rings) == 3
    vols = sorted((r.volume for r in rings), reverse=True)  # biggest volume = smallest bore
    for v, clear in zip(vols, (0.2, 0.4, 0.6)):
        assert v == pytest.approx(math.pi * (11**2 - (5.4 + clear) ** 2) / 4 * 8, rel=0.04)
