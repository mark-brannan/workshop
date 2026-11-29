"""Tests for the nozzle wiper plate: bounding box, volume window, feature counts."""

import zipfile
from pathlib import Path

import numpy as np
import pytest
import trimesh
from shop.scad import build_scad, find_openscad

HERE = Path(__file__).parent
pytestmark = pytest.mark.skipif(find_openscad() is None, reason="openscad not found")
FILES = ("model.scad", "ref_k2_filament_wiper.stl")
MOUNT_VOL, SPRING_VOL = 2327, 2019  # mm3, Printables 1739044 as published


def _copy(d):
    for f in FILES:
        (d / f).write_bytes((HERE / f).read_bytes())


@pytest.fixture(scope="module")
def plate(tmp_path_factory):
    d = tmp_path_factory.mktemp("plate")
    _copy(d)
    return trimesh.load(build_scad(d / "model.scad", d, "plate", render=False)["stl"])


def test_the_mount_and_the_spring_on_the_bed(plate):
    parts = sorted(plate.split(only_watertight=False), key=lambda p: -p.volume)
    assert len(parts) == 2
    mount, spring = parts
    assert mount.is_watertight and spring.is_watertight
    assert mount.volume == pytest.approx(MOUNT_VOL, rel=0.01)
    assert spring.volume == pytest.approx(SPRING_VOL, rel=0.01)
    assert np.allclose(mount.extents, [16.7, 21.0, 20.0], atol=0.1)
    assert np.allclose(spring.extents, [15.36, 19.15, 20.0], atol=0.1)
    assert np.allclose(plate.extents, [28.16, 21.4, 20.0], atol=0.1)
    assert plate.bounds[0][2] == pytest.approx(0, abs=1e-6)
    assert np.allclose(plate.bounds.mean(axis=0)[:2], [0, 0], atol=0.1)  # centred on the bed


def test_both_shells_stand_on_the_bed_and_overlap_as_published(plate):
    mount, spring = sorted(plate.split(only_watertight=False), key=lambda p: -p.volume)
    assert mount.bounds[0][2] == pytest.approx(0, abs=1e-6)
    assert spring.bounds[0][2] == pytest.approx(0, abs=1e-6)
    # Published X is up: the mount's tall end stop (1.3 thick) is the only thing past the spring in +Y, and it is on the bed.
    stop = mount.vertices[mount.vertices[:, 1] > mount.bounds[1][1] - 0.01]
    assert stop[:, 2].min() == pytest.approx(0, abs=1e-6)
    assert stop[:, 2].max() == pytest.approx(1.3, abs=0.01)
    # The shells are one piece once sliced: the spring's foot runs 0.2 into the mount's plate.
    def band(m):  # the 3.9 thick slab the foot and the plate share, faces included
        return m.vertices[np.abs(m.vertices[:, 0] + 0.671) < 1.96]

    assert band(spring)[:, 1].max() - band(mount)[:, 1].min() == pytest.approx(0.2, abs=0.01)


def test_3mf_holds_the_spring_and_the_mount_as_two_named_objects(tmp_path):
    _copy(tmp_path)
    tmf = build_scad(tmp_path / "model.scad", tmp_path, "plate", render=False, threemf=True)["3mf"]
    model = zipfile.ZipFile(tmf).read("3D/3dmodel.model").decode()
    assert model.count("<object ") == 2
    assert model.count("<item ") == 2
    assert 'name="wiper-spring"' in model and 'name="wiper-mount"' in model
