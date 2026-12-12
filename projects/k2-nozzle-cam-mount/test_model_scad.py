"""Nozzle camera mount remix and its bore gauge: bounding box, volume window, feature counts, the head's path."""

import math
import zipfile
from pathlib import Path

import numpy as np
import pytest
import trimesh
from shop.scad import build_scad, find_openscad
from shop.testing import ray_hits

HERE = Path(__file__).parent
REF = "ref_nocarto_v2.stl"   # Printables 1268383, no-Cartographer V2, debris shells dropped
REF_VOL = 17000.6            # mm3
pytestmark = pytest.mark.skipif(find_openscad() is None, reason="openscad not found")

# The author's cradle axis and the tube, as model.scad
TILT = math.atan(0.0775)
U = np.array([0.0, math.cos(TILT), math.sin(TILT)])          # along the axis, pointing back
FRONT = np.array([-0.04, 21.4, 8.41 + (21.4 - 13) * 0.0775])  # the tube's front centre
BORE, OD, LEN = 5.8, 9.0, 40.0
NOZZLE_Y = -8.5              # pencil estimate, README


def _at(s):
    """Point on the axis s mm behind the tube's front."""
    return FRONT + s * U


def _build(tmp_path_factory, name, stem, files=(), **kw):
    d = tmp_path_factory.mktemp(stem)
    for f in (name, *files):
        (d / f).write_bytes((HERE / f).read_bytes())
    return build_scad(d / name, d, stem, render=False, **kw)


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    return _build(tmp_path_factory, "model.scad", "mount", (REF,), threemf=True)


@pytest.fixture(scope="module")
def mount(built):
    return trimesh.load(built["stl"])


@pytest.fixture(scope="module")
def gauge(tmp_path_factory):
    return trimesh.load(_build(tmp_path_factory, "part-gauge.scad", "gauge")["stl"])


def test_reference_mesh_is_closed_and_as_published():
    ref = trimesh.load(HERE / REF)
    assert ref.is_watertight
    assert ref.volume == pytest.approx(REF_VOL, rel=0.001)
    assert np.allclose(ref.extents, [51.0, 42.8, 67.0], atol=0.05)
    # nothing of the author's mount lies behind the board plate, where the tube runs
    assert ref.bounds[1][1] < 24.5


def test_one_closed_body_box_and_volume(mount):
    assert mount.is_watertight
    assert len(mount.split(only_watertight=False)) == 1
    lo, hi = mount.bounds
    assert lo == pytest.approx([-25.54, -18.4, 4.59], abs=0.1)   # the tube dips 0.1 under the plate's foot
    back = _at(LEN)
    assert hi[1] == pytest.approx(back[1] + OD / 2 * math.sin(TILT), abs=0.1)
    assert hi[2] == pytest.approx(71.7, abs=0.05)
    # the author's mount plus ~37 mm of tube behind the plate, less the slits, groove and lead-in
    tube_behind = math.pi / 4 * (OD**2 - BORE**2) * (LEN - 3.0)
    assert mount.volume == pytest.approx(REF_VOL + tube_behind, rel=0.03)


def test_head_path_is_clear_from_the_cradle_mouth_to_the_tube_end(mount):
    # the axis and four lines on the head's surface (5.4 dia), from lens 15 mm off the nozzle to past the back
    start = s0 = -15.0
    for dx, dz in [(0, 0), (2.7, 0), (-2.7, 0), (0, 2.6), (0, -2.6)]:
        o = _at(start) + np.array([dx, 0, dz * math.cos(TILT)])
        hits = [h for h in ray_hits(mount, o, U) if np.dot(np.array(h) - _at(s0), U) < LEN + 0.5]
        assert hits == [], (dx, dz, hits)


def test_tube_wall_slits_and_tie_groove(mount):
    side, up = np.array([1.0, 0, 0]), np.array([0, -math.sin(TILT), math.cos(TILT)])
    radii = lambda s, d: [round(float(np.linalg.norm(np.array(h) - _at(s))), 1) for h in ray_hits(mount, _at(s), d)]
    assert radii(25, side) == pytest.approx([BORE / 2, OD / 2], abs=0.1)        # plain tube
    assert radii(25, up) == pytest.approx([BORE / 2, OD / 2], abs=0.1)
    assert radii(LEN - 6, side) == []                                          # the slits open both sides
    assert radii(LEN - 4, up) == pytest.approx([BORE / 2, OD / 2 - 0.5], abs=0.1)   # groove floor under the tie


def test_lens_flush_at_30_from_the_nozzle_estimate():
    assert np.linalg.norm(FRONT - np.array([-0.04, NOZZLE_Y, 8.41 + (NOZZLE_Y - 13) * 0.0775])) == pytest.approx(30, abs=0.2)


def test_3mf_holds_one_named_object(built):
    xml = zipfile.ZipFile(built["3mf"]).read("3D/3dmodel.model").decode()
    assert xml.count("<object ") == 1
    assert 'name="nozzle-cam-mount-nocarto"' in xml


def test_gauge_three_rings_of_the_tube_section(gauge):
    rings = sorted(gauge.split(only_watertight=False), key=lambda r: r.bounds[0][0])
    assert len(rings) == 3
    for r, clear in zip(rings, (0.2, 0.4, 0.6)):
        bore = 5.4 + clear
        assert r.extents[2] == pytest.approx(8, abs=0.01)
        assert r.extents[0] == pytest.approx(bore + 3.2, abs=0.05)
        assert r.volume == pytest.approx(math.pi / 4 * ((bore + 3.2) ** 2 - bore**2) * 8, rel=0.02)
