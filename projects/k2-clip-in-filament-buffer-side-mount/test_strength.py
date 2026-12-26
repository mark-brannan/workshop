"""The buffer mount's clips, as first printed and as redrawn. ``uv run pytest -s`` prints the estimates; a weak answer
never fails here.

Before: the owner's own mesh, printed flat 2026-12-04, its clips square at the root; they snapped off at a layer line.
After: model.scad's print pose, turned 45 degrees, with root fillets. Flex: the hook's whole 4.5 reach, pencil, as the
buffer's width is not measured (README, Fits).
"""

import math
from pathlib import Path

import pytest
import trimesh
from shop.scad import build_scad, find_openscad
from shop.strength import Arm, Profile, check_arm, text

HERE = Path(__file__).parent
REACH, HOOK_UNDER, CLIP_T, FILLET_IN = 4.5, 25.0, 3.0, 1.0
X, Y = 19.93 + CLIP_T / 2, 23 + 5.0               # the front left clip's middle
LEAD = math.degrees(math.atan(REACH / 2.39))      # model.scad hook_rise: the ramp off the way the buffer comes in
SOLID = Profile.load("asa", infill=1.0)           # README: infill 100 %


def report(mesh, name, root, tip, bend, fillet):
    arm = Arm(f"clip, {name}, k2-clip-in-filament-buffer-side-mount", root, tip, bend, fillet=fillet, base="plate_edge")
    r = check_arm(mesh, arm, "ASA", SOLID, flex=REACH, lead=LEAD, ret=90)
    print("\n" + text(r))
    return r


@pytest.fixture(scope="module")
def before():
    mesh = trimesh.load(HERE / "ref_mount_body.stl")    # plate top at 5.0
    return report(mesh, "as first printed", (X, Y, 5.0), (X, Y, 5.0 + HOOK_UNDER), (-1, 0, 0), 0)


@pytest.fixture(scope="module")
def after(tmp_path_factory):
    if find_openscad() is None:
        pytest.skip("openscad not found")
    d = tmp_path_factory.mktemp("strength")
    src = (HERE / "model.scad").read_text().replace('breakaway_fins = "on"', 'breakaway_fins = "off"')
    (d / "model.scad").write_text(src)
    mesh = trimesh.load(build_scad(d / "model.scad", d, "mount", render=False)["stl"])
    c, lift = math.sqrt(0.5), (19.93 + 41 + 0.02 - 2.0) / math.sqrt(2)     # model.scad print_pose()

    def turned(x, y, z, up=lift):
        return (c * (x + z), y, c * (z - x) + up)

    return report(mesh, "redrawn", turned(X, Y, 2.5), turned(X, Y, 2.5 + HOOK_UNDER), turned(-1, 0, 0, 0), FILLET_IN)


def test_the_first_print_bent_across_its_layers_and_was_over(before):
    assert before.layers == "across" and before.where == "root" and before.governs.solid
    assert (before.governs.width, before.governs.thickness) == pytest.approx((10, 3), abs=0.35)
    assert 0.022 < before.strain < 0.034 and before.verdict == "OVER"
    assert 1 < before.break_load.value / 9.81 < 5           # kg at the hook: a weight to try
    assert before.corner >= 2.9


def test_the_redrawn_clip_is_better_and_still_over(before, after):
    assert after.layers == "between" and after.angle == pytest.approx(45, abs=0.1)
    assert after.break_load.value > before.break_load.value
    assert after.strain * after.corner < before.strain * before.corner
    assert after.verdict == "OVER" and after.where == "root"
