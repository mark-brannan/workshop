"""Electrical checks on the tee board: straight across, nets apart, over the fab's minimum size."""

from itertools import combinations
from pathlib import Path

from shapely.geometry import LineString, box
from shapely.ops import unary_union
from shop.testing import load_model

m = load_model(__file__, "tee")
B = m.build()


def copper():
    out = [(net, LineString([a, b]).buffer(w / 2)) for net, a, b, w, _ in B["tracks"]]
    return out + [(q[2], box(q[3] - q[5] / 2, q[4] - q[6] / 2, q[3] + q[5] / 2, q[4] + q[6] / 2)) for q in B["pads"]]


def test_both_rows_read_as_the_halmets_socket_does():
    for ref in ("J1", "J2"):
        row = sorted((q for q in B["pads"] if q[0] == ref), key=lambda q: q[3])
        assert [q[2] for q in row] == ["SDA", "SCL", "VCC", "GND"]
        assert {round(b[3] - a[3], 6) for a, b in zip(row, row[1:])} == {2.54}


def test_each_net_is_one_piece_and_nets_stay_apart():
    for net in m.one.NETS:
        assert unary_union([g for n, g in copper() if n == net]).geom_type == "Polygon", net
    for (n1, g1), (n2, g2) in combinations(copper(), 2):
        assert n1 == n2 or g1.distance(g2) >= 0.5


def test_a_dupont_housing_clears_the_wire_joints():
    assert m.ROW_GAP - B["p"].pad_d / 2 - 2.54 / 2 >= 1.0


def test_size_and_edge():
    x0, y0, x1, y1 = B["outline"]
    assert min(x1 - x0, y1 - y0) >= 6.4, "OSH Park's smallest side is 6.35"
    assert box(x0, y0, x1, y1).buffer(-0.381).contains(unary_union([g for _, g in copper()]))


def test_committed_output_matches_model():
    assert (Path(__file__).parent / "out" / "tee" / f"{m.NAME}.kicad_pcb").read_text() == m.one.to_kicad(B)
