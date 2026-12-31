"""HALMET display board: one strip soldered across the pins of both TM1637 displays, taking six ribbon wires in and
giving the flame sensor's three wires out twice, once to the module in the case and once to the pods outside it.

Seen from the box's right-hand wall (the front, the side that is soldered). KiCad's x is the box's Y, less the middle
of the two displays; y runs down. Header row at y = 0, wires below it, and below those a bare hole for each wire's
insulation. All through-hole, two layers, no vias. The rest of the KiCad writer is qwiic-header-board's.
"""

from __future__ import annotations

import importlib.util
import sys
from dataclasses import dataclass
from pathlib import Path

_spec = importlib.util.spec_from_file_location("qwiic_model", Path(__file__).parents[1] / "qwiic-header-board" / "model.py")
one = importlib.util.module_from_spec(_spec)
sys.modules["qwiic_model"] = one
_spec.loader.exec_module(one)

NAME = "halmet-display-board"
NETS = {"GND": 1, "VCC": 2, "CLK": 3, "DIO1": 4, "DIO2": 5, "DO": 6}
RIBBON = {1: "VCC", 3: "GND", 5: "DIO1", 7: "CLK", 11: "DO", 19: "DIO2"}    # number printed at the hole -> net, left to right, as ordered
WIRES = {"VCC": 1, "GND": 3, "DIO1": 5, "CLK": 7, "DO": 6, "DIO2": 8}       # net -> ribbon wire that goes in
SENSOR = ("GND", "DO", "VCC")       # both flame-sensor sets, left to right: the one-wire bus board's order


@dataclass
class Params:
    pitch: float = 2.54
    spacing: float = 24.0       # display to display: tm_y in halmet-enclosure-mount/part-tier-row.scad
    pad_d: float = 1.7
    pin_drill: float = 1.1      # 0.64 square pins, with room for the two displays not being quite true
    wire_drill: float = 1.0
    wire_y: float = 3.2
    hold_y: float = 5.75        # bare holes the insulation passes through
    ribbon_hold: float = 1.2    # 28 AWG ribbon insulation, ~0.9
    cable_hold: float = 1.8     # the sensor wires' insulation, up to 1.7
    res_x: float = 5.08         # 10 k, quarter-watt axial, 10.16 between holes
    lane_y: float = 1.35        # tracks above the header row
    top: float = -2.3
    bottom: float = 7.2
    margin: float = 0.45
    power_w: float = 0.7
    ground_w: float = 0.4
    signal_w: float = 0.3
    mask_expansion: float = 0.05
    rev: str = "A"


def build(p: Params = Params()) -> dict:
    s, k = p.spacing / 2, p.pitch
    disp = {ref: {n: c + (i - 1.5) * k for i, n in enumerate(("GND", "VCC", dio, "CLK"))}
            for ref, c, dio in (("J1", -s, "DIO1"), ("J2", s, "DIO2"))}
    end = s + 1.5 * k
    rib = {n: (i - 2.5) * k for i, n in enumerate(RIBBON.values())}
    out = {n: -end + i * k for i, n in enumerate(SENSOR)}
    sens = {n: end + (i - 2) * k for i, n in enumerate(SENSOR)}

    pads = [(ref, str(4 - i), n, x, 0.0, p.pad_d, p.pad_d, p.pin_drill, "*") for ref, row in disp.items() for i, (n, x) in enumerate(row.items())]
    for ref, row, hold in (("J3", rib, p.ribbon_hold), ("J4", out, p.cable_hold), ("J5", sens, p.cable_hold)):
        pads += [(ref, str(i + 1), n, x, p.wire_y, p.pad_d, p.pad_d, p.wire_drill, "*") for i, (n, x) in enumerate(row.items())]
        pads += [(ref, "", None, x, p.hold_y, hold, hold, hold, "*") for x in row.values()]
    pads += [("R1", "1", "VCC", -p.res_x, 0.0, p.pad_d, p.pad_d, p.wire_drill, "*"),
             ("R1", "2", "DO", p.res_x, 0.0, p.pad_d, p.pad_d, p.wire_drill, "*")]

    a, b, w, mid = disp["J1"], disp["J2"], p.wire_y, p.wire_y / 2
    up, low, ca, cb = -p.lane_y, 4.45, 1.25, 1.95
    F, B = "F.Cu", "B.Cu"
    paths = [
        ("VCC", F, p.power_w, [(a["VCC"], mid), (sens["VCC"], mid)]),
        *[("VCC", F, p.power_w, [(x, y), (x, mid)]) for x, y in
          ((a["VCC"], 0), (b["VCC"], 0), (-p.res_x, 0), (out["VCC"], w), (rib["VCC"], w), (sens["VCC"], w))],
        ("GND", B, p.power_w, [(a["GND"], 0), (out["GND"], w)]),
        ("GND", B, p.ground_w, [(out["GND"], w), (out["GND"], low), (sens["GND"], low), (sens["GND"], w)]),
        ("GND", B, p.ground_w, [(rib["GND"], w), (rib["GND"], low)]),
        ("GND", F, p.ground_w, [(a["GND"], 0), (a["GND"], up), (b["GND"], up), (b["GND"], 0)]),
        ("CLK", B, p.signal_w, [(a["CLK"], 0), (a["CLK"], up), (b["CLK"], up), (b["CLK"], 0)]),
        ("CLK", B, p.signal_w, [(a["CLK"], 0), (a["CLK"], ca), (rib["CLK"], ca), (rib["CLK"], w)]),
        ("DIO1", B, p.signal_w, [(a["DIO1"], 0), (a["DIO1"], cb), (rib["DIO1"], cb), (rib["DIO1"], w)]),
        ("DIO2", B, p.signal_w, [(b["DIO2"], 0), (b["DIO2"], mid), (rib["DIO2"], mid), (rib["DIO2"], w)]),
        ("DO", F, p.signal_w, [(out["DO"], w), (out["DO"], low), (sens["DO"], low), (sens["DO"], w)]),
        ("DO", F, p.signal_w, [(rib["DO"], w), (rib["DO"], low)]),
        ("DO", B, p.signal_w, [(p.res_x, 0), (p.res_x, mid), (rib["DO"], mid + 0.4), (rib["DO"], w)]),
    ]
    tracks = [(n, q, r, width, layer) for n, layer, width, pts in paths for q, r in zip(pts, pts[1:])]

    text = []
    for side in ("F.SilkS", "B.SilkS"):
        text += [(x, -1.6, n[:3], side, 0.8) for row in disp.values() for n, x in row.items()]
        text += [(x, mid, n, side, 0.8) for row in (out, sens) for n, x in row.items()]
    text += [(rib[n], mid, str(pin), "F.SilkS", 0.8) for pin, n in RIBBON.items()]
    text += [(rib[n], mid, {"DIO1": "DI1", "DIO2": "DI2"}.get(n, n), "B.SilkS", 0.8) for n in RIBBON.values()]
    text += [(0, -1.6, "THIS SIDE TO WALL", "F.SilkS", 0.8), (0, 0, "10K", "F.SilkS", 0.8),
             (0, -1.6, "DISPLAY SIDE", "B.SilkS", 0.8), (0, 0, f"HALMET {p.rev}", "B.SilkS", 0.8)]
    half = end + p.pad_d / 2 + p.margin
    names = {"J1": "TM1637_glands", "J2": "TM1637_OLED", "J3": "Ribbon_6", "J4": "Flame_out", "J5": "Flame_in_case", "R1": "R_Axial_P10.16mm"}
    return {"pads": pads, "tracks": tracks, "lines": [], "silk": text, "p": p, "nets": NETS, "names": names,
            "outline": (-half, p.top, half, p.bottom)}


def stand_ins(b: dict) -> dict:
    """Display pins, resistor and wires as simple solids: y up, z = 0 on the front."""
    from build123d import Align, Box, Color, Cylinder, Pos, Rot
    low, p = (Align.CENTER, Align.CENTER, Align.MIN), b["p"]
    colours = {"J3": [(0.45, 0.25, 0.1), (0.95, 0.5, 0.1), (0.15, 0.65, 0.3), (0.55, 0.35, 0.8), (0.45, 0.25, 0.1), (0.95, 0.95, 0.95)],
               "J4": [(0.05, 0.05, 0.05), (0.9, 0.8, 0.1), (0.8, 0.1, 0.1)]}
    colours["J5"] = colours["J4"]
    parts = {}

    def add(ref, solid, color):
        solid.color = Color(*color)
        parts.setdefault(ref, []).append(solid)
    for ref in ("J1", "J2"):
        for q in b["pads"]:
            if q[0] == ref:
                add(ref, Pos(q[3], 0, -4) * Box(0.64, 0.64, 6.8, align=low), (0.8, 0.8, 0.82))
    for ref, cols in colours.items():
        d = 0.9 if ref == "J3" else 1.5
        for x, c in zip([q[3] for q in b["pads"] if q[0] == ref and q[2]], cols):
            add(ref, Pos(x, -p.wire_y, -2.4) * Cylinder(0.3, 3.2, align=low), (0.8, 0.5, 0.3))
            add(ref, Pos(x, -p.hold_y, -2.6) * Cylinder(d / 2, 4.2, align=low), c)                                   # through the bare hole
            add(ref, Pos(x, -(p.wire_y + p.hold_y) / 2, -2.6) * Box(d, p.hold_y - p.wire_y + d, d), c)                # across the back to the pad
            add(ref, Pos(x, -p.hold_y - 5, 1.6) * Rot(90, 0, 0) * Cylinder(d / 2, 11), c)                             # down and away
    add("R1", Pos(0, 0, 1.2) * Rot(0, 90, 0) * Cylinder(1.2, 6.3), (0.82, 0.7, 0.5))
    add("R1", Pos(0, 0, 1.2) * Rot(0, 90, 0) * Cylinder(0.3, 2 * p.res_x), (0.8, 0.8, 0.82))
    for sx in (-1, 1):
        add("R1", Pos(sx * p.res_x, 0, -2) * Cylinder(0.3, 3.4, align=low), (0.8, 0.8, 0.82))
    return parts


def faces(out: Path) -> None:
    """Both faces in one picture, front above."""
    from PIL import Image
    pics = [out / "fab" / f"{side}.png" for side in ("top", "bottom")]
    if all(f.exists() for f in pics):
        ims = [Image.open(f).convert("RGB") for f in pics]
        sheet = Image.new("RGB", (ims[0].width, sum(i.height for i in ims)))
        for i, im in enumerate(ims):
            sheet.paste(im, (0, i * ims[0].height))
        sheet.save(out / "faces.png")


def main() -> None:
    from shop import pcbfab
    out = Path(__file__).parent / "out"
    out.mkdir(exist_ok=True)
    b = build()
    pcb = out / f"{NAME}.kicad_pcb"
    pcb.write_text(one.to_kicad(b))
    print(pcbfab.fab(pcb, out / "fab", (2000, 700, 2.7)))
    faces(out)
    x0, y0, x1, y1 = b["outline"]
    area = (x1 - x0) * (y1 - y0) / 645.16
    print(f"{NAME}: {x1 - x0:.2f} x {y1 - y0:.2f} mm, {area:.3f} sq in, ${area * 5:.2f} for three")
    one.assembled(b, out, stand_ins(b), (("front", "-35,0,-15"),), 0.9)


if __name__ == "__main__":
    main()
