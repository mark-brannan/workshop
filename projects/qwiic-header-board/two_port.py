"""Two-port Qwiic header board: the four header holes, SDA SCL VCC GND, to a Qwiic socket on each face.

It stands upright on a right-angle (L) header. The front socket's mouth is up, away from the header; the back
socket's mouth is toward the GND end. The header holes join the faces, so there are no vias.
All coordinates are seen from the front, the back's too (KiCad's convention; y down).
Seen from the front, the back socket runs GND VCC SDA SCL top to bottom with its tails toward SDA, so its four
tracks reach the holes without crossing. Its lower solder tab carries GND down to the GND hole.
Writes out/two-port/.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import model as one  # noqa: E402

NAME = "qwiic-two-port"
TAB_GAP = 0.35      # lower solder tab to the header pads


def side_socket(ref: str, cx: float, cy: float) -> tuple[list, list]:
    """Pads and outline of a back-side socket, mouth toward +x: one.up_socket's pattern mirrored on to the back."""
    pads, lines = one.up_socket(ref, 0.0)
    put = lambda x, y: (cx - y, cy - x)  # noqa: E731
    pads = [(r, num, net, *put(x, y), h, w, 0, "B") for r, num, net, x, y, w, h, _, _ in pads]
    pads = [(*q[:2], "GND", *q[3:]) if q[1] == "MP" and q[4] > cy else q for q in pads]
    return pads, [(r, put(*a), put(*b)) for r, a, b in lines]


def build(p: one.Params = one.Params()) -> dict:
    half = 1.5 * p.pitch + p.pad_d / 2 + p.margin
    hole_top = p.row_y - p.pad_d / 2
    cy = hole_top - TAB_GAP - 3.4                   # back socket: its lower tab's edge is 3.4 below its centre
    top = cy - 3.4 - p.margin
    cx = half - p.margin - 2.775
    up = top + p.margin + 2.775                     # front socket: tabs at the top edge's margin
    front, front_lines = one.up_socket("J2", up)
    back, back_lines = side_socket("J3", cx, cy)
    h, hy = {n: (i - 1.5) * p.pitch for i, n in enumerate(one.HEADER)}, p.row_y
    t = cx - 2.0                                    # back tails' centre
    f_paths = {
        "GND": [(1.5, up + 2), (h["GND"], up + 2), (h["GND"], hy)],
        "VCC": [(0.5, up + 2), (0.5, 3.0), (h["VCC"], 3.77), (h["VCC"], hy)],
        "SCL": [(-1.5, up + 2), (-1.5, 3.5), (h["SCL"], hy)],
        "SDA": [(-0.5, up + 2), (-0.5, up + 0.9), (-0.9, up + 0.5), (h["SDA"] + 0.4, up + 0.5), (h["SDA"], up + 0.9), (h["SDA"], hy)],
    }
    b_paths = {
        "GND": [(t, cy - 1.5), (1.9, cy - 1.5), (2.2, cy - 1.2), (2.2, cy + 2.5), (2.5, cy + 2.8), (h["GND"], cy + 2.8), (h["GND"], hy)],
        "VCC": [(t, cy - 0.5), (0.97, cy - 0.5), (h["VCC"], cy - 0.2), (h["VCC"], hy)],
        "SDA": [(t, cy + 0.5), (h["SDA"] + 0.4, cy + 0.5), (h["SDA"], cy + 0.9), (h["SDA"], hy)],
        "SCL": [(t, cy + 1.5), (-0.97, cy + 1.5), (h["SCL"], cy + 1.8), (h["SCL"], hy)],
    }
    tracks = [(net, a, c, p.power_w if net in ("GND", "VCC") else p.signal_w, layer)
              for layer, paths in (("F.Cu", f_paths), ("B.Cu", b_paths)) for net, pts in paths.items() for a, c in zip(pts, pts[1:])]
    text = [(h[n], hole_top - 0.8, n, "F.SilkS", 0.8) for n in one.HEADER]
    text += [(-3.05, top + 0.95 + i * 1.15, s, "B.SilkS", 0.8) for i, s in enumerate(("L PIN", "THIS", "SIDE"))]
    text += [(-3.7, hole_top - 0.8, "SDA", "B.SilkS", 0.8)]
    return {"pads": one.header_pads(p) + front + back, "tracks": tracks, "lines": front_lines + back_lines, "silk": text,
            "outline": (-half, top, half, p.row_y + p.pad_d / 2 + p.margin), "p": p, "up": up, "side": (cx, cy)}


def stand_ins(b: dict) -> dict:
    """Both sockets and the L header as simple solids in one model on J1: y up, z = 0 on the front face, back face at -1.6."""
    from build123d import Align, Box, Color, Pos, Rot
    low = (Align.CENTER, Align.CENTER, Align.MIN)
    p, (cx, cy) = b["p"], b["side"]
    socket = one.stand_ins(p)["J2"]
    parts = []
    for s in socket:
        for pose in (Pos(0, -b["up"], 0), Pos(cx, -cy, -1.6) * Rot(0, 0, -90) * Rot(0, 180, 0)):
            q = pose * s
            q.color = s.color
            parts.append(q)
    y = -p.row_y
    body = Pos(0, y - 1.5 - 1.27, -1.6 - 1.5 - 1.27) * Box(4 * p.pitch, 2.54, 2.54, align=low)
    body.color = Color(0.08, 0.08, 0.08)
    parts.append(body)
    for i in range(4):
        x = (i - 1.5) * p.pitch
        for pin in (Pos(x, y, -1.6 - 1.82) * Box(0.64, 0.64, 4.6, align=low),
                    Pos(x, y - 5.0 + 0.32, -1.6 - 1.82) * Box(0.64, 10.0, 0.64, align=low)):
            pin.color = Color(0.8, 0.8, 0.82)
            parts.append(pin)
    return {"J1": parts}


def main() -> None:
    out = Path(__file__).parent / "out" / "two-port"
    b = build()
    one.make(b, NAME, out)
    one.assembled(b, out, stand_ins(b), (("front", "-55,0,-25"), ("back", "-55,180,-25")), 0.6)


if __name__ == "__main__":
    main()
