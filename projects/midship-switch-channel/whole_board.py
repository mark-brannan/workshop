"""Example only: the whole midship board on 99 x 99 mm. Parts are placed and carry their nets; nothing is routed.

Eight of model.py's channels side by side, the ESP32 in sockets, four INA226, and terminals. Not placed: the bilge probe's resistors and capacitors, the
current sensors' small parts, the bus pull-ups.
Parts and pins are symphony's diagrams/electrical/midship-board.md. Both fuse blocks stay off the board.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace

_spec = importlib.util.spec_from_file_location("channel_model", Path(__file__).parent / "model.py")
ch = importlib.util.module_from_spec(_spec)
sys.modules["channel_model"] = ch
_spec.loader.exec_module(ch)

NAME = "midship-whole-example"
HALF = 49.5
PITCH = 12.0
GPIO = {1: 32, 2: 33, 3: 25, 4: 26, 5: None, 6: 27, 7: 18, 8: 19}      # midship-board.md; CH5 has no pin yet
# 38-pin ESP32-WROOM-32 dev board, antenna to the left: pin names left to right. Row spacing varies by maker.
ESP_TOP = ["GND", "23", "22", "TX", "RX", "21", "GND", "19", "18", "5", "17", "16", "4", "0", "2", "15", "8", "7", "6"]
ESP_LOW = ["3V3", "EN", "36", "39", "34", "35", "32", "33", "25", "26", "27", "14", "12", "GND", "13", "9", "10", "11", "5V"]
ESP_AT, ESP_ROW = (-17.5, -19.0), 25.4
SENSE = {"P1": -23.5, "P2": -7.5, "P4": 8.5}
HOLES = [(-45.5, -45.5), (45.5, -45.5), (-42, 35), (18, 35)]


def build() -> dict:
    nets = {n: i + 1 for i, n in enumerate(("GND", "+12LIGHTS", "+12ALWAYS", "+12LOGIC", "3V3", "5V", "SDA", "SCL"))}
    pads, lines, text, names, cells = [], [], [], {}, {}
    top = "F.SilkS"

    def part(ref, name, size, *pins):
        names[ref] = name
        for num, net, x, y in pins:
            if net and net not in nets:
                nets[net] = len(nets) + 1
            pads.append((ref, num, net, x, y, size[0], size[0], size[1], "*"))

    def smd(ref, name, w, h, *pins):
        names[ref] = name
        for num, net, x, y in pins:
            if net not in nets:
                nets[net] = len(nets) + 1
            pads.append((ref, num, net, x, y, w, h, 0, "F"))

    def rect(ref, x0, y0, x1, y1):
        lines.extend([(ref, (x0, y0), (x1, y0)), (ref, (x1, y0), (x1, y1)), (ref, (x1, y1), (x0, y1)), (ref, (x0, y1), (x0, y0))])

    pin_net = {str(g): f"IO{g}" for g in GPIO.values() if g} | {"21": "SDA", "22": "SCL", "GND": "GND", "3V3": "3V3", "5V": "5V", "16": "PROBE_DRIVE", "34": "PROBE_READ"}
    for n, g in GPIO.items():
        x = (n - 4.5) * PITCH
        cells[n] = x
        rail, io = "+12ALWAYS" if n == 8 else "+12LIGHTS", f"IO{g}" if g else "CH5_SPARE"
        a, b = x - 3.81, x + 3.81
        part(f"R4{n}", "R_Axial_P7.62", ch.RES, ("1", io, a, 3), ("2", "GND", b, 3))
        part(f"R3{n}", "R_Axial_P7.62", ch.RES, ("1", io, a, 6), ("2", f"LED{n}", b, 6))
        part(f"U{n}", "DIP-4", ch.DIP, ("1", f"LED{n}", a, 9.23), ("2", "GND", a, 11.77), ("3", "GND", b, 11.77), ("4", f"COL{n}", b, 9.23))
        part(f"R2{n}", "R_Axial_P7.62", ch.RES, ("1", f"GATE{n}", a, 16), ("2", f"COL{n}", b, 16))
        part(f"D{n}", "DO-35_P7.62", ch.RES, ("1", rail, a, 19), ("2", f"GATE{n}", b, 19))
        part(f"R1{n}", "R_Axial_P7.62", ch.RES, ("1", rail, a, 22), ("2", f"GATE{n}", b, 22))
        part(f"Q{n}", "TO-220_Vertical", ch.TO220, ("3", rail, x - 2.54, 27.5), ("2", f"OUT{n}", x, 27.5), ("1", f"GATE{n}", x + 2.54, 27.5))
        part(f"J{n}", "Screw_2_P5.08", ch.TERM, ("1", f"OUT{n}", x - 2.54, 43.8), ("2", "P3_RETURN" if n == 8 else "GND", x + 2.54, 43.8))
        rect(f"Q{n}", x - 5, 26, x + 5, 30.7)
        text += [(x, 0.9, f"CH{n}", top, 1.0)]
    part("D80", "DO-201AD_P15.24", ch.DO201, ("1", "OUT8", 46, 35), ("2", "GND", 30.76, 35))
    smd("S3", "R_2512_15mR", 1.4, 3.4, ("1", "P3_RETURN", 3.05, 35), ("2", "GND", 8.95, 35))

    ex, ey = ESP_AT
    for ref, row, y in (("A1", ESP_TOP, ey - ESP_ROW / 2), ("A2", ESP_LOW, ey + ESP_ROW / 2)):
        part(ref, "Socket_1x19_P2.54", (1.7, 1.0), *[(str(i + 1), pin_net.get(p), ex + (i - 9) * 2.54, y) for i, p in enumerate(row)])

    part("J10", "Screw_2_P5.08", ch.TERM, ("1", "+12LIGHTS", 22.5, -43.5), ("2", "GND", 27.58, -43.5))
    part("J11", "Screw_2_P5.08", ch.TERM, ("1", "+12ALWAYS", 33.5, -43.5), ("2", "GND", 38.58, -43.5))
    for p, x in SENSE.items():
        part(f"J{p}", "Screw_3_P5.08", ch.TERM, *[(str(i + 1), f"{p}_{s}", x + (i - 1) * 5.08, -43.5) for i, s in enumerate(("S+", "S-", "V"))])
    part("J15", "Screw_2_P5.08", ch.TERM, ("1", "PROBE_A", -39.5, -43.5), ("2", "PROBE_B", -34.42, -43.5))
    text += [(25, -36.8, "LIGHTS", top, 0.9), (36, -36.8, "ALWAYS", top, 0.9), (-37, -36.8, "PROBE", top, 0.9)]
    text += [(x, -36.8, f"{p} SENSE", top, 0.9) for p, x in SENSE.items()]

    part("F1", "Fuse_5x20_clips_1A", (2.4, 1.3), ("1", "+12ALWAYS", 44, -36), ("2", "+12LOGIC", 44, -13.4))
    part("A3", "Buck_module", (1.8, 1.0), *[(str(i + 1), n, x, y) for i, (n, x, y) in enumerate((("+12LOGIC", 38, -16), ("GND", 38, -7.2), ("5V", 23.5, -16), ("GND", 23.5, -7.2)))])
    rect("A3", 21.8, -19.6, 39.6, -3)
    for i, p in enumerate(("P1", "P2", "P3", "P4")):
        x, y = 13 + 8 * i, -29
        plus, minus = ("P3_RETURN", "GND") if p == "P3" else (f"{p}_S+", f"{p}_S-")
        left = ["GND", "GND", f"ALERT_{p}", "SDA", "SCL"]
        right = [plus, minus, "+12ALWAYS" if p == "P3" else f"{p}_V", "GND", "3V3"]
        smd(f"U1{i}", "INA226_VSSOP-10", 1.45, 0.3, *[(str(k + 1), n, x - 2.2, y + (k - 2) * 0.5) for k, n in enumerate(left)],
            *[(str(10 - k), n, x + 2.2, y + (k - 2) * 0.5) for k, n in enumerate(right)])
        text += [(x, y + 3, p, top, 0.9)]
    pads += [(f"H{i + 1}", "", None, x, y, 3.2, 3.2, 3.2, "*") for i, (x, y) in enumerate(HOLES)]
    names |= {f"H{i + 1}": "M3" for i in range(len(HOLES))}
    return {"pads": pads, "tracks": [], "lines": lines, "silk": text, "p": SimpleNamespace(mask_expansion=0.05), "nets": nets, "names": names,
            "outline": (-HALF, -HALF, HALF, HALF), "cells": cells}


def stand_ins(b: dict) -> dict:
    from build123d import Align, Box, Pos
    s, low = ch.solids(), (Align.CENTER, Align.CENTER, Align.MIN)
    at = {(q[0], q[1]): (q[3], q[4]) for q in b["pads"]}
    parts = {}
    box = lambda x, y, z, w, h, t, c: s.paint(Pos(x, -y, z) * Box(w, h, t, align=low), c)
    for n, x in b["cells"].items():
        for r in ("R1", "R2", "R3", "R4"):
            parts[f"{r}{n}"] = s.axial(*at[f"{r}{n}", "1"], *at[f"{r}{n}", "2"], 1.1, 5.2, ch.BLUE)
        parts[f"D{n}"] = s.axial(*at[f"D{n}", "1"], *at[f"D{n}", "2"], 0.9, 4, ch.GLASS, s.black)
        parts[f"U{n}"], parts[f"Q{n}"] = s.dip4(x, 10.5), s.to220(x, 27.5)
        parts[f"J{n}"] = s.terminal([x - 2.54, x + 2.54], 43.8, 1, (0.75, 0.3, 0.15) if n == 8 else (0.15, 0.5, 0.25))
    parts["D80"] = s.axial(*at["D80", "1"], *at["D80", "2"], 2.6, 9.4, s.black, ch.WHITE)
    parts["S3"] = [box(6, 35, 0, 6.3, 3.2, 0.7, s.black)]
    for ref in ("J10", "J11", "J15", "JP1", "JP2", "JP4"):
        xs = sorted(x for (r, _), (x, _) in at.items() if r == ref)
        parts[ref] = s.terminal(xs, -43.5, -1, (0.2, 0.35, 0.65) if ref in ("J15", "JP1", "JP2", "JP4") else (0.75, 0.3, 0.15))
    ex, ey = ESP_AT
    for ref, y in (("A1", ey - ESP_ROW / 2), ("A2", ey + ESP_ROW / 2)):
        parts[ref] = [box(ex, y, 0, 48.3, 2.5, 8.5, s.black)]
    parts["A1"] += [box(ex, ey, 11, 55, 28.4, 1.6, (0.08, 0.1, 0.12)), box(ex - 15, ey, 12.6, 18, 16, 3, s.metal), box(ex + 25, ey, 12.6, 6, 8, 3, s.metal)]
    parts["A3"] = [box(30.7, -11.3, 2.5, 17.5, 16.5, 1.2, (0.1, 0.3, 0.6)), box(31, -11.3, 3.7, 7, 7, 3, s.black)]
    parts["F1"] = [*s.axial(44, -36, 44, -13.4, 2.6, 20, (0.85, 0.9, 0.92))]
    for i in range(4):
        parts[f"U1{i}"] = [box(13 + 8 * i, -29, 0, 3, 3, 1, s.black)]
    return parts


def main() -> None:
    from shop import pcbfab
    out = Path(__file__).parent / "out" / "whole-example"
    out.mkdir(parents=True, exist_ok=True)
    b = build()
    (out / f"{NAME}.kicad_pcb").write_text(ch.one.to_kicad(b))
    side = 2 * HALF
    print(f"{NAME}: {side:.0f} x {side:.0f} mm, {side * side / 645.16:.1f} sq in, ${side * side / 645.16 * 5:.0f} for three at OSH Park; {len(b['pads'])} pads, not routed")
    ch.one.assembled(b, out, stand_ins(b), (("front", "-48,0,-22"), ("top", "0,0,0")), 0.85)


if __name__ == "__main__":
    main()
