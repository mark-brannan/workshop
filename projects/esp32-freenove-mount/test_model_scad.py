"""Tests for the ESP32 breakout mount: bounding box, volume window, feature counts."""

from pathlib import Path

import numpy as np
import pytest
import trimesh
from shop.scad import build_scad, find_openscad
from shop.testing import load_model, scad_params

HERE = Path(__file__).parent
pytestmark = pytest.mark.skipif(find_openscad() is None, reason="openscad not found")
checks = load_model(HERE / "din_mount.scad", "din_mount_checks")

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
    # short side: outside edge to outside edge 72.3, inside edge to inside edge 65.4 -> holes 3.45, centres 68.85
    # long side: from the inside-edge diagonal 103 (+ one hole = centre diagonal)
    d = (72.3 - 65.4) / 2
    assert np.isclose(P["hole_dy"], (72.3 + 65.4) / 2, atol=0.01)
    assert np.isclose(np.hypot(P["hole_dx"], P["hole_dy"]) - d, 103.0, atol=0.15)
    # holes sit about 1 mm in from the 87 x 75 board's edges (owner, by eye)
    for span, edge in ((P["hole_dx"], 87), (P["hole_dy"], 75)):
        assert 0.7 < (edge - span - d) / 2 < 1.6


def test_four_countersunk_clip_holes_through_the_plate(base):
    checks.four_countersunk_clip_holes(base)


def test_clips_seat_on_the_back_and_their_holes_line_up_with_the_plate(base, tmp_path):
    checks.clips_seat_and_line_up(base, tmp_path)
