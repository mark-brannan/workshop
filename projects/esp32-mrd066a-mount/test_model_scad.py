"""Tests for the MRD066A ESP32 terminal-adapter mount: bounding box, volume window, feature counts."""

from pathlib import Path

import numpy as np
import pytest
import trimesh
from shop.scad import build_scad, find_openscad
from shop.testing import load_model, scad_params

HERE = Path(__file__).parent
pytestmark = pytest.mark.skipif(find_openscad() is None, reason="openscad not found")
checks = load_model(HERE.parent / "esp32-freenove-mount" / "din_mount.scad", "din_mount_checks")

P = scad_params(HERE / "model.scad")
H = P["standoff_h"]


@pytest.fixture(scope="module")
def base(tmp_path_factory):
    d = tmp_path_factory.mktemp("esp")
    return trimesh.load(build_scad(HERE / "model.scad", d, "base", render=False)["stl"])


def test_bounds_and_watertight(base):
    checks.bounds_and_watertight(base, P)


def test_four_standoffs_with_blind_pilot_holes(base):
    checks.four_standoffs_with_blind_holes(base, P, P["pilot_d"], P["pilot_depth"])


def test_standoff_clears_back_of_board_and_fits_m3(base):
    assert H >= 5 and 1.5 <= P["pilot_d"] <= 2.0 and P["standoff_d"] - P["pilot_d"] >= 2.5


def test_hole_spacing_matches_calipers():
    # holes 2.2; inside edge to inside edge 56.4 (short, X) and 70.7 (long, Y); centres = inside + one hole
    d = 2.2
    assert np.isclose(P["hole_dx"], 56.4 + d, atol=0.01)
    assert np.isclose(P["hole_dy"], 70.7 + d, atol=0.01)
    # the inside-edge diagonal 91.4 is an independent check on both
    assert abs(np.hypot(P["hole_dx"], P["hole_dy"]) - d - 91.4) < 0.2
    # board 63 x 77: holes land inside the board, edge margin 0.5 to 1.2 (owner said ~0.5 by eye)
    for span, edge in ((P["hole_dx"], 63), (P["hole_dy"], 77)):
        assert 0.5 <= (edge - span - d) / 2 < 1.3


def test_four_countersunk_clip_holes_through_the_plate(base):
    checks.four_countersunk_clip_holes(base)


def test_clips_seat_on_the_back_and_their_holes_line_up_with_the_plate(base, tmp_path):
    checks.clips_seat_and_line_up(base, tmp_path)
