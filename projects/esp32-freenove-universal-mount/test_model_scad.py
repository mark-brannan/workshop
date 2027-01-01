"""Tests for the ESP32 breakout mount: bounding box, volume window, feature counts."""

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


def test_four_standoffs_with_blind_insert_holes(base):
    checks.four_standoffs_with_blind_holes(base, P, P["insert_d"], P["insert_depth"])


def test_standoff_clears_back_of_board_and_fits_m3(base):
    assert H >= 5 and P["insert_d"] >= 2.5 and P["standoff_d"] - P["insert_d"] >= 3.0


def test_hole_spacing_matches_calipers():
    # outside-edge readings 84.4 x 80.2 and diagonal 115.2 holes 3.1-3.3 (plastic caliper); the diagonal only weakly fixes d, so take the middle
    d = 3.2
    assert np.isclose(P["hole_dx"], 84.4 - d, atol=0.05) and np.isclose(P["hole_dy"], 80.2 - d, atol=0.05)
    assert np.isclose(np.hypot(P["hole_dx"], P["hole_dy"]) + d, 115.2, atol=0.15)


def test_four_countersunk_clip_holes_through_the_plate(base):
    checks.four_countersunk_clip_holes(base)


def test_clips_seat_on_the_back_and_their_holes_line_up_with_the_plate(base, tmp_path):
    checks.clips_seat_and_line_up(base, tmp_path)
