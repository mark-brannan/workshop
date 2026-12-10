"""The mid-air warning: plastic with nothing under it that has no flat face to flag (a tip, a hung wedge, an island)."""

from pathlib import Path

import numpy as np
import pytest
import trimesh
from shapely.geometry import Polygon
from shop.hanging import hanging
from shop.scad import OpenSCAD, find_openscad

ROOT = Path(__file__).resolve().parents[1]


def profile(xz, depth=40.0):
    """A side profile drawn in x, z, run 40 mm along y: one closed solid."""
    m = trimesh.creation.extrude_triangulation(*_triangles(Polygon(xz)), depth)
    m.apply_transform(trimesh.transformations.rotation_matrix(1.5707963267948966, (1, 0, 0)))
    assert m.is_watertight
    return m


def _triangles(poly):
    """Vertices and faces of a polygon, without trimesh's optional triangulation engines."""
    import shapely
    tris = shapely.constrained_delaunay_triangles(poly).geoms
    pts = sorted({c for t in tris for c in t.exterior.coords[:3]})
    idx = {c: i for i, c in enumerate(pts)}
    faces = []
    for t in tris:
        a, b, c = (idx[q] for q in t.exterior.coords[:3])
        faces.append((a, b, c) if Polygon(t).exterior.is_ccw else (a, c, b))
    return np.array(pts), np.array(faces)


COLUMN = [(0, 0), (10, 0), (10, 25)]


def test_a_v_tip_under_an_arm_is_reported_at_its_lowest_edge_and_full_length():
    m = profile(COLUMN + [(25, 25), (30, 20), (35, 25), (40, 25), (40, 30), (0, 30)])
    (h,) = hanging(m)
    assert 20 < h["z"] < 20.5 and abs(h["length"] - 40) < 1


def test_a_sloped_face_whose_lowest_edge_hangs_is_reported():
    # the arm's underside slopes 45 down to its free end, which hangs 10 below the arm's root
    m = profile(COLUMN + [(30, 25), (40, 15), (40, 30), (0, 30)])
    (h,) = hanging(m)
    assert 15 < h["z"] < 15.5 and abs(h["length"] - 40) < 1


def test_an_island_is_reported():
    (h,) = hanging(island())
    assert 10 < h["z"] < 10.5 and h["x"][0] == 17.5


def test_a_45_degree_overhang_is_quiet():
    assert hanging(profile(COLUMN[:2] + [(10, 10), (30, 30), (0, 30)])) == []


def test_a_flat_overhang_is_left_to_the_overhang_check():
    assert hanging(profile(COLUMN + [(30, 25), (30, 30), (0, 30)])) == []


def test_a_shallow_slope_steps_off_the_layer_below_along_its_edge_and_is_quiet():
    assert hanging(profile(COLUMN[:2] + [(10, 10), (40, 15), (40, 20), (0, 20)])) == []


def island():
    return trimesh.util.concatenate([trimesh.creation.box((10, 10, 10), trimesh.transformations.translation_matrix((0, 0, 5))),
                                     trimesh.creation.box((5, 5, 5), trimesh.transformations.translation_matrix((20, 0, 12.5)))])


def test_line_width_is_a_parameter():
    assert hanging(island(), line=0.45) and hanging(island(), line=15, reach=20) == []   # a line wide enough reaches it


@pytest.mark.skipif(find_openscad() is None, reason="openscad not found")
def test_rear_exhaust_test_plate_starts_nothing_in_mid_air_but_the_vent_saddles_stops(tmp_path):
    # the bracket prints mouth down on a solid ramp, its inside face 45° from the lip: no layer of the plate starts on air
    # but the low edge of each vent saddle's stop, the shoulder the open lid lands on. The project's README lists it,
    # printed bare: "each saddle's shelf, 2 x 3.4 ... printed bare (rung 1)". Mouth down that face looks down 9° off
    # flat, too steep for the flat overhang check to take, so it shows here: one layer's start, no further from the
    # outlet's side wall than the saddle is long (vent_saddle, 3.4), one in each side wall, both at one height.
    stl = tmp_path / "plate.stl"
    r = OpenSCAD().run(ROOT / "projects/k2-rear-exhaust/part-test-plate.scad", stl)
    assert r.returncode == 0, r.stderr
    found = hanging(trimesh.load(stl))
    stops = [h for h in found if h["z_to"] == h["z"] and h["length"] <= 3.4 and h["reach"] <= 3.4]
    assert found == stops and len(stops) <= 2 and len({h["z"] for h in stops}) <= 1, found
