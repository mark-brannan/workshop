"""Tests for the wedge-clamp variant: two bodies named, bounding boxes, volume windows, the clamp's two screw holes."""

import zipfile
from pathlib import Path

import pytest
import trimesh
from shop.scad import build_scad, find_openscad

HERE = Path(__file__).parent
pytestmark = pytest.mark.skipif(find_openscad() is None, reason="openscad not found")


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    d = tmp_path_factory.mktemp("wedge")
    for f in ("model.scad", "part-wedge-clamp.scad", "ref_mount.stl", "ref_spring.stl"):
        (d / f).write_bytes((HERE / f).read_bytes())
    return build_scad(d / "part-wedge-clamp.scad", d, "wedge", render=False, threemf=True)


@pytest.fixture(scope="module")
def bodies(built):
    m = trimesh.load(built["stl"], force="mesh")
    parts = sorted(m.split(only_watertight=False), key=lambda b: b.bounds[0][0])
    return parts


def test_two_bodies_named(built, bodies):
    assert len(bodies) == 2
    with zipfile.ZipFile(built["3mf"]) as z:
        model = next(n for n in z.namelist() if n.endswith(".model"))
        text = z.read(model).decode()
    assert 'name="nozzle-wiper-wedge"' in text and 'name="brush-clamp"' in text


def test_closed(bodies):
    assert all(b.is_watertight for b in bodies)


def test_mount_size(bodies):
    ext = bodies[0].extents
    assert ext[2] == pytest.approx(20.0, abs=0.1)   # along the lip, the bed-side wall on the bed
    assert 7.0 < bodies[0].volume / 1000 < 10.0


def test_clamp(bodies):
    c = bodies[1]
    assert c.extents[2] == pytest.approx(40.2, abs=0.1)   # on its end: the head's length less 0.2 at the jaw
    assert 0.9 < c.volume / 1000 < 1.6
    assert c.euler_number == -2   # two screw holes through the foot
