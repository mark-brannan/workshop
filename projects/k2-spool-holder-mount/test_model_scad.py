"""Tests for the spool holder mount: one closed body, the owner's shape kept, a fin comb under every hook."""

from pathlib import Path

import numpy as np
import pytest
import trimesh
from shop.scad import build_scad, find_openscad

HERE = Path(__file__).parent
pytestmark = pytest.mark.skipif(find_openscad() is None, reason="openscad not found")
HOOKS = [(25.18, 28), (25.18, 92), (55.68, 28), (55.68, 92)]  # (x, y) under each hook's flat underside at z 30


@pytest.fixture(scope="module")
def mesh(tmp_path_factory):
    d = tmp_path_factory.mktemp("mount")
    for f in ("model.scad", "ref_mount_body.stl", "ref_mount_tab.stl"):
        (d / f).write_bytes((HERE / f).read_bytes())
    return trimesh.load(build_scad(d / "model.scad", d, "mount", render=False)["stl"])


def hits(m, x, y, z0, z1):
    """Z of every surface crossed going down a vertical line at (x, y) from z1 to z0."""
    segs = trimesh.intersections.mesh_plane(m, [1, 0, 0], [x, 0, 0])
    zs = []
    for a, b in segs:
        if (a[1] - y) * (b[1] - y) < 0:
            z = a[2] + (b[2] - a[2]) * (y - a[1]) / (b[1] - a[1])
            if z0 < z < z1:
                zs.append(round(z, 2))
    return sorted(set(zs))


def test_one_closed_body_on_its_back_plate(mesh):
    assert mesh.is_watertight and len(mesh.split()) == 1  # the two overlapping shells are one body now
    assert np.allclose(mesh.extents, [60.93, 120.0, 33.33], atol=0.05)
    assert mesh.bounds[0][2] == pytest.approx(0, abs=1e-6)
    assert 40000 < mesh.volume < 41300  # mm3: the owner's 38,476 plus about 2,160 of fins


def test_a_fin_stands_under_every_hook(mesh):
    for x, y in HOOKS:
        # a fin's middle line runs from the plate (z 5) to the hook (z 30) with no surface between
        on_fin = hits(mesh, x, y, 4, 31)
        assert on_fin == [], (x, y, on_fin)


def test_between_fins_is_open_to_the_hook(mesh):
    for x, y in HOOKS:
        gap = hits(mesh, x - 0.5, y - 1.0, 4, 31)  # between the middle fin and its neighbour
        assert gap[:2] == pytest.approx([5, 30], abs=0.05), (x, y, gap)  # plate, then the hook's underside


def test_fins_stand_clear_of_the_clip_walls(mesh):
    for wall, side in ((22.93, 1), (57.93, -1)):
        for y in (28, 92):
            zs = hits(mesh, wall + side * 0.25, y, 6, 29)  # in the 0.5 gap: nothing until the hook
            assert zs == [], (wall, y, zs)
