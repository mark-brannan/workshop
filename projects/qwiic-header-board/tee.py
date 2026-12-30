"""I2C tee board for the HALMET: two rows of four holes, SDA SCL VCC GND, joined straight across.

J1 takes a long-pin header: down into the HALMET's socket, up through the board to the OLED's Dupont ribbon.
J2, on the near side, takes four soldered wires to the panel connector.
Seen from above, y down (KiCad). Writes out/tee/.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import model as one  # noqa: E402

NAME = "i2c-tee"
ROW_GAP = 3.81      # header row to wire row: a 2.54 wide Dupont housing leaves the wire joints clear
EDGE = 0.5          # copper to the long edges; the board is 6.51, over OSH Park's 6.35 minimum
TRACK_W = 1.0


def build(p: one.Params = one.Params()) -> dict:
    half, r = 1.5 * p.pitch + p.pad_d / 2 + p.margin, p.pad_d / 2
    x = {n: (i - 1.5) * p.pitch for i, n in enumerate(one.HEADER)}
    pads = [(ref, str(i + 1), n, x[n], y, p.pad_d, p.pad_d, p.drill, "*")
            for ref, y in (("J1", 0.0), ("J2", ROW_GAP)) for i, n in enumerate(one.HEADER)]
    tracks = [(n, (x[n], 0.0), (x[n], ROW_GAP), TRACK_W, "F.Cu") for n in one.HEADER]
    text = [(x[n], ROW_GAP / 2, n, side, 0.8) for side in ("F.SilkS", "B.SilkS") for n in one.HEADER]
    return {"pads": pads, "tracks": tracks, "lines": [], "silk": text, "p": p,
            "outline": (-half, -r - EDGE, half, ROW_GAP + r + EDGE)}


def stand_ins(b: dict) -> dict:
    """Long-pin header and four wires as simple solids: y up, z = 0 on the top face."""
    from build123d import Align, Box, Color, Cylinder, Pos
    low = (Align.CENTER, Align.CENTER, Align.MIN)
    p, parts = b["p"], []

    def add(solid, color):
        solid.color = Color(*color)
        parts.append(solid)
    add(Pos(0, 0, -1.6 - 2.54) * Box(4 * p.pitch, 2.54, 2.54, align=low), (0.08, 0.08, 0.08))
    for i, wire in enumerate(((0.1, 0.35, 0.9), (0.9, 0.8, 0.1), (0.8, 0.1, 0.1), (0.05, 0.05, 0.05))):
        x = (i - 1.5) * p.pitch
        add(Pos(x, 0, -1.6 - 2.54 - 6) * Box(0.64, 0.64, 18.1, align=low), (0.8, 0.8, 0.82))
        add(Pos(x, -ROW_GAP, -2.4) * Cylinder(0.38, 3.4, align=low), (0.8, 0.5, 0.3))
        add(Pos(x, -ROW_GAP, 1.0) * Cylinder(0.75, 7, align=low), wire)
    return {"J1": parts}


def main() -> None:
    out = Path(__file__).parent / "out" / "tee"
    b = build()
    one.make(b, NAME, out)
    one.assembled(b, out, stand_ins(b), (("front", "-60,0,-25"),), 0.55)


if __name__ == "__main__":
    main()
