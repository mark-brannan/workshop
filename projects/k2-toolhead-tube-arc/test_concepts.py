"""The three concepts are drawn as described: under the lid, solid, and with the radii the README quotes."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
import bend  # noqa: E402
import concepts  # noqa: E402


def test_radii_the_readme_quotes():
    assert bend.guided_radius(40) == pytest.approx(28.5)
    assert bend.guided_radius(40, sunk=True) == pytest.approx(41.5)
    assert bend.guided_radius(53) == pytest.approx(41.5)


def test_free_tube_is_tighter_when_long():
    cut_right, long = (bend.free_tube(40, concepts.CLIP_X, n)[1] for n in (concepts.FREE_LEN, concepts.LONG_LEN))
    assert cut_right == pytest.approx(26.7, abs=1)
    assert long == pytest.approx(12.2, abs=1.5)


@pytest.mark.parametrize("sunk", [False, True])
def test_guide_is_one_solid_under_the_lid(sunk):
    g = concepts.guide(sunk)
    assert g.is_watertight and g.body_count == 1
    assert 9_000 < g.volume < 25_000
    assert g.bounds[1][2] == pytest.approx(concepts.HEADROOM - bend.LID_AIR, abs=0.1)
