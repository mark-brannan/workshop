"""The checks the three ESP32 breakout DIN mounts share. Each takes the built mesh and the model's numbers."""

import re
from pathlib import Path

import numpy as np
import pytest
import trimesh
from shop.testing import ray_hits, seated_overlap

HERE = Path(__file__).parent
CLIPS = (HERE / "din_mount.scad").read_text()


def clip_list(name: str) -> list[float]:
    return [float(v) for v in re.search(name + r"\s*=\s*\[([^\]]*)\]", CLIPS).group(1).split(",")]


def hits(mesh, x, y, down=True):
    z, dz = (50, -1) if down else (-50, 1)
    return ray_hits(mesh, (x, y, z), (0, 0, dz))


def bounds_and_watertight(base, P):
    L, W, TOP = P["plate_l"], P["plate_w"], P["plate_t"] + P["standoff_h"]
    assert base.is_watertight
    assert np.allclose(base.bounds, [[-L / 2, -W / 2, 0], [L / 2, W / 2, TOP]], atol=0.02)


def four_standoffs_with_blind_holes(base, P, bore_d, bore_depth):
    top = P["plate_t"] + P["standoff_h"]
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * P["hole_dx"] / 2, sy * P["hole_dy"] / 2
            h = hits(base, x, y)
            # rim-less first hit is the bottom of the hole, inside the plate
            assert np.isclose(h[0][2], top - bore_depth, atol=0.02)
            assert top - bore_depth > 0.5  # never breaks through the underside
            # the standoff body is there, off-axis
            assert np.isclose(hits(base, x + bore_d / 2 + 0.5, y)[0][2], top, atol=0.02)


def four_countersunk_clip_holes(base):
    xs, ys = clip_list("clip_xs"), clip_list("clip_ys")
    assert len(xs) * len(ys) == 4
    assert abs(ys[0] - ys[1]) == pytest.approx(51, abs=0.01)  # clip span across the rail
    for x in xs:
        for y in ys:
            assert hits(base, x, y) == [] and len(hits(base, x + 2.5, y)) > 0  # open through the shank; solid just beside it


CLIP_STL = HERE.parent / "din-rail-psu-mount" / "ref_din_clip_heat_insert.stl"
# the clip turned, not mirrored: its x (hook 5, latch 56) along -Y, its flat face on the plate's back, body toward the rail
HOOK_OFFSET = 5  # the clip's hook sits this far past its first hole row
CLIP_PLACE = "multmatrix([[0,-1,0,{x}],[-1,0,0,{y}],[0,0,-1,0],[0,0,0,1]])"


def clips_seat_and_line_up(base, tmp_path):
    clip = trimesh.load(CLIP_STL)
    clip_ys = clip_list("clip_ys")
    clip_y = clip_ys[0] + HOOK_OFFSET
    for x in clip_list("clip_xs"):
        assert seated_overlap(tmp_path, base, clip, CLIP_PLACE.format(x=x, y=clip_y)) < 0.01
        # a clip seated one plate-thickness off the face, or the wrong way round, would not touch: it must touch the back
        placed = clip.copy()
        placed.apply_transform([[0, -1, 0, x], [-1, 0, 0, clip_y], [0, 0, -1, 0], [0, 0, 0, 1]])
        assert np.isclose(placed.bounds[1][2], 0, atol=0.02)
        for y in clip_ys:  # the plate's screw holes land on the clip's insert holes: open all the way down through both
            assert ray_hits(placed, (x, y, 20), (0, 0, -1)) == [] or ray_hits(placed, (x, y, 20), (0, 0, -1))[0][2] < 0.01
            assert len(ray_hits(placed, (x + 2.5, y, 20), (0, 0, -1))) > 0
