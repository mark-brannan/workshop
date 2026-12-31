"""Electrical checks on the generated board: wiring pin by pin, clearance, size, committed file."""

from itertools import combinations
from pathlib import Path

from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union
from shop.testing import load_model

m = load_model(__file__)
B = m.build()


def copper():
    out = [(net, LineString([a, b]).buffer(w / 2)) for net, a, b, w, _ in B["tracks"]]
    for ref, num, net, x, y, w, h, drill, _ in B["pads"]:
        round_ = drill and num != "1"
        out.append((net or f"{ref}.{num}@{x}", Point(x, y).buffer(w / 2) if round_ else box(x - w / 2, y - h / 2, x + w / 2, y + h / 2)))
    return out


def test_pin_orders():
    row = sorted((q for q in B["pads"] if q[0] == "J1"), key=lambda q: q[3])
    assert [q[2] for q in row] == ["SDA", "SCL", "VCC", "GND"]       # left to right from the top, as HALMET J702
    assert {round(b[3] - a[3], 6) for a, b in zip(row, row[1:])} == {2.54}
    assert {q[1]: q[2] for q in B["pads"] if q[0] == "J2" and q[2]} == {"1": "GND", "2": "VCC", "3": "SDA", "4": "SCL"}
    # cable mouth toward -y, so seen from the top pin 1 is on the right
    assert next(q[3] for q in B["pads"] if q[:2] == ("J2", "1")) > 0


def test_each_net_is_one_piece_from_header_to_socket():
    for net in m.NETS:
        assert unary_union([g for n, g in copper() if n == net]).geom_type == "Polygon", net


def test_nets_stay_apart():
    for (n1, g1), (n2, g2) in combinations(copper(), 2):
        if n1 != n2:
            assert g1.distance(g2) >= 0.25, f"{n1}/{n2} {g1.distance(g2):.2f}"


def test_size_price_and_edge():
    x0, y0, x1, y1 = B["outline"]
    assert min(x1 - x0, y1 - y0) >= 6.35, "OSH Park's smallest board side"
    assert (x1 - x0) * (y1 - y0) / 645.16 * 5 < 1.0, "three boards under a dollar"
    assert box(x0, y0, x1, y1).buffer(-0.381).contains(unary_union([g for _, g in copper()]))


def test_committed_output_matches_model():
    assert (Path(__file__).parent / "out" / f"{m.NAME}.kicad_pcb").read_text() == m.to_kicad(B)
