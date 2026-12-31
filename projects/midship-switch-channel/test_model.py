"""Switch channel: the net list is the one in symphony's nav-light-controller.md, copper carries the pump, parts clear."""

from itertools import combinations
from pathlib import Path

from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union
from shop.testing import load_model

m = load_model(__file__)
B = m.build()
AT = {(q[0], q[1]): q for q in B["pads"]}


def on(net):
    return {f"{q[0]}.{q[1]}" for q in B["pads"] if q[2] == net}


def test_net_list():
    assert on("+12V") == {"J1.1", "Q1.3", "R1.1", "D1.1"}                  # source; the zener's cathode is at the source
    assert on("GATE") == {"Q1.1", "R1.2", "D1.2", "R2.2"}
    assert on("COL") == {"U1.4", "R2.1"}
    assert on("OUT") == {"Q1.2", "J2.2", "D8.1"}                           # flyback cathode on the switched side
    assert on("GPIO") == {"J3.1", "R3.1", "R4.1"} and on("LED") == {"R3.2", "U1.1"}
    assert on("GND") == {"J1.2", "J2.1", "J3.2", "U1.2", "U1.3", "R4.2", "D8.2"}


def test_each_net_is_one_piece():
    for net in m.NETS:
        shapes = {lay: unary_union([LineString([a, c]).buffer(w / 2) for n, a, c, w, la in B["tracks"] if n == net and la == lay]) for lay in ("F.Cu", "B.Cu")}
        pieces = [g for s in shapes.values() if not s.is_empty for g in getattr(s, "geoms", [s])]
        pads = [Point(q[3], q[4]) for q in B["pads"] if q[2] == net]
        seen, todo = {0}, [0]
        while todo:
            i = todo.pop()
            new = {j for g in pieces if g.contains(pads[i]) for j in range(len(pads)) if g.contains(pads[j])} - seen
            seen |= new
            todo += new
        assert len(seen) == len(pads), net


def test_power_tracks_carry_the_pump():
    """IPC-2221, outer 1 oz copper, 10 C rise: 3.5 A, the pump's label."""
    for net, _, _, w, _ in B["tracks"]:
        if w >= m.NECK:
            mil2 = w / 0.0254 * 1.378
            assert 0.048 * 10 ** 0.44 * mil2 ** 0.725 >= 3.5
    assert min(w for n, _, _, w, _ in B["tracks"] if n == "OUT") == m.NECK


def test_parts_clear_each_other_and_the_screw_heads():
    body = {"J1J2": box(-10.16, 9.35, 10.16, 19.25), "J3": box(-5.08, -29.25, 5.08, -19.35), "Q1": box(-5, -1.25, 5, 3.35),
            "U1": box(-3.2, -15.3, 3.2, -10.7), "R1": box(-3.15, -5.65, 3.15, -3.35), "D1": box(-2, -8.4, 2, -6.6), "R4": box(-3.15, -18.75, 3.15, -16.45),
            "R2": box(7.85, -13.6, 10.15, -7.2), "R3": box(-10.15, -15.7, -7.85, -9.3), "D8": box(10.1, -0.1, 15.3, 9.35)}
    body |= {f"H{i}": Point(x, y).buffer(2.8) for i, (x, y) in enumerate(m.HOLES)}
    for (a, g), (b, h) in combinations(body.items(), 2):
        assert g.intersection(h).area < 0.1, (a, b)
    x0, y0, x1, y1 = m.OUTLINE
    assert all(box(x0, y0, x1, y1).contains(g) for g in body.values())


def test_committed_board_matches_model():
    assert (Path(__file__).parent / "out" / f"{m.NAME}.kicad_pcb").read_text() == m.one.to_kicad(B)
