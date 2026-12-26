"""Does the drag chain link stand its snap? ``uv run pytest -s`` prints the estimate; a weak answer never fails here.

The wide end's cheek, 2.0 thick, stands off the floor's edge at x 16.5 to its free end at x 27.5 and bends along Y.
The link was printed in ASA-CF, floor down, as published (print-status.md).
"""

from pathlib import Path

import pytest
import trimesh

from shop.strength import Arm, check_arm, text

HERE = Path(__file__).parent
CHEEK = Arm("wide-end cheek, k2-drag-chain-link", (16.5, 1.0, 7.5), (27.5, 1.0, 7.5), (0, -1, 0),
            window=(4, 16))   # its wall taken as rigid, the cautious reading


@pytest.fixture(scope="module")
def link():
    m = trimesh.load(HERE / "ref_k2_chain_link_v2.stl")   # the published mesh model.scad places, unchanged
    m.apply_translation((9.25, -51.25, 0))                # its corner to the origin, as model.scad's link()
    return m


def _half(link, x, z):   # where the first cheek's inner face, and the pin's tip and root, stand in Y
    return [p[1] for d in link.section([1, 0, 0], [x, 0, 0]).discrete for p in d if abs(p[2] - z) < 6 and p[1] < 8]


def test_the_seated_link_holds_its_cheeks_half_a_millimetre_apart(link):
    inner, body = max(_half(link, 26, 7.5)), min(y for y in _half(link, 1, 7.5))
    flex = inner - body                                   # 13.5 gap, 14.0 body: 0.25 a side, README's 0.5 in all
    assert flex == pytest.approx(0.25, abs=0.02)
    r = check_arm(link, CHEEK, "ASA-CF", "asa-cf", flex=flex)
    print("\n" + text(r))
    assert r.layers == "along" and r.governs.solid and r.governs.thickness == pytest.approx(2.0, abs=0.02)
    assert 0.004 < r.strain < 0.009                       # against the in-plane limit
    assert r.verdict in ("WITHIN", "WITHIN ONCE", "UNSURE") and r.where in text(r)


def test_the_pins_must_pass_2_a_side_to_get_there(link):
    """The README's 0.5 is the seated squeeze. On the way in the pins, 17.5 over their tips, pass the 13.5 gap."""
    pin_tip, inner = min(_half(link, 5, 7.5)), max(_half(link, 26, 7.5))
    flex = inner - pin_tip
    assert flex == pytest.approx(2.0, abs=0.02)
    r = check_arm(link, CHEEK, "ASA-CF", "asa-cf", flex=flex)
    print("\nif the wide cheek gives all of it, the pin end none:\n" + text(r))
    assert 0.03 < r.strain < 0.07 and r.verdict == "OVER"
