"""The whole midship board, 99 x 99 mm, two layers: eight of model.py's channels, the ESP32 in sockets, four INA226, the bilge probe's parts.

Parts and pins are symphony's diagrams/electrical/midship-board.md; the probe circuit is its research/dry-bilge/README.md (R1-R4, C1-C3 there are
R91-R94, C91-C93 here). Both fuse blocks stay off the board. The power paths and P3's sense pair are drawn here by hand; the rest is
whole_board_routes.json, written by `whole_board.py --route freerouting.jar`. Route again after moving any pad.
"""

from __future__ import annotations

import csv
import importlib.util
import json
import sys
from pathlib import Path
from types import SimpleNamespace

_spec = importlib.util.spec_from_file_location("channel_model", Path(__file__).parent / "model.py")
ch = importlib.util.module_from_spec(_spec)
sys.modules["channel_model"] = ch
_spec.loader.exec_module(ch)

NAME = "midship-whole-board"
ROUTES = Path(__file__).parent / "whole_board_routes.json"
HALF = 49.5
PITCH = 12.0
PAGE = 100.0                    # to_kicad's offset
F, B = "F.Cu", "B.Cu"
GPIO = {1: 32, 2: 33, 3: 25, 4: 26, 5: None, 6: 27, 7: 18, 8: 19}      # midship-board.md; CH5 has no pin yet
# 38-pin ESP32-WROOM-32 dev board, antenna to the left: pin names left to right, from Espressif's DevKitC V4 drawing.
ESP_TOP = ["GND", "23", "22", "TX", "RX", "21", "GND", "19", "18", "5", "17", "16", "4", "0", "2", "15", "8", "7", "6"]
ESP_LOW = ["3V3", "EN", "36", "39", "34", "35", "32", "33", "25", "26", "27", "14", "12", "GND", "13", "9", "10", "11", "5V"]
ESP_AT, ESP_ROWS = (-17.5, -19.0), (25.4, 22.86)       # the lower socket goes in whichever row fits the board bought
SENSE = {"P1": -23.5, "P2": -7.5, "P4": 8.5}
CHIPS = {"P1": (-23.5, -22, 1), "P2": (-9.5, -22, 1), "P3": (45.3, -6.5, -1), "P4": (1.5, -22, 1)}      # 1: inputs toward -y; -1: toward +y
STRAPS = {"P1": ("GND", "GND"), "P2": ("GND", "3V3"), "P3": ("3V3", "GND"), "P4": ("3V3", "3V3")}       # A1, A0: 0x40 0x41 0x44 0x45
HOLES = [(-45.5, -45.5), (45.5, -45.5), (-36, 35), (12, 35)]
ANTENNA = (-49.2, -31.0, -41.4, -7.0)
# value and LCSC part number, checked 2026-12-30 against JLCPCB's stock list
VALUES = {"R7": ("4.7k", "C23162"), "R8": ("10k", "C25804"), "C8": ("100nF", "C14663"), "R91": ("220k", "C22961"), "R92": ("10k", "C25804"),
          "R93": ("10k", "C25804"), "R94": ("10k", "C25804"), "C91": ("10nF", "C57112"), "C92": ("10uF 50V", "C13585"), "C93": ("10uF 50V", "C13585"),
          "U1": ("INA226AIDGSR", "C49851"), "S3": ("15mR 1% 3W", "C459682")}


def value(ref: str) -> tuple:
    return VALUES.get(ref) or VALUES[ref[:2]]


def build(routed: bool = True) -> dict:
    nets = {n: i + 1 for i, n in enumerate(("GND", "+12LIGHTS", "+12ALWAYS", "+12LOGIC", "3V3", "5V", "SDA", "SCL"))}
    pads, lines, text, names, cells, tracks, chips = [], [], [], {}, {}, [], {}
    top, bot = "F.SilkS", "B.SilkS"

    def put(ref, name, w, h, drill, side, pins):
        names[ref] = name
        for num, net, x, y in pins:
            if net and net not in nets:
                nets[net] = len(nets) + 1
            pads.append((ref, num, net, x, y, w, h, drill, side))

    def part(ref, name, size, *pins):
        put(ref, name, size[0], size[0], size[1], "*", pins)

    def smd(ref, name, w, h, *pins):
        put(ref, name, w, h, 0, "F", pins)

    def two(ref, name, x, y, across, a, b):
        """Surface-mount part with two pads; `across` is +1 (a left), -1 (a right) or 0 (a up)."""
        d, w, h = {"0603": (0.825, 0.8, 0.95), "1206": (1.475, 1.15, 1.8)}[name]
        kind = ("C_" if ref[0] == "C" else "R_") + name
        if across:
            smd(ref, kind, w, h, ("1", a, x - d * across, y), ("2", b, x + d * across, y))
        else:
            smd(ref, kind, h, w, ("1", a, x, y - d), ("2", b, x, y + d))
        chips[ref] = (x, y, w, h, across)

    def wire(net, w, layer, *pts):
        tracks.extend((net, a, c, w, layer) for a, c in zip(pts, pts[1:]))

    def rect(ref, x0, y0, x1, y1):
        lines.extend([(ref, (x0, y0), (x1, y0)), (ref, (x1, y0), (x1, y1)), (ref, (x1, y1), (x0, y1)), (ref, (x0, y1), (x0, y0))])

    pin_net = {str(g): f"IO{g}" for g in GPIO.values() if g} | {"21": "SDA", "22": "SCL", "GND": "GND", "3V3": "3V3", "5V": "5V", "16": "PROBE_DRIVE", "34": "PROBE_READ"}
    for n, g in GPIO.items():
        x = (n - 4.5) * PITCH
        cells[n] = x
        rail, io = "+12ALWAYS" if n == 8 else "+12LIGHTS", f"IO{g}" if g else "CH5_IN"
        a, b = x - 3.81, x + 3.81
        part(f"R4{n}", "R_Axial_P7.62", ch.RES, ("1", io, a, 3), ("2", "GND", b, 3))
        part(f"R3{n}", "R_Axial_P7.62", ch.RES, ("1", io, a, 6), ("2", f"LED{n}", b, 6))
        part(f"U{n}", "DIP-4", ch.DIP, ("1", f"LED{n}", a, 9.23), ("2", "GND", a, 11.77), ("3", "GND", b, 11.77), ("4", f"COL{n}", b, 9.23))
        part(f"R2{n}", "R_Axial_P7.62", ch.RES, ("1", f"GATE{n}", a, 16), ("2", f"COL{n}", b, 16))
        part(f"D{n}", "DO-35_P7.62", ch.RES, ("1", rail, a, 19), ("2", f"GATE{n}", b, 19))
        part(f"R1{n}", "R_Axial_P7.62", ch.RES, ("1", rail, a, 22), ("2", f"GATE{n}", b, 22))
        part(f"Q{n}", "TO-220_Vertical", ch.TO220, ("3", rail, x - 2.54, 27.5), ("2", f"OUT{n}", x, 27.5), ("1", f"GATE{n}", x + 2.54, 27.5))
        part(f"J{n}", "Screw_2_P5.08", ch.TERM, ("1", f"OUT{n}", x - 2.54, 43.8), ("2", "P3_RETURN" if n == 8 else "GND", x + 2.54, 43.8))
        rect(f"Q{n}", x - 5, 26.1, x + 5, 30.7)
        text += [(x, 0.9, f"CH{n}", top, 1.0), (x, 3, "10k", top, 0.8), (x, 6, "220", top, 0.8), (x, 10.5, "PC817", top, 0.8), (x - 2.4, 9.2, "1", top, 0.8),
                 (x, 16, "22k", top, 0.8), (x + 0.3, 19, "I< 15V", top, 0.8), (x, 22, "100k", top, 0.8), (x, 24.6, f"Q{n}", top, 0.8)]
        text += [(x - 2.54, 41.2, f"OUT{n}", bot, 0.9), (x + 2.54, 46.6, "P3-" if n == 8 else "GND", bot, 0.9)]
        # power: rail bus at y 24.6 to the source and the two gate parts; drain to the terminal
        wire(rail, 1.8, F, (x - 2.54, 24.6), (x - 2.54, 27.5))
        wire(rail, 0.5, F, (a, 19), (a, 22), (x - 2.54, 23.4))
        if n < 8:
            wire(f"OUT{n}", ch.NECK, F, (x, 27.5), (x, 30.5))
            wire(f"OUT{n}", ch.HEAVY, F, (x, 30.5), (x - 2.54, 38), (x - 2.54, 43.8))
    part("JP5", "Pin_1", (1.7, 1.0), ("1", "CH5_IN", cells[5] - 3.81, 0.4))
    wire("CH5_IN", 0.3, F, (cells[5] - 3.81, 0.4), (cells[5] - 3.81, 6))
    wire("+12LIGHTS", 3.0, F, (cells[1] - 2.54, 24.6), (cells[7] - 2.54, 24.6))
    wire("+12LIGHTS", 4.0, F, (18, 24.1), (18, -38))
    wire("+12LIGHTS", 3.0, F, (18, -38), (22.5, -43.5))
    wire("+12ALWAYS", 2.0, F, (33.5, -43.5), (33.5, -39), (40.5, -32), (40.5, 23.6), (39.46, 24.6))
    wire("+12ALWAYS", 1.5, F, (36.5, -36), (44, -36))
    wire("+12LOGIC", 1.0, B, (44, -13.4), (40.6, -13.4), (38, -16))
    wire("5V", 1.0, B, (23.5, -16), (16.34, -8.84), (5.36, -8.84), (5.36, -6.3))

    part("D80", "DO-201AD_P15.24", ch.DO201, ("1", "OUT8", 36.5, 35), ("2", "GND", 21.26, 35))
    rect("D80", 24.2, 32.3, 33.6, 37.7)
    lines.append(("D80", (31.8, 32.3), (31.8, 37.7)))
    text.append((28, 35, "D80 SB560", top, 0.9))
    wire("OUT8", ch.NECK, F, (42, 27.5), (42, 28.9), (38, 31.2))
    wire("OUT8", ch.HEAVY, F, (38, 31.2), (37, 33.5), (37, 37), (39.46, 43.8))
    # S3 and its sense pair, taken from the resistor's inner edges; pad 4 joins GND to the sense net there and nowhere else
    smd("S3", "R_2512_15mR", 1.4, 3.4, ("1", "P3_RETURN", 46.5, 35), ("2", "GND", 40.6, 35))
    smd("S3", "R_2512_15mR", 0.9, 0.5, ("4", "P3_S-", 41.55, 35))
    chips["S3"] = (43.55, 35, 0, 0, -1)
    wire("P3_RETURN", 2.5, F, (46.5, 35), (46.5, 41), (44.54, 43.8))
    wire("GND", 1.0, F, (40.4, 35), (40.4, 37.8), (43, 37.8))
    vias = [("GND", x, y, 0.8, 0.4) for x in (40.4, 41.4, 42.4, 43.4) for y in (37.3, 38.3)]
    wire("P3_RETURN", 0.2, F, (45.9, 34), (45.3, 33.4), (45.3, 32), (47.6, 29.7), (47.6, -1.6), (46.3, -2.9), (46.3, -4.3))
    wire("P3_S-", 0.2, F, (41.8, 35), (42.5, 35), (42.5, 33.85), (47.1, 29.25), (47.1, -1.3), (45.8, -2.6), (45.8, -4.3))

    ex, ey = ESP_AT
    rows = (("A1", ESP_TOP, ey - ESP_ROWS[0] / 2), ("A2", ESP_LOW, ey + ESP_ROWS[0] / 2), ("A4", ESP_LOW, ey - ESP_ROWS[0] / 2 + ESP_ROWS[1]))
    for ref, row, y in rows:
        part(ref, "Socket_1x19_P2.54", (1.7, 1.0), *[(str(i + 1), pin_net.get(p), ex + (i - 9) * 2.54, y) for i, p in enumerate(row)])
    for i, p in enumerate(ESP_LOW):       # the two lower rows are one
        if pin_net.get(p) and p not in ("GND", "5V"):
            wire(pin_net[p], 0.3, F, (ex + (i - 9) * 2.54, rows[1][2]), (ex + (i - 9) * 2.54, rows[2][2]))
    text += [(-44.6, -6.3, "25.4", top, 0.9), (-44.6, -8.84, "22.9", top, 0.9), (-45.4, -19, "ANT", top, 1.2), (9.2, -19, "USB", top, 1.2)]

    part("J10", "Screw_2_P5.08", ch.TERM, ("1", "+12LIGHTS", 22.5, -43.5), ("2", "GND", 27.58, -43.5))
    part("J11", "Screw_2_P5.08", ch.TERM, ("1", "+12ALWAYS", 33.5, -43.5), ("2", "GND", 38.58, -43.5))
    for p, x in SENSE.items():
        part(f"J{p}", "Screw_3_P5.08", ch.TERM, *[(str(i + 1), f"{p}_{s}", x + (i - 1) * 5.08, -43.5) for i, s in enumerate(("S+", "S-", "V"))])
        text += [(x, -37.9, f"{p}: S+ S- V", top, 0.9)] + [(x + (i - 1) * 5.08, -40.9, s, bot, 0.9) for i, s in enumerate(("S+", "S-", "V"))]
    part("J15", "Screw_2_P5.08", ch.TERM, ("1", "PROBE_A", -39.5, -43.5), ("2", "PROBE_B", -34.42, -43.5))
    text += [(24.6, -37.9, "+ LIGHTS", top, 0.9), (37.6, -37.9, "+ ALWAYS", top, 0.9), (-37, -37.9, "PROBE A B", top, 0.9)]
    text += [(x, -40.9, s, bot, 0.9) for x, s in ((22.5, "+LTS"), (27.58, "GND"), (33.5, "+ALW"), (38.58, "GND"), (-39.5, "A"), (-34.42, "B"))]

    part("F1", "Fuse_5x20_clips_1A", (2.4, 1.3), ("1", "+12ALWAYS", 44, -36), ("2", "+12LOGIC", 44, -13.4))
    text.append((44, -24.7, "F1 1A", top, 0.9))
    part("A3", "Buck_module", (1.8, 1.0), *[(str(i + 1), n, x, y) for i, (n, x, y) in enumerate((("+12LOGIC", 38, -16), ("GND", 38, -7.2), ("5V", 23.5, -16), ("GND", 23.5, -7.2)))])
    rect("A3", 21.8, -19.6, 39.2, -3)
    text += [(35.2, -16, "IN+", top, 0.9), (35.2, -7.2, "IN-", top, 0.9), (26.5, -16, "5V", top, 0.9), (26.7, -7.2, "OUT-", top, 0.9), (30.7, -11.6, "BUCK 12V-5V", top, 0.9)]

    for i, (p, (x, y, s)) in enumerate(CHIPS.items()):
        plus, minus = ("P3_RETURN", "P3_S-") if p == "P3" else (f"{p}_S+", f"{p}_S-")
        inner, outer = [*STRAPS[p], None, "SDA", "SCL"], [plus, minus, f"{p}_VBUS", "GND", "3V3"]
        smd(f"U1{i}", "INA226_VSSOP-10", 0.3, 1.45, *[(str(k + 1), n, x + s * (k - 2) * 0.5, y + s * 2.2) for k, n in enumerate(inner)],
            *[(str(10 - k), n, x + s * (k - 2) * 0.5, y - s * 2.2) for k, n in enumerate(outer)])
        lines += [(f"U1{i}", (x - 1.5, y - 1.2), (x - 1.5, y + 1.2)), (f"U1{i}", (x + 1.5, y - 1.2), (x + 1.5, y + 1.2)), (f"U1{i}", (x - s * 1.5, y + s * 1.2), (x - s * 1.9, y + s * 1.2))]
        dx, dy, cx, cy = (-0.4, 5.9, -2.2, 3.9) if s < 0 else (-0.1, -5.0, 2.0, -4.2)
        two(f"R8{i}", "0603", x + dx, y + dy, 0, *((f"{p}_VBUS", "+12ALWAYS") if s < 0 else (f"{p}_V", f"{p}_VBUS")))
        two(f"C8{i}", "0603", x + cx, y + cy, s, "GND", "3V3")
        text.append((x, y, p, top, 0.9))
    two("R70", "0603", -33.5, -27, 0, "3V3", "SDA")
    two("R71", "0603", -36, -27, 0, "3V3", "SCL")
    two("C92", "1206", -39.4, -35.3, -1, "PROBE_A", "PROBE_AC")
    two("C93", "1206", -33.4, -35.3, 1, "PROBE_B", "PROBE_BC")
    two("R92", "0603", -39, -23, 0, "PROBE_AC", "PROBE_NODE")
    two("R93", "0603", -30.5, -26, 0, "PROBE_BC", "GND")
    two("R91", "0603", -34, -20, 1, "PROBE_NODE", "PROBE_DRIVE")
    two("C91", "0603", -38, -17, 0, "PROBE_NODE", "GND")
    two("R94", "0603", -34, -16, 1, "PROBE_NODE", "PROBE_READ")

    pads += [(f"H{i + 1}", "", None, x, y, 3.2, 3.2, 3.2, "*") for i, (x, y) in enumerate(HOLES)]
    names |= {f"H{i + 1}": "M3" for i in range(len(HOLES))}
    text += [(-6, -34.9, "MIDSHIP BOARD B", bot, 1.4), (30, -34, "FUSE BOTH FEEDS", bot, 1.2), (12, 31.3, "TABS ARE LIVE", bot, 1.0), (-6, 32.4, "TABS ARE LIVE", top, 1.0)]

    e, (x0, y0, x1, y1) = HALF - 0.5, ANTENNA
    zones = [{"net": None, "layers": [F, B], "points": [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]},
             {"net": "GND", "layers": [B], "points": [(-e, -e), (e, -e), (e, e), (-e, e)]},
             {"net": "GND", "layers": [F], "points": [(-e, -e), (e, -e), (e, e), (-e, e)]}]
    fixed = len(tracks)
    if routed:
        saved = json.loads(ROUTES.read_text())
        tracks += [(n, tuple(a), tuple(c), w, la) for n, a, c, w, la in saved["tracks"]]
        vias += [tuple(v) for v in saved["vias"]]
        for z, f in zip(zones, saved["fills"]):
            z["fills"] = [(la, [tuple(q) for q in ps]) for la, ps in f]
    return {"pads": pads, "tracks": tracks, "vias": vias, "zones": zones, "ties": {"S3": "2, 4"}, "lines": lines, "silk": text,
            "p": SimpleNamespace(mask_expansion=0.05), "nets": nets, "names": names, "outline": (-HALF, -HALF, HALF, HALF), "cells": cells, "smd": chips, "fixed": fixed}


def stitching(b: dict) -> list:
    """GND vias on a 6 mm grid, where nothing else is within reach on either layer, so the two pours are one."""
    from shapely.geometry import LineString, Point, box
    from shapely.ops import unary_union
    busy = [box(q[3] - q[5] / 2, q[4] - q[6] / 2, q[3] + q[5] / 2, q[4] + q[6] / 2) for q in b["pads"]]
    busy += [LineString([a, c]).buffer(w / 2) for n, a, c, w, _ in b["tracks"]] + [Point(v[1], v[2]).buffer(v[3] / 2) for v in b["vias"]]
    busy += [Point(h).buffer(3.2) for h in HOLES] + [box(*ANTENNA)]
    keep = unary_union(busy).buffer(0.3 + 0.35)
    grid = [i * 3.0 for i in range(-15, 16)]
    out = []
    for y in grid:
        for x in grid:
            p = Point(x, y)
            if not keep.contains(p) and all(p.distance(Point(v[1], v[2])) > 5.5 for v in out):
                out.append(("GND", x, y, 0.7, 0.35))
    return out


def route(jar: Path) -> None:
    from shop import pcbfab
    b = build(routed=False)
    off = lambda p: [round(p[0] - PAGE, 4), round(p[1] - PAGE, 4)]
    r = pcbfab.route(ch.one.to_kicad(b), jar)
    key = lambda n, a, c, la: (n, la, frozenset((round(p[0], 3), round(p[1], 3)) for p in (a, c)))
    drawn = {key(n, a, c, la) for n, a, c, _, la in b["tracks"]}
    drawn_vias = {(v[0], round(v[1], 3), round(v[2], 3)) for v in b["vias"]}
    new = [[n, off(a), off(c), w, la] for n, a, c, w, la in r["tracks"]]
    new = [t for t in new if key(t[0], t[1], t[2], t[4]) not in drawn]
    vias = [[n, *off((x, y)), s, d] for n, x, y, s, d in r["vias"]]
    vias = [v for v in vias if (v[0], round(v[1], 3), round(v[2], 3)) not in drawn_vias]
    b["tracks"] += new
    b["vias"] += vias
    more = stitching(b)
    b["vias"] += more
    fills = [[[la, [off(q) for q in ps]] for la, ps in z] for z in pcbfab.fill(ch.one.to_kicad(b))]
    ROUTES.write_text(json.dumps({"tracks": sorted(new, key=str), "vias": sorted(vias, key=str) + [list(v) for v in more], "fills": fills}).replace("], [[", "],\n[[") + "\n")
    print(f"routed: {len(new)} tracks, {len(vias)} vias, {len(more)} stitching vias")


def assembly(b: dict, out: Path) -> None:
    """JLCPCB's two files for the parts it fits: what they are, and where."""
    rows: dict = {}
    middle = dict(b["smd"])
    for i, (x, y, s) in enumerate(CHIPS.values()):
        middle[f"U1{i}"] = (x, y, 0, 0, 2 * s)
    for ref in middle:
        rows.setdefault((*value(ref), b["names"][ref]), []).append(ref)
    with (out / f"{NAME}-bom.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
        w.writerows([v, ",".join(sorted(refs)), name, lcsc] for (v, lcsc, name), refs in sorted(rows.items()))
    turn = {1: 0, -1: 180, 0: 270, 2: 90, -2: 270}       # counter-clockwise from KiCad's own footprint
    with (out / f"{NAME}-positions.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        w.writerows([ref, f"{PAGE + q[0]:.3f}mm", f"{-(PAGE + q[1]):.3f}mm", "Top", turn[q[4]]] for ref, q in sorted(middle.items()))


def stand_ins(b: dict) -> dict:
    from build123d import Align, Box, Pos
    s, low = ch.solids(), (Align.CENTER, Align.CENTER, Align.MIN)
    at = {(q[0], q[1]): (q[3], q[4]) for q in b["pads"]}
    parts = {}
    orange, green, blue = (0.75, 0.3, 0.15), (0.15, 0.5, 0.25), (0.2, 0.35, 0.65)

    def box(x, y, z, w, h, t, c):
        return s.paint(Pos(x, -y, z) * Box(w, h, t, align=low), c)
    for n, x in b["cells"].items():
        for r in ("R1", "R2", "R3", "R4"):
            parts[f"{r}{n}"] = s.axial(*at[f"{r}{n}", "1"], *at[f"{r}{n}", "2"], 1.1, 5.2, ch.BLUE)
        parts[f"D{n}"] = s.axial(*at[f"D{n}", "1"], *at[f"D{n}", "2"], 0.9, 4, ch.GLASS, s.black)
        parts[f"U{n}"], parts[f"Q{n}"] = s.dip4(x, 10.5), s.to220(x, 27.5)
        parts[f"J{n}"] = s.terminal([x - 2.54, x + 2.54], 43.8, 1, orange if n == 8 else green)
    parts["D80"] = s.axial(*at["D80", "1"], *at["D80", "2"], 2.6, 9.4, s.black, ch.WHITE)
    for ref, (x, y, w, h, across) in b["smd"].items():
        if ref == "S3":
            parts[ref] = [box(x, y, 0, 6.3, 3.2, 0.7, s.black)]
        else:
            size = (3.2, 1.6) if "1206" in b["names"][ref] else (1.6, 0.8)
            parts[ref] = [box(x, y, 0, *(size if across else size[::-1]), 1.5 if size[0] > 2 else 0.6, (0.7, 0.6, 0.45) if ref[0] == "C" else s.black)]
    for ref in ("J10", "J11", "J15", "JP1", "JP2", "JP4"):
        xs = sorted(x for (r, _), (x, _) in at.items() if r == ref)
        parts[ref] = s.terminal(xs, -43.5, -1, orange if ref in ("J10", "J11") else blue)
    ex, ey = ESP_AT
    for ref, y in (("A1", ey - ESP_ROWS[0] / 2), ("A2", ey + ESP_ROWS[0] / 2)):
        parts[ref] = [box(ex, y, 0, 48.3, 2.5, 8.5, s.black)]
    parts["A1"] += [box(ex, ey, 11, 48.3, 27.9, 1.6, (0.08, 0.1, 0.12)), box(ex - 18, ey, 12.6, 25.5, 18, 0.8, (0.08, 0.1, 0.12)), box(ex - 14.5, ey, 13.4, 18, 16, 2.4, s.metal),
                    box(ex + 21.5, ey, 12.6, 6, 8, 3, s.metal)]
    parts["A3"] = [box(30.7, -11.3, 2.5, 17, 16.5, 1.2, (0.1, 0.3, 0.6)), box(31, -11.3, 3.7, 7, 7, 3, s.black)]
    parts["F1"] = [*s.axial(44, -36, 44, -13.4, 2.6, 20, (0.85, 0.9, 0.92))]
    for i, (x, y, _) in enumerate(CHIPS.values()):
        parts[f"U1{i}"] = [box(x, y, 0, 3, 3, 1, s.black)]
    return parts


def main() -> None:
    from shop import pcbfab
    if sys.argv[1:2] == ["--route"]:
        route(Path(sys.argv[2]))
    out = Path(__file__).parent / "out" / "whole-board"
    out.mkdir(parents=True, exist_ok=True)
    b = build()
    pcb = out / f"{NAME}.kicad_pcb"
    pcb.write_text(ch.one.to_kicad(b))
    print(pcbfab.fab(pcb, out / "fab", (1400, 1400, 1.0)))
    assembly(b, out / "fab")
    print(f"{NAME}: {2 * HALF:.0f} x {2 * HALF:.0f} mm, {len(b['pads'])} pads, {len(b['tracks'])} tracks, {len(b['vias'])} vias")
    ch.one.assembled(b, out, stand_ins(b), (("front", "-48,0,-22"), ("top", "0,0,0")), 0.85)


if __name__ == "__main__":
    main()
