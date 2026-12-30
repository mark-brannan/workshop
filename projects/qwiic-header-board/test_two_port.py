"""Electrical checks on the two-port board: each face alone, then both joined at the header holes."""

from itertools import combinations
from pathlib import Path

from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union
from shop.testing import load_model

m = load_model(__file__, "two_port")
B = m.build()


def copper(side):
    out = [(net, LineString([a, b]).buffer(w / 2)) for net, a, b, w, layer in B["tracks"] if layer[0] == side]
    for ref, num, net, x, y, w, h, drill, on in B["pads"]:
        if on in ("*", side):
            shape = Point(x, y).buffer(w / 2) if drill and num != "1" else box(x - w / 2, y - h / 2, x + w / 2, y + h / 2)
            out.append((net or f"{ref}.{num}@{x:.2f},{y:.2f}", shape))
    return out


def pad(ref, num):
    return next(q for q in B["pads"] if q[:2] == (ref, num))


def test_pin_orders():
    row = sorted((q for q in B["pads"] if q[0] == "J1"), key=lambda q: q[3])
    assert [q[2] for q in row] == ["SDA", "SCL", "VCC", "GND"]
    for ref in ("J2", "J3"):
        assert [pad(ref, n)[2] for n in "1234"] == ["GND", "VCC", "SDA", "SCL"]


def test_back_socket_is_the_front_one_seen_through_the_board():
    """A real part can be turned, never mirrored: seen from the front, pin order against mouth must reverse on the back."""
    def hand(ref):
        (x1, y1), (x4, y4) = pad(ref, "1")[3:5], pad(ref, "4")[3:5]
        tabs = [q for q in B["pads"] if q[:2] == (ref, "MP")]
        mx, my = sum(q[3] for q in tabs) / 2 - (x1 + x4) / 2, sum(q[4] for q in tabs) / 2 - (y1 + y4) / 2
        return (x4 - x1) * my - (y4 - y1) * mx
    assert hand("J2") * hand("J3") < 0 and abs(abs(hand("J2")) - abs(hand("J3"))) < 1e-9


def test_mouths_point_up_and_toward_gnd():
    assert all(q[4] < pad("J2", "1")[4] - 3 for q in B["pads"] if q[:2] == ("J2", "MP"))
    assert all(q[3] > pad("J3", "1")[3] + 3 for q in B["pads"] if q[:2] == ("J3", "MP"))
    assert pad("J1", "4")[3] > 0


def test_each_net_is_one_piece_on_each_face_and_nets_stay_apart():
    for side in "FB":
        shapes = copper(side)
        for net in m.one.NETS:
            assert unary_union([g for n, g in shapes if n == net]).geom_type == "Polygon", (side, net)
        for (n1, g1), (n2, g2) in combinations(shapes, 2):
            if n1 != n2:
                assert g1.distance(g2) >= 0.25, f"{side} {n1}/{n2} {g1.distance(g2):.2f}"


def test_size_price_and_edge():
    x0, y0, x1, y1 = B["outline"]
    assert (x1 - x0) * (y1 - y0) / 645.16 * 5 < 1.0, "three boards under a dollar"
    for side in "FB":
        assert box(x0, y0, x1, y1).buffer(-0.381).contains(unary_union([g for _, g in copper(side)]))


def test_committed_output_matches_model():
    assert (Path(__file__).parent / "out" / "two-port" / f"{m.NAME}.kicad_pcb").read_text() == m.one.to_kicad(B)
