"""Midship switch channel: one 12 V high-side switch, driven by an ESP32 pin through an optocoupler.

The circuit is symphony's diagrams/electrical/nav-light-controller.md, "How one channel switches"; D8 is the optional
flyback diode for the dry-bilge pump (midship-board.md). Fuses are not on the board: both fuse blocks stay outside it.
Top view, KiCad's axes (y down). Power leaves at +y, the ESP32's two wires at -y. Through-hole, two layers, no vias.
The KiCad writer is qwiic-header-board's.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace

_spec = importlib.util.spec_from_file_location("qwiic_model", Path(__file__).parents[1] / "qwiic-header-board" / "model.py")
one = importlib.util.module_from_spec(_spec)
sys.modules["qwiic_model"] = one
_spec.loader.exec_module(one)

NAME = "midship-switch-channel"
NETS = {n: i + 1 for i, n in enumerate(("GND", "+12V", "OUT", "GATE", "COL", "GPIO", "LED"))}
VALUES = {"R1": "100k", "R2": "22k", "R3": "220", "R4": "10k", "D1": "15V", "D8": "SB560", "Q1": "IRF4905", "U1": "PC817"}
HEAVY, NECK, GROUND, SIGNAL = 3.0, 1.8, 1.0, 0.5      # track widths
TERM, RES, DIP, TO220, DO201 = (2.6, 1.3), (1.6, 0.8), (1.6, 0.8), (1.8, 1.2), (3.2, 1.6)      # pad, drill
OUTLINE = (-15.6, -29.6, 15.6, 19.6)
HOLES = [(-12.4, -26.4), (12.4, -26.4), (-12.4, 6.0)]
F, B = "F.Cu", "B.Cu"


def build() -> dict:
    pads = []

    def part(ref, size, *pins):
        pads.extend((ref, num, net, x, y, size[0], size[0], size[1], "*") for num, net, x, y in pins)
    part("J1", TERM, ("1", "+12V", -7.62, 14), ("2", "GND", -2.54, 14))
    part("J2", TERM, ("1", "GND", 2.54, 14), ("2", "OUT", 7.62, 14))
    part("J3", TERM, ("1", "GPIO", -2.54, -24), ("2", "GND", 2.54, -24))
    part("Q1", TO220, ("3", "+12V", -2.54, 0), ("2", "OUT", 0, 0), ("1", "GATE", 2.54, 0))      # G D S; metal tab toward the terminals
    part("U1", DIP, ("1", "LED", -3.81, -14.27), ("2", "GND", -3.81, -11.73), ("3", "GND", 3.81, -11.73), ("4", "COL", 3.81, -14.27))
    part("R1", RES, ("1", "+12V", -5.08, -4.5), ("2", "GATE", 5.08, -4.5))
    part("D1", RES, ("1", "+12V", -5.08, -7.5), ("2", "GATE", 5.08, -7.5))                      # pad 1 is the cathode, banded end
    part("R2", RES, ("1", "COL", 9, -15.5), ("2", "GATE", 9, -5.34))
    part("R3", RES, ("1", "GPIO", -9, -17.6), ("2", "LED", -9, -7.44))
    part("R4", RES, ("1", "GPIO", -5.08, -17.6), ("2", "GND", 5.08, -17.6))
    part("D8", DO201, ("1", "OUT", 12.7, 12.24), ("2", "GND", 12.7, -3))
    pads += [(f"H{i + 1}", "", None, x, y, 3.2, 3.2, 3.2, "*") for i, (x, y) in enumerate(HOLES)]

    paths = [
        ("+12V", F, NECK, [(-2.54, 0), (-4.6, 2)]),
        ("+12V", F, HEAVY, [(-4.6, 2), (-7.62, 5), (-7.62, 14)]),
        ("+12V", F, SIGNAL, [(-2.54, 0), (-5.08, -4.5), (-5.08, -7.5)]),
        ("OUT", F, NECK, [(0, 0), (0, 3.2)]),
        ("OUT", F, HEAVY, [(0, 3.2), (7.62, 9), (7.62, 14)]),
        ("OUT", F, HEAVY, [(7.62, 14), (12.7, 12.24)]),
        ("GND", B, HEAVY, [(-2.54, 14), (2.54, 14), (2.54, 9), (7.5, 4), (12.7, -1), (12.7, -3)]),
        ("GND", B, GROUND, [(12.7, -3), (12.7, -16.4), (11.5, -17.6), (5.08, -17.6), (2.54, -24)]),
        ("GND", B, GROUND, [(-3.81, -11.73), (3.81, -11.73), (12.7, -11.73)]),
        ("GATE", F, SIGNAL, [(2.54, 0), (5.08, -4.5), (5.08, -7.5), (9, -5.34)]),
        ("COL", F, SIGNAL, [(3.81, -14.27), (5.04, -15.5), (9, -15.5)]),
        ("GPIO", F, SIGNAL, [(-2.54, -24), (-5.08, -17.6), (-9, -17.6)]),
        ("LED", F, SIGNAL, [(-9, -7.44), (-6.5, -9.94), (-6.5, -14.27), (-3.81, -14.27)]),
    ]
    tracks = [(n, a, c, w, layer) for n, layer, w, pts in paths for a, c in zip(pts, pts[1:])]

    lines = [("Q1", (-5, 3.15), (5, 3.15)), ("Q1", (-5, -1.45), (5, -1.45)), ("Q1", (-5, 3.15), (-5, -1.45)), ("Q1", (5, 3.15), (5, -1.45)),
             ("Q1", (-5, 2.6), (5, 2.6)), ("D1", (-2, -8.6), (-2, -6.4)), ("D8", (10.1, 7.4), (15.3, 7.4)),
             ("U1", (-1, -15.4), (1, -15.4))]
    for ref, x0, y0, x1, y1 in (("R1", -3.2, -5.6, 3.2, -3.4), ("D1", -3.2, -8.6, 3.2, -6.4), ("R4", -3.2, -18.7, 3.2, -16.5),
                                ("R2", 7.9, -13.6, 10.1, -7.2), ("R3", -10.1, -15.7, -7.9, -9.3), ("D8", 10.1, -0.1, 15.3, 9.35)):
        lines += [(ref, (x0, y0), (x1, y0)), (ref, (x1, y0), (x1, y1)), (ref, (x1, y1), (x0, y1)), (ref, (x0, y1), (x0, y0))]
    top, bot = "F.SilkS", "B.SilkS"
    text = [(-7.62, 11.2, "+12V", top, 1.0), (0, 11.2, "GND", top, 1.0), (7.62, 11.2, "OUT", top, 1.0),
            (0, -21.2, "PIN     GND", top, 1.0), (0, 5.4, "TAB IS LIVE", top, 0.9),
            (0, -4.5, "R1 100k", top, 0.9), (0.6, -7.5, "D1 15V", top, 0.9), (0, -17.6, "R4 10k", top, 0.9), (0, -13, "PC817", top, 0.9),
            (12.7, 3.6, "D8", top, 1.2), (9, -9.2, "R2", top, 0.9), (9, -11.4, "22k", top, 0.8), (-9, -11, "R3", top, 0.9), (-9, -13.4, "220", top, 0.8),
            (-7.62, 11.2, "+12V", bot, 1.0), (7.62, 11.2, "OUT", bot, 1.0), (-6.4, -24, "PIN", bot, 1.0), (6.4, -24, "GND", bot, 1.0),
            (0, -20.9, "MIDSHIP CHANNEL A", bot, 1.0), (0, -9.6, "FUSE THE FEED", bot, 0.9)]
    names = {"J1": "Screw_2_P5.08", "J2": "Screw_2_P5.08", "J3": "Screw_2_P5.08", "Q1": "TO-220_Vertical", "U1": "DIP-4", "D1": "DO-35_P10.16",
             "D8": "DO-201AD_P15.24", **{f"R{i}": "R_Axial_P10.16" for i in range(1, 5)}, "H1": "M3", "H2": "M3", "H3": "M3"}
    return {"pads": pads, "tracks": tracks, "lines": lines, "silk": text, "p": SimpleNamespace(mask_expansion=0.05), "nets": NETS,
            "names": names, "outline": OUTLINE}


# --- stand-in parts, y up, z = 0 on the front ---------------------------------------------------------------------------

def solids():
    from build123d import Align, Box, Color, Cylinder, Pos, Rot
    low = (Align.CENTER, Align.CENTER, Align.MIN)
    metal, black, green = (0.8, 0.8, 0.82), (0.1, 0.1, 0.1), (0.15, 0.5, 0.25)

    def paint(s, c):
        s.color = Color(*c)
        return s

    def leads(*xy):
        return [paint(Pos(x, -y, -2.6) * Cylinder(0.35, 4.5, align=low), metal) for x, y in xy]

    def terminal(xs, y, out, c=green):
        """Screw block over pins at `xs`; `out` is +1 when the wires enter from +y (KiCad), -1 from -y."""
        cx, w = sum(xs) / len(xs), 5.08 * len(xs)
        body = Pos(cx, -(y + 0.3 * out), 0) * Box(w, 9.9, 10, align=low)
        for x in xs:
            body -= Pos(x, -(y + 3 * out), 1.4) * Box(3.4, 6, 3.6, align=low)
            body -= Pos(x, -y, 7) * Cylinder(1.9, 4, align=low)
        return [paint(body, c)] + [paint(Pos(x, -y, 5.6) * Cylinder(1.8, 1.8, align=low), metal) for x in xs] + leads(*[(x, y) for x in xs])

    def to220(x, y):
        return [paint(Pos(x, -(y + 0.6), 3.5) * Box(10, 3.7, 9.2, align=low), black),
                paint(Pos(x, -(y + 2.7), 3.5) * Box(10, 1.3, 15.4, align=low) - Pos(x, -(y + 2.7), 16) * Rot(90, 0, 0) * Cylinder(1.9, 4), metal),
                *[paint(Pos(x + d, -y, -2.6) * Box(0.8, 0.5, 6.5, align=low), metal) for d in (-2.54, 0, 2.54)]]

    def dip4(x, y):
        return [paint(Pos(x, -y, 0.6) * Box(6.4, 4.6, 3.5, align=low), black), *leads(*[(x + a, y + b) for a in (-3.81, 3.81) for b in (-1.27, 1.27)])]

    def axial(x0, y0, x1, y1, r, length, c, band=None):
        """Leaded part between two holes, `band` a stripe near the first."""
        mx, my, flat = (x0 + x1) / 2, (y0 + y1) / 2, y0 == y1
        turn = Rot(0, 90, 0) if flat else Rot(90, 0, 0)
        span = abs(x1 - x0) + abs(y1 - y0)
        out = [paint(Pos(mx, -my, r + 0.1) * turn * Cylinder(r, length), c), paint(Pos(mx, -my, r + 0.1) * turn * Cylinder(min(r / 2.2, 0.6), span), metal)]
        if band:
            s = 1 if (x0 + y0) > (x1 + y1) else -1
            d = s * (length / 2 - length / 8)
            out.append(paint(Pos(mx + (d if flat else 0), -(my + (0 if flat else d)), r + 0.1) * turn * Cylinder(r + 0.03, length / 9), band))
        return out + leads((x0, y0), (x1, y1))
    return SimpleNamespace(terminal=terminal, to220=to220, dip4=dip4, axial=axial, paint=paint, leads=leads, metal=metal, black=black)


BLUE, GLASS, WHITE = (0.35, 0.6, 0.75), (0.85, 0.4, 0.15), (0.9, 0.9, 0.9)


def stand_ins(b: dict) -> dict:
    s = solids()
    at = {(q[0], q[1]): (q[3], q[4]) for q in b["pads"]}
    parts = {"J1": s.terminal([-7.62, -2.54], 14, 1), "J2": s.terminal([2.54, 7.62], 14, 1), "J3": s.terminal([-2.54, 2.54], -24, -1),
             "Q1": s.to220(0, 0), "U1": s.dip4(0, -13)}
    for r in ("R1", "R2", "R3", "R4"):
        parts[r] = s.axial(*at[r, "1"], *at[r, "2"], 1.15, 6.3, BLUE)
    parts["D1"] = s.axial(*at["D1", "1"], *at["D1", "2"], 0.9, 4, GLASS, s.black)
    parts["D8"] = s.axial(*at["D8", "1"], *at["D8", "2"], 2.6, 9.4, s.black, WHITE)
    return parts


def main() -> None:
    from shop import pcbfab
    out = Path(__file__).parent / "out"
    out.mkdir(exist_ok=True)
    b = build()
    pcb = out / f"{NAME}.kicad_pcb"
    pcb.write_text(one.to_kicad(b))
    print(pcbfab.fab(pcb, out / "fab", (900, 1350, 0.95)))
    x0, y0, x1, y1 = b["outline"]
    area = (x1 - x0) * (y1 - y0) / 645.16
    print(f"{NAME}: {x1 - x0:.1f} x {y1 - y0:.1f} mm, {area:.2f} sq in, ${area * 5:.2f} for three")
    one.assembled(b, out, stand_ins(b), (("front", "-50,0,-30"),), 0.85)


if __name__ == "__main__":
    main()
