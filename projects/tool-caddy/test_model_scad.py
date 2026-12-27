"""Tool caddy long layout: massing study bounds (mm)."""
from pathlib import Path

import pytest
import pyvista as pv

STL = Path(__file__).parent / "out" / "tool-caddy_scad.stl"


def test_bounds_and_volume():
    m = pv.read(STL)
    x0, x1, y0, y1, z0, z1 = m.bounds
    assert (x1 - x0, y1 - y0) == (pytest.approx(451.6, abs=0.1), pytest.approx(191.6, abs=0.2))
    assert 115 < z1 < 130
    assert 700_000 < m.volume < 850_000


@pytest.mark.parametrize("along, driver, bore", [(20, 5, 5.5), (72, 4, 4.5)])
def test_thin_driver_bores(along, driver, bore):
    """A line across each riser, just under the drivers' axis, meets 14 bores with a driver loose in each.

    Loads: gravity along the driver, blocked by the footboard; sideways, blocked by the trough; lift-out, free by design.
    """
    m = pv.read(STL)
    k = 0.5**0.5
    y, z = 91 + 9 * k + along * k, 3 + 9 * k + 0.5 + along * k - 0.2
    hits, _ = m.ray_trace((-5, y, z), (98, y, z))
    xs = sorted(p[0] for p in hits)
    assert len(xs) == 2 + 14 * 4  # the wall's two ends, then bore, driver, driver, bore
    for i in range(14):
        b0, d0, d1, b1 = xs[1 + 4 * i : 5 + 4 * i]
        assert (b1 - b0, d1 - d0) == (pytest.approx(bore, abs=0.05), pytest.approx(driver, abs=0.05))
        if i:
            assert b0 - prev >= 0.45  # one line width of wall between neighbours
        prev = b1
