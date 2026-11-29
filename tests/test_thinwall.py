"""The thin-wall warning: a wall that narrows under one line at a corner is reported; a full wall is not."""

from shapely.geometry import Point, box
from shop.thinwall import thin_spots_2d


def tray(inside_r: float, outside_r: float = 6, wall: float = 2, size: float = 40):
    """A square tray's wall in plan: rounded outside, the inside corners rounded to inside_r (0 is square)."""
    outer = box(0, 0, size, size).buffer(-outside_r).buffer(outside_r)
    inner = box(wall, wall, size - wall, size - wall)
    if inside_r:
        inner = inner.buffer(-inside_r).buffer(inside_r)
    return outer.difference(inner)


def test_square_inside_corner_in_a_rounded_outside_corner_is_a_neck():
    spots = thin_spots_2d(tray(0))
    assert len(spots) == 4 and all(s["kind"] == "neck" for s in spots)
    assert all(abs(s["width"] - 0.34) < 0.05 for s in spots)  # 6 - 4 * sqrt(2)


def test_inside_fillet_of_outside_radius_less_wall_is_quiet():
    assert thin_spots_2d(tray(4)) == []


def test_sharp_outside_corners_alone_are_quiet():
    assert thin_spots_2d(box(0, 0, 20, 20).difference(box(2, 2, 18, 18))) == []


def test_fin_thinner_than_a_line_is_a_sliver():
    (s,) = thin_spots_2d(box(0, 0, 20, 20).union(box(20, 9, 25, 9.3)))
    assert s["kind"] == "sliver" and abs(s["width"] - 0.3) < 0.05


def test_one_line_web_is_quiet():
    assert thin_spots_2d(box(0, 0, 20, 20).union(box(20, 9, 25, 9.45)).union(Point(30, 9.2).buffer(5))) == []
