"""Display board: right net on every hole, nets apart, and a fit against the printed tier it stands beside."""

import re
from itertools import combinations
from pathlib import Path

import pytest
from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union
from shop.testing import load_model

m = load_model(__file__)
B, P = m.build(), m.Params()
TIER = (Path(__file__).parents[1] / "halmet-enclosure-mount" / "part-tier-row.scad").read_text()


def tier(name):
    return float(re.search(rf"(?<!\w){name}\s*=\s*([-\d.]+)", TIER)[1])


TM_Y = [float(v) for v in re.search(r"tm_y\s*=\s*\[([^\]]+)\]", TIER)[1].split(",")]


def row(ref):
    return sorted((q for q in B["pads"] if q[0] == ref and q[2]), key=lambda q: q[3])


def copper(layer):
    out = [(n, LineString([a, b]).buffer(w / 2)) for n, a, b, w, lay in B["tracks"] if lay == layer]
    return out + [(q[2], box(q[3] - q[5] / 2, q[4] - q[6] / 2, q[3] + q[5] / 2, q[4] + q[6] / 2)) for q in B["pads"] if q[2]]


def test_header_rows_match_the_tier():
    centres = [sum(q[3] for q in row(ref)) / 4 for ref in ("J1", "J2")]
    assert centres[1] - centres[0] == pytest.approx(TM_Y[1] - TM_Y[0])
    for ref in ("J1", "J2"):
        assert {round(b[3] - a[3], 6) for a, b in zip(row(ref), row(ref)[1:])} == {2.54}


def test_every_hole_carries_its_net():
    assert [q[2] for q in row("J1")] == ["GND", "VCC", "DIO1", "CLK"]      # from the wall; CLK is the top of the display
    assert [q[2] for q in row("J2")] == ["GND", "VCC", "DIO2", "CLK"]
    assert [q[2] for q in row("J3")] == ["VCC", "GND", "DIO1", "CLK", "DO", "DIO2"] and list(m.RIBBON) == [1, 3, 5, 7, 11, 19]
    assert [q[2] for q in row("J4")] == [q[2] for q in row("J5")] == ["GND", "DO", "VCC"]
    assert [q[2] for q in row("R1")] == ["VCC", "DO"]


def test_ribbon_map_agrees_with_the_enclosures_wiring_table():
    t = (Path(__file__).parents[1] / "halmet-enclosure-mount" / "README.md").read_text()
    pin = lambda name: int(re.search(rf"^\| {re.escape(name)} \| GPIO 2x10, (\d+)", t, re.M)[1])
    own = (Path(__file__).parent / "README.md").read_text()
    printed = re.findall(r"^\| \**(\d+)\** \| \**(\d+)\** \| \w+ \|", own, re.M)
    net = m.WIRES
    assert {m.RIBBON[int(h)]: int(w) for h, w in printed} == net
    assert net["VCC"] == pin("Display board VCC") and net["GND"] == pin("Display board GND")
    assert net["CLK"] == pin("TM1637 CLK, both displays") and net["DO"] == pin("Flame sensors DO, in the case and outside")
    assert net["DIO1"] == pin("TM1637 DIO, RPM display") and net["DIO2"] == pin("TM1637 DIO, hours display")


def test_each_net_is_one_piece_and_nets_stay_apart():
    layers = {lay: copper(lay) for lay in ("F.Cu", "B.Cu")}
    for lay, shapes in layers.items():
        for (n1, g1), (n2, g2) in combinations(shapes, 2):
            assert n1 == n2 or g1.distance(g2) >= 0.18, (lay, n1, n2)
    for net in m.NETS:      # pads are plated through, so they join the layers
        pads = [Point(q[3], q[4]) for q in B["pads"] if q[2] == net]
        group, todo = {0}, [0]
        pieces = [g for lay in layers.values() for g in getattr(unary_union([s for n, s in lay if n == net]), "geoms", [unary_union([s for n, s in lay if n == net])])]
        while todo:
            i = todo.pop()
            for g in pieces:
                if g.contains(pads[i]):
                    new = {j for j, q in enumerate(pads) if g.contains(q)} - group
                    group |= new
                    todo += new
        assert len(group) == len(pads), net


def test_every_wire_has_a_bare_hole_under_its_pad():
    holes = [q for q in B["pads"] if q[2] is None]
    wires = row("J3") + row("J4") + row("J5")
    assert sorted(q[3] for q in holes) == sorted(q[3] for q in wires) and len(holes) == 12
    for q in holes:
        assert q[5] == q[7]
        for lay in ("F.Cu", "B.Cu"):
            assert all(Point(q[3], q[4]).buffer(q[7] / 2).distance(g) >= 0.18 for _, g in copper(lay))
    assert m.one.to_kicad(B).count("np_thru_hole") == 12


def test_fits_between_the_displays_and_the_wall():
    x0, y0, x1, y1 = B["outline"]
    mid = sum(TM_Y) / 2
    assert mid + x0 > -tier("lid_col_y") + 2                      # clear of the lid-screw column
    ear_y, ear_x = 10.85, 70
    assert f"[{ear_x}, {ear_y}]" in TIER
    assert mid + x1 < ear_y - tier("head_d") / 2 - 2              # clear of the right tier screw's head
    pin_z = tier("tm_boss_h") + 5 - 0.32                          # pins above the tier's top (parts.md: top of the bend, 5)
    assert pin_z - y1 > 0.3                                       # stands above the tier
    assert pin_z - y0 < tier("tm_boss_h") + 7 + 0.5               # no taller than the displays' faces
    board_edge, wall = tier("cx") + 41.5 / 2, 75.5
    assert wall - (board_edge + 6.8) > 1.5                        # pin ends to the wall: 1.9, and the tips can be clipped
    assert 6.8 - 1.6 > 1                                          # pins reach through the board


def test_edge():
    x0, y0, x1, y1 = B["outline"]
    assert min(x1 - x0, y1 - y0) >= 6.4, "OSH Park's smallest side is 6.35"
    inner = box(x0, y0, x1, y1).buffer(-0.381)
    for lay in ("F.Cu", "B.Cu"):
        assert inner.contains(unary_union([g for _, g in copper(lay)]))


def test_committed_output_matches_model():
    assert (Path(__file__).parent / "out" / f"{m.NAME}.kicad_pcb").read_text() == m.one.to_kicad(B)
