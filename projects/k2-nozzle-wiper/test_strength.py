"""What pulls the brush holder off its two cleats? ``uv run pytest -s`` prints the estimate; a weak answer never fails here.

The joint is part-bare.scad's as drawn today. The print of 2026-12-13 was another joint: a 2.0 overlap, 0.2 slip, and a
lower cleat leaning the other way, so it could not climb out along both (README, "The lower cleat flipped"). The hooks are cut from the meshes, each turned to its print pose: the mount on
its end, the holder 45 degrees about Y (README, Print).
"""

import math
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest
import trimesh
from shapely import affinity
from shapely.geometry import box
from shop.strength import G, Arm, check_arm, check_joint, text
from shop.thinwall import section

HERE = Path(__file__).parent
pytestmark = pytest.mark.skipif(shutil.which("openscad") is None, reason="no openscad on this box")
ASA = 1.1e-3          # g/mm3, profiles/asa.json filament_density
BRUSH = 10.0          # g, a guess: the brush has not been weighed
Y_TO_Z = trimesh.transformations.rotation_matrix(math.pi / 2, (1, 0, 0))
TILT = trimesh.transformations.rotation_matrix(math.pi / 4, (0, 1, 0))


@pytest.fixture(scope="module")
def parts(tmp_path_factory):
    d = tmp_path_factory.mktemp("strength")
    for p in ("mount", "brush"):
        subprocess.run(["openscad", "-q", "--backend=manifold", "-D", f'piece="{p}"', "-o", str(d / f"{p}.stl"),
                        str(HERE / "part-bare.scad")], check=True)
    return trimesh.load(d / "mount.stl"), trimesh.load(d / "brush.stl")


def _xz(mesh, y):      # a cut square to the slide axis, x and z kept
    m = mesh.copy()
    m.apply_transform(Y_TO_Z.T)   # y to -z, z to y
    return section(m, -y)


def _turned(turn, root, tip, bend):
    return [tuple(turn[:3, :3] @ np.array(p, float)) for p in (root, tip, bend)]


@pytest.fixture(scope="module")
def joint(parts):
    mount, holder = parts
    m, h = _xz(mount, 2.0), _xz(holder, 2.0)
    strip = m.intersection(box(2.001, -9, 9, 0))                     # the upper cleat, proud of the screw plate
    x0, z0, x1, z1 = strip.bounds
    overlap = x1 - x0
    top = sorted((p for p in strip.exterior.coords[:-1]), key=lambda p: p[1] - p[0])[-2:]   # its upper flank's two ends
    flank = math.degrees(math.atan2(abs(top[0][1] - top[1][1]), abs(top[0][0] - top[1][0])))
    # up and out along both leans, from just off the seat until it is clear: nothing in the way
    free = all(m.intersection(affinity.translate(h, t, t)).area < 0.02 for t in (0.05, 0.5, 1, 2, 3, 6))
    held = m.intersection(affinity.translate(h, 0.5, 0)).area > 0.5   # straight out: it catches
    assert held
    root = z1                                                          # the tongue behind the cleat hangs from here
    tongue = _turned(TILT, (x0 + overlap / 2, 10, root), (x0 + overlap / 2, 10, root - overlap / 2), (1, 0, 0))
    lip = _turned(Y_TO_Z, (x0, 10, (z0 + z1) / 2), (x0 + overlap / 2, 10, (z0 + z1) / 2), (0, 0, -1))
    hm, mm = holder.copy(), mount.copy()
    hm.apply_transform(TILT)
    mm.apply_transform(Y_TO_Z)
    hooks = [
        check_arm(hm, Arm("holder's tongue", *tongue, window=(overlap - 0.02, 20)), "ASA", "asa"),
        check_arm(mm, Arm("mount's cleat", *lip, window=(2 * overlap + 2, 20)), "ASA", "asa"),
    ]
    weight = (holder.volume * ASA + BRUSH) / 1000 * G
    r = check_joint("brush holder on its two cleats, k2-nozzle-wiper", hooks, flank, overlap, weight, free)
    print("\n" + text(r))
    return r


def test_the_holder_climbs_off_its_cleats_on_weight_and_friction_alone(joint):
    assert joint.opens_freely and joint.flank == pytest.approx(45, abs=0.5) and joint.overlap == pytest.approx(3, abs=0.02)
    assert 0.1 < joint.free_pull.value < 1.5                # N: a finger's push
    assert "weight and friction" in text(joint) and joint.sensitive_to.startswith("friction")
    assert joint.locks_at == pytest.approx(1.0, abs=0.02)


def test_the_hooks_themselves_are_hundreds_of_times_stronger(joint):
    assert joint.held_pull.value > 100 * joint.free_pull.value
    assert joint.weakest.arm.name in text(joint)
