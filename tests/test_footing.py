"""The footing warning: a tall bar on a narrow keel tips; the same bar on a wide foot, or a short one, stands."""

from shapely.geometry import box
from shop.footing import tips


def keel(width, length=100):
    return box(0, 0, length, width)


def test_tall_bar_on_a_narrow_keel_tips():
    assert tips(keel(3), 16)


def test_one_wide_spot_does_not_stand_a_long_keel():
    assert tips(keel(3).union(box(60, -4, 70, 7)), 16)


def test_wide_foot_stands():
    assert not tips(keel(8), 16)


def test_short_part_on_a_narrow_foot_stands():
    assert not tips(keel(3), 5)
