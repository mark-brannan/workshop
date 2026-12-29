"""Masthead sky-sensor board: the schematic, written as a KiCad 9 project.

Everything is drawn here, the symbols too, so the project opens and checks with no outside library.
Writes out/masthead-sky-sensor.kicad_{pro,sch,sym} and out/sym-lib-table; where the box has KiCad (shop.pcbfab)
it also runs the electrical rule check, writes out/nets.csv from KiCad's own netlist, and draws out/masthead-sky-sensor.png.

Lengths are in grid steps of 2.54 mm. On the sheet y runs down; inside a symbol y runs up (KiCad's own axes).
"""

from __future__ import annotations

import json
import uuid
from dataclasses import dataclass, field
from pathlib import Path

NAME = "masthead-sky-sensor"
G = 2.54
PIN = 2                       # pin length, grid steps
DATE = "2026-12-28"
ROOT = str(uuid.uuid5(uuid.NAMESPACE_URL, f"workshop/{NAME}"))


@dataclass(frozen=True)
class Params:
    """Values a bench test may change."""
    r_cable: str = "2.2k"     # pull-up on each cable line at this end; the cabin end sets the rest (30 mA a line in all)
    r_local: str = "4.7k"     # 3.3 V bus pull-up: weak, because the P82B96's low rises with the current it sinks
    r_uv: str = "3.3M 1%"     # AS7331 reference, fixed by its datasheet


P = Params()


# ---------------------------------------------------------------- symbols

@dataclass
class Sym:
    prefix: str
    pins: list                                     # (number, name, type, x, y, side); side = which edge the pin sits on
    box: tuple | None = None                       # half width, half height
    art: list = field(default_factory=list)        # polylines, each a list of points
    ref_at: tuple = (0, 0)
    val_at: tuple = (0, 0)
    justify: str = "left"
    pin_len: float = PIN
    names: bool = True
    power: bool = False


def _ic(prefix: str, hw: float, hh: float, left=(), right=(), top=(), bottom=()) -> Sym:
    """A box with pins on its edges; each pin is (number, name, type, offset along the edge from the centre)."""
    pins = [(n, m, t, -hw - PIN, o, "left") for n, m, t, o in left]
    pins += [(n, m, t, hw + PIN, o, "right") for n, m, t, o in right]
    pins += [(n, m, t, o, hh + PIN, "top") for n, m, t, o in top]
    pins += [(n, m, t, o, -hh - PIN, "bottom") for n, m, t, o in bottom]
    x, justify = (min(p[3] for p in top) - 0.6, "right") if top else (-hw, "left")     # names clear of the top pins
    return Sym(prefix, pins, (hw, hh), ref_at=(x, hh + 1.5), val_at=(x, hh + 0.6), justify=justify)


def _two(prefix: str, art: list, box: tuple | None = None) -> Sym:
    """A two-pin part standing upright, pin 1 at the top."""
    return Sym(prefix, [("1", "1", "passive", 0, 2, "top"), ("2", "2", "passive", 0, -2, "bottom")], box, art,
               ref_at=(1, 0.4), val_at=(1, -0.5), pin_len=1, names=False)


def _supply(name: str) -> Sym:
    return Sym("#PWR", [("1", name, "power_in", 0, 0, "bottom")], None,
               [[(0, 0), (0, 1)], [(-0.3, 0.5), (0, 1), (0.3, 0.5)]], val_at=(0, 1.5), justify="", pin_len=0,
               names=False, power=True)


SYMS: dict[str, Sym] = {
    "R": _two("R", [], (0.4, 1)),
    "C": _two("C", [[(-0.8, 0.2), (0.8, 0.2)], [(-0.8, -0.2), (0.8, -0.2)], [(0, 1), (0, 0.2)], [(0, -1), (0, -0.2)]]),
    # pin 1 is the cathode, on both diodes, as in KiCad's own footprints
    "D_Schottky": Sym("D", [("2", "A", "passive", -2, 0, "left"), ("1", "K", "passive", 2, 0, "right")], None,
                      [[(-0.5, 0.5), (-0.5, -0.5), (0.5, 0), (-0.5, 0.5)], [(-1, 0), (1, 0)],
                       [(0.25, 0.3), (0.25, 0.5), (0.5, 0.5), (0.5, -0.5), (0.75, -0.5), (0.75, -0.3)]],
                      ref_at=(-1, 1.8), val_at=(-1, 1), pin_len=1, names=False),
    "D_TVS": Sym("D", [("1", "K", "passive", 0, 2, "top"), ("2", "A", "passive", 0, -2, "bottom")], None,
                 [[(-0.5, -0.5), (0.5, -0.5), (0, 0.5), (-0.5, -0.5)], [(0, 1), (0, -1)],
                  [(-0.8, 0.2), (-0.5, 0.5), (0.5, 0.5), (0.8, 0.8)]],
                 ref_at=(1, 0.4), val_at=(1, -0.5), pin_len=1, names=False),
    "D_ESD_dual": Sym("D", [("1", "K1", "passive", -1, 3, "top"), ("2", "K2", "passive", 1, 3, "top"),
                            ("3", "COM", "passive", 0, -3, "bottom")], (2, 2),
                      [[(x + a, y) for a, y in s] for x in (-1, 1) for s in (
                          [(0, 2), (0, -1.5)], [(-0.4, 1.1), (0.4, 1.1), (0, 0.4), (-0.4, 1.1)], [(-0.5, 0.4), (0.5, 0.4)],
                          [(-0.4, -0.6), (0.4, -0.6), (0, 0.1), (-0.4, -0.6)], [(-0.5, 0.1), (0.5, 0.1)])]
                      + [[(-1, -1.5), (1, -1.5)], [(0, -1.5), (0, -2)]],
                      ref_at=(2.5, 0.4), val_at=(2.5, -0.5), pin_len=1, names=False),
    "Cable_6": _ic("J", 3, 6, right=[("1", "+12V", "passive", 5), ("2", "GND", "passive", 3), ("3", "SDA", "passive", 1),
                                     ("4", "GND", "passive", -1), ("5", "SCL", "passive", -3), ("6", "GND", "passive", -5)]),
    "P82B96": _ic("U", 5, 5,
                  left=[("2", "RX", "input", 3), ("3", "TX", "open_collector", 1),
                        ("6", "RY", "input", -1), ("5", "TY", "open_collector", -3)],
                  right=[("1", "SX", "bidirectional", 2), ("7", "SY", "bidirectional", -2)],
                  top=[("8", "VCC", "power_in", 0)], bottom=[("4", "GND", "power_in", 0)]),
    "HT7533-1": _ic("U", 4, 3, left=[("2", "VIN", "power_in", 1)], right=[("3", "VOUT", "power_out", 1)],
                    bottom=[("1", "GND", "power_in", 0)]),
    "XC6206P182MR": _ic("U", 4, 3, left=[("3", "VIN", "power_in", 1)], right=[("2", "VOUT", "power_out", 1)],
                        bottom=[("1", "VSS", "power_in", 0)]),
    "TCA9509": _ic("U", 5, 6, left=[("6", "SDAB", "bidirectional", 3), ("7", "SCLB", "bidirectional", -1)],
                   right=[("3", "SDAA", "bidirectional", 3), ("2", "SCLA", "bidirectional", -1), ("5", "EN", "input", -5)],
                   top=[("8", "VCCB", "power_in", -2), ("1", "VCCA", "power_in", 2)], bottom=[("4", "GND", "power_in", 0)]),
    "VEML7700": _ic("U", 5, 4, left=[("4", "SDA", "bidirectional", 2), ("1", "SCL", "input", -2)],
                    top=[("2", "VDD", "power_in", 0)], bottom=[("3", "GND", "power_in", 0)]),
    "AS7341": _ic("U", 5, 4, left=[("8", "SDA", "bidirectional", 2), ("2", "SCL", "input", -2)],
                  right=[("4", "LDR", "passive", 2), ("7", "INT", "open_collector", 0), ("6", "GPIO", "bidirectional", -2)],
                  top=[("1", "VDD", "power_in", 0)], bottom=[("3", "GND", "power_in", -2), ("5", "PGND", "power_in", 2)]),
    "AS7331": _ic("U", 8, 7, left=[("12", "SDA", "bidirectional", 5), ("13", "SCL", "input", 2), ("14", "A0", "input", -2),
                                   ("7", "A1", "input", -4), ("8", "SYN", "input", -6)],
                  right=[("4", "REXT", "passive", 4), ("9", "READY", "output", -4)],
                  top=[("10", "VDDD", "power_in", -2), ("3", "VDDA", "power_in", 2)],
                  bottom=[("11", "VSSD", "power_in", -6), ("1", "VSSA", "power_in", -4), ("2", "VSSA", "power_in", -2),
                          ("5", "VSSA", "power_in", 0), ("6", "VSSA", "power_in", 2), ("15", "VSSA", "power_in", 4),
                          ("16", "VSSA", "power_in", 6)]),
    "MLX90632": _ic("U", 5, 4, left=[("1", "SDA", "bidirectional", 2), ("4", "SCL", "input", -2)],
                    right=[("5", "ADDR", "input", 0)],
                    top=[("2", "VDD", "power_in", 0)], bottom=[("3", "GND", "power_in", 0)]),
    "GND": Sym("#PWR", [("1", "GND", "power_in", 0, 0, "top")], None,
               [[(0, 0), (0, -0.4)], [(-0.6, -0.4), (0.6, -0.4), (0, -1), (-0.6, -0.4)]], val_at=(0, -1.5), justify="",
               pin_len=0, names=False, power=True),
    "+12V": _supply("+12V"), "+3V3": _supply("+3V3"), "+1V8": _supply("+1V8"),
    "PWR_FLAG": Sym("#FLG", [("1", "pwr", "power_out", 0, 0, "bottom")], None,
                    [[(0, 0), (0, 0.5), (-0.4, 0.75), (0, 1), (0.4, 0.75), (0, 0.5)]], val_at=(0, 1.5), justify="",
                    pin_len=0, names=False, power=True),
}


# ---------------------------------------------------------------- parts: value, footprint, LCSC number, datasheet

SO8 = "Package_SO:VSSOP-8_3x3mm_P0.65mm"
C100N = ("100n 50V", "Capacitor_SMD:C_0603_1608Metric", "C14663", "")
C1U = ("1u 50V", "Capacitor_SMD:C_0603_1608Metric", "C15849", "")
C10U = ("10u 25V", "Capacitor_SMD:C_1206_3216Metric", "C77093", "")
R0603 = "Resistor_SMD:R_0603_1608Metric"
R0805 = "Resistor_SMD:R_0805_2012Metric"
PARTS = {
    "Cable_6": ("KF2EDGR-3.5-6P", "Connector_Phoenix_MC:PhoenixContact_MC_1,5_6-G-3.5_1x06_P3.50mm_Horizontal", "C441175", ""),
    "D_Schottky": ("SS14", "Diode_SMD:D_SMA", "C2480", ""),
    "D_TVS": ("SMAJ15A", "Diode_SMD:D_SMA", "C113958", ""),
    "D_ESD_dual": ("PESD15VL2BT", "Package_TO_SOT_SMD:SOT-23-3", "C38838", "https://www.nexperia.com/pip/PESD15VL2BT"),
    "P82B96": ("P82B96DGKR", SO8, "C2652360", "https://www.ti.com/lit/ds/symlink/p82b96.pdf"),
    "HT7533-1": ("HT7533-1", "Package_TO_SOT_SMD:SOT-89-3", "C14289", "https://www.holtek.com/documents/10179/116711/HT75xx-1v250.pdf"),
    "XC6206P182MR": ("XC6206P182MR", "Package_TO_SOT_SMD:SOT-23-3", "C21659", "https://www.torexsemi.com/file/xc6206/XC6206.pdf"),
    "TCA9509": ("TCA9509DGKR", SO8, "C478462", "https://www.ti.com/lit/ds/symlink/tca9509.pdf"),
    # No footprint: KiCad ships none for these three. They are drawn with the layout.
    "VEML7700": ("VEML7700-TT", "", "C1850416", "https://www.vishay.com/docs/84286/veml7700.pdf"),
    "AS7331": ("AS7331-AQFM", "", "C20482877", "https://look.ams-osram.com/m/1856fd2c69c35605/original/AS7331-Spectral-UVA-B-C-Sensor.pdf"),
    "MLX90632": ("MLX90632SLD-DCB-000-RE", "", "C7541116",
                 "https://www.melexis.com/-/media/files/documents/datasheets/mlx90632-datasheet-melexis.pdf"),
    "AS7341": ("AS7341-DLGM", "Package_LGA:AMS_OLGA-8_2x3.1mm_P0.8mm", "C2649486",
               "https://look.ams-osram.com/m/24266a3e584de4db/original/AS7341-DS000504.pdf"),
}


# ---------------------------------------------------------------- the sheet

class Sheet:
    def __init__(self) -> None:
        self.parts: list = []        # (symbol, reference, (value, footprint, lcsc, datasheet), x, y)
        self.wires: list = []        # ((x, y), (x, y))
        self.labels: list = []       # (net, x, y)
        self.nc: list = []           # (x, y)
        self.text: list = []         # (string, x, y, size)
        self.frames: list = []       # (x0, y0, x1, y1)
        self._hidden = 0

    def part(self, sym: str, ref: str, x: float, y: float, spec: tuple | None = None) -> None:
        self.parts.append((sym, ref, spec or PARTS[sym], x, y))

    def power(self, sym: str, *at: tuple) -> None:
        for x, y in at:
            self._hidden += 1
            self.parts.append((sym, f"{SYMS[sym].prefix}{self._hidden:02d}", (sym, "", "", ""), x, y))

    def wire(self, *pts: tuple) -> None:
        self.wires += list(zip(pts, pts[1:]))

    def label(self, net: str, x: float, y: float) -> None:
        self.labels.append((net, x, y))

    def block(self, title: str, x0: float, y0: float, x1: float, y1: float) -> None:
        self.frames.append((x0, y0, x1, y1))
        self.text.append((title, x0 + 1, y0 + 1.5, 2.0))

    def note(self, s: str, x: float, y: float) -> None:
        self.text.append((s, x, y, 1.27))

    def pin_points(self) -> list:
        return [(x + p[3], y - p[4]) for s, _, _, x, y in self.parts for p in SYMS[s].pins]

    def junctions(self) -> list:
        """Every point where three or more wire ends, pins or passing wires meet."""
        ends = [p for w in self.wires for p in w]
        pins = self.pin_points()
        out = []
        for pt in sorted(set(ends)):
            through = sum(1 for a, b in self.wires if pt not in (a, b)
                          and min(a[0], b[0]) <= pt[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= pt[1] <= max(a[1], b[1]))
            if ends.count(pt) + pins.count(pt) + 2 * through >= 3:
                out.append(pt)
        return out


def build() -> Sheet:
    s = Sheet()

    s.block("Mast cable: 12 V in", 5, 7, 45, 33)
    s.part("Cable_6", "J1", 12, 20)
    s.wire((17, 15), (22, 15))
    s.label("VCABLE", 18, 15)
    s.part("D_Schottky", "D1", 24, 15)
    s.wire((26, 15), (31, 15), (38, 15))
    s.power("+12V", (31, 15))
    s.power("PWR_FLAG", (38, 15), (38, 24))
    s.wire((31, 15), (31, 16))
    s.part("D_TVS", "D2", 31, 18)
    s.wire((38, 24), (38, 25))
    s.power("GND", (31, 20), (38, 25), (18, 17), (18, 21), (18, 25))
    s.wire((17, 17), (18, 17))
    s.wire((17, 21), (18, 21))
    s.wire((17, 25), (18, 25))
    s.wire((17, 19), (20, 19))
    s.label("SDA_CABLE", 20, 19)
    s.wire((17, 23), (20, 23))
    s.label("SCL_CABLE", 20, 23)
    s.note("Cat5 pairs: 1+2 power, 3+4 data, 5+6 clock. Fourth pair doubles 1+2.\n"
           "The cabin end sends a regulated 12 V: the P82B96 takes 15 V at most.", 7, 30)

    s.block("Long-cable buffer: 12 V cable to 3.3 V bus", 47, 7, 93, 38)
    s.part("P82B96", "U1", 70, 22)
    s.wire((48, 19), (53, 19), (57, 19), (62, 19), (63, 19))
    s.label("SDA_CABLE", 48, 19)
    s.wire((62, 19), (62, 21), (63, 21))
    s.wire((48, 25), (55, 25), (61, 25), (62, 25), (63, 25))
    s.label("SCL_CABLE", 48, 25)
    s.wire((62, 25), (62, 23), (63, 23))
    s.part("R", "R1", 57, 15, (P.r_cable, R0805, "C17520", ""))
    s.part("R", "R2", 61, 15, (P.r_cable, R0805, "C17520", ""))
    s.power("+12V", (57, 13), (61, 13), (70, 13))
    s.wire((57, 17), (57, 19))
    s.wire((61, 17), (61, 25))
    s.wire((53, 19), (53, 28))
    s.wire((55, 25), (55, 28))
    s.part("D_ESD_dual", "D3", 54, 31)
    s.wire((70, 15), (70, 13), (77, 13))
    s.part("C", "C1", 77, 15, C100N)
    s.power("GND", (54, 34), (77, 17), (70, 29))
    s.wire((77, 20), (84, 20), (89, 20))
    s.label("SDA_3V3", 89, 20)
    s.wire((77, 24), (88, 24), (89, 24))
    s.label("SCL_3V3", 89, 24)
    s.part("R", "R3", 84, 16, (P.r_local, R0603, "C23162", ""))
    s.part("R", "R4", 88, 16, (P.r_local, R0603, "C23162", ""))
    s.power("+3V3", (84, 14), (88, 14))
    s.wire((84, 18), (84, 20))
    s.wire((88, 18), (88, 24))

    s.block("Low-level restorer and 1.8 V shift", 94, 7, 136, 38)
    s.part("TCA9509", "U2", 114, 22)
    s.wire((99, 19), (107, 19))
    s.label("SDA_3V3", 99, 19)
    s.wire((99, 23), (107, 23))
    s.label("SCL_3V3", 99, 23)
    s.wire((121, 19), (126, 19))
    s.label("SDA_1V8", 126, 19)
    s.wire((121, 23), (126, 23))
    s.label("SCL_1V8", 126, 23)
    s.wire((121, 27), (123, 27))
    s.power("+1V8", (123, 27), (116, 12))
    s.power("+3V3", (112, 12))
    s.wire((112, 14), (112, 12), (101, 12))
    s.wire((116, 14), (116, 12), (124, 12))
    s.part("C", "C2", 101, 14, C100N)
    s.part("C", "C3", 124, 14, C100N)
    s.power("GND", (101, 16), (124, 16), (114, 30))
    s.note("No pull-ups on the 1.8 V side: U2 has its own 1 mA source.\n"
           "U1 pulls the 3.3 V side no lower than 0.67 V. U5 needs 0.4 V and U6 0.54 V;\n"
           "U2 reads up to 0.96 V as low and drives them at 0.3 V or less.", 96, 34)

    s.block("3.3 V supply", 5, 41, 50, 58)
    s.part("HT7533-1", "U3", 27, 50)
    s.wire((15, 49), (21, 49))
    s.wire((33, 49), (39, 49))
    s.part("C", "C4", 15, 51, C10U)
    s.part("C", "C5", 39, 51, C10U)
    s.power("+12V", (15, 49))
    s.power("+3V3", (39, 49))
    s.power("GND", (15, 53), (39, 53), (27, 55))

    s.block("1.8 V supply", 52, 41, 97, 58)
    s.part("XC6206P182MR", "U4", 74, 50)
    s.wire((62, 49), (68, 49))
    s.wire((80, 49), (86, 49))
    s.part("C", "C6", 62, 51, C1U)
    s.part("C", "C7", 86, 51, C1U)
    s.power("+3V3", (62, 49))
    s.power("+1V8", (86, 49))
    s.power("GND", (62, 53), (86, 53), (74, 55))

    def sensor(sym: str, ref: str, x: float, rail: str, bus: str, cap: str, title: str) -> None:
        s.block(title, x - 17, 61, x + 16, 94)
        s.part(sym, ref, x, 78)
        s.wire((x - 14, 76), (x - 7, 76))
        s.label(f"SDA_{bus}", x - 14, 76)
        s.wire((x - 14, 80), (x - 7, 80))
        s.label(f"SCL_{bus}", x - 14, 80)
        s.wire((x, 72), (x, 69), (x + 9, 69))
        s.power(rail, (x, 69))
        s.part("C", cap, x + 9, 71, C100N)
        s.power("GND", (x + 9, 73))

    sensor("VEML7700", "U5", 22, "+3V3", "1V8", "C8", "Lux, 0x10")
    s.power("GND", (22, 84))
    sensor("AS7341", "U6", 57, "+1V8", "1V8", "C9", "Colour, 0x39")
    s.power("GND", (55, 84), (59, 84))
    s.nc += [(64, 76), (64, 78), (64, 80)]
    sensor("MLX90632", "U8", 134, "+3V3", "3V3", "C12", "Sky infrared, 0x3A")
    s.wire((141, 78), (144, 78), (144, 80))
    s.part("R", "R6", 144, 82, ("10k", R0603, "C25804", ""))
    s.power("GND", (134, 84), (144, 84))

    s.block("UV-A, UV-B, UV-C, 0x74", 75, 61, 115, 94)
    s.part("AS7331", "U7", 96, 80)
    s.wire((79, 75), (86, 75))
    s.label("SDA_3V3", 79, 75)
    s.wire((79, 78), (86, 78))
    s.label("SCL_3V3", 79, 78)
    for y in (82, 84, 86):
        s.wire((86, y), (84, y))
    s.wire((84, 82), (84, 84), (84, 86), (84, 88))
    s.wire((94, 71), (94, 67), (98, 67), (98, 71))
    s.wire((94, 67), (81, 67))
    s.wire((98, 67), (108, 67))
    s.power("+3V3", (94, 67))
    s.part("C", "C10", 81, 69, C100N)
    s.part("C", "C11", 108, 69, C100N)
    s.wire((106, 76), (108, 76), (108, 78))
    s.part("R", "R5", 108, 80, (P.r_uv, R0603, "C26096", ""))
    s.nc.append((106, 84))
    s.wire(*[(x, 90) for x in range(90, 103, 2)])
    for x in range(90, 103, 2):
        s.wire((x, 89), (x, 90))
    s.power("GND", (81, 71), (108, 71), (108, 82), (84, 88), (96, 90))
    return s


# ---------------------------------------------------------------- KiCad text

def _q(v: str) -> str:
    return '"' + v.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def _n(v: float) -> str:
    return f"{v * G:.4f}".rstrip("0").rstrip(".") if v else "0"


def _xy(x: float, y: float) -> str:
    return f"{_n(x)} {_n(y)}"


def _id(*key) -> str:
    return str(uuid.uuid5(uuid.UUID(ROOT), "/".join(map(str, key))))


def _effects(size: float = 1.27, justify: str = "", hide: bool = False) -> str:
    return (f"(effects (font (size {size} {size}))" + (f" (justify {justify})" if justify else "")
            + (" (hide yes)" if hide else "") + ")")


def _prop(name: str, value: str, x: float, y: float, justify: str = "", hide: bool = False) -> str:
    return f"(property {_q(name)} {_q(value)} (at {_xy(x, y)} 0) {_effects(justify=justify, hide=hide)})"


def symbol_text(name: str, lib: str = "") -> str:
    """One symbol definition: for the library file, or with `lib` for the copy a schematic carries."""
    y = SYMS[name]
    stroke = "(stroke (width 0.254) (type default))"
    turn = {"left": 0, "right": 180, "top": 270, "bottom": 90}
    o = [f"(symbol {_q(lib + name)}"]
    if y.power:
        o.append("(power)")
    o.append("(pin_numbers (hide yes))" if y.power or name in ("R", "C") else "")
    o.append("(pin_names (offset 0.508)" + ("" if y.names else " (hide yes)") + ")")
    o.append(f"(exclude_from_sim no) (in_bom {'no' if y.power else 'yes'}) (on_board yes)")
    o.append(_prop("Reference", y.prefix, *y.ref_at, y.justify, y.power))
    o.append(_prop("Value", name, *y.val_at, y.justify))
    o += [_prop(k, "", 0, 0, hide=True) for k in ("Footprint", "Datasheet", "Description")]
    o.append(f"(symbol {_q(name + '_0_1')}")
    if y.box:
        w, h = y.box
        o.append(f"(rectangle (start {_xy(-w, h)}) (end {_xy(w, -h)}) {stroke} (fill (type background)))")
    for line in y.art:
        o.append("(polyline (pts " + " ".join(f"(xy {_xy(*p)})" for p in line) + f") {stroke} (fill (type none)))")
    o.append(")")
    o.append(f"(symbol {_q(name + '_1_1')}")
    for num, pname, kind, px, py, side in y.pins:
        o.append(f"(pin {kind} line (at {_xy(px, py)} {turn[side]}) (length {_n(y.pin_len)})"
                 f" (name {_q(pname)} {_effects()}) (number {_q(num)} {_effects()}))")
    o.append(") (embedded_fonts no))")
    return "\n".join(filter(None, o))


def library_text() -> str:
    return ('(kicad_symbol_lib (version 20241209) (generator "workshop") (generator_version "9.0")\n'
            + "\n".join(symbol_text(n) for n in SYMS) + "\n)\n")


def schematic_text(s: Sheet) -> str:
    lib = NAME + ":"
    o = [f'(kicad_sch (version 20250114) (generator "workshop") (generator_version "9.0") (uuid "{ROOT}") (paper "A3")',
         f'(title_block (title "Masthead sky sensor") (date "{DATE}") (rev "A")'
         ' (comment 1 "Lux, colour, UV and sky infrared on one mast cable")'
         ' (comment 2 "Drawn by projects/masthead-sky-sensor/model.py: change it there"))',
         "(lib_symbols", *[symbol_text(n, lib) for n in SYMS], ")"]
    for x0, y0, x1, y1 in s.frames:
        o.append(f"(rectangle (start {_xy(x0, y0)}) (end {_xy(x1, y1)}) (stroke (width 0) (type dash)) (fill (type none))"
                 f" (uuid {_id('frame', x0, y0)}))")
    for t, x, y, size in s.text:
        o.append(f"(text {_q(t)} (exclude_from_sim no) (at {_xy(x, y)} 0) {_effects(size, 'left')} (uuid {_id('text', x, y)}))")
    for x, y in s.junctions():
        o.append(f"(junction (at {_xy(x, y)}) (diameter 0) (color 0 0 0 0) (uuid {_id('junction', x, y)}))")
    for x, y in s.nc:
        o.append(f"(no_connect (at {_xy(x, y)}) (uuid {_id('nc', x, y)}))")
    for a, b in s.wires:
        o.append(f"(wire (pts (xy {_xy(*a)}) (xy {_xy(*b)})) (stroke (width 0) (type default)) (uuid {_id('wire', a, b)}))")
    for net, x, y in s.labels:
        o.append(f"(label {_q(net)} (at {_xy(x, y)} 0) {_effects(justify='left bottom')} (uuid {_id('label', net, x, y)}))")
    for sym, ref, (value, footprint, lcsc, sheet), x, y in s.parts:
        d = SYMS[sym]
        o.append(f"(symbol (lib_id {_q(lib + sym)}) (at {_xy(x, y)} 0) (unit 1) (exclude_from_sim no)"
                 f" (in_bom {'no' if d.power else 'yes'}) (on_board yes) (dnp no) (uuid {_id('part', ref)})")
        o.append(_prop("Reference", ref, x + d.ref_at[0], y - d.ref_at[1], d.justify, d.power))
        o.append(_prop("Value", value, x + d.val_at[0], y - d.val_at[1], d.justify))
        o += [_prop(k, v, x, y, hide=True) for k, v in (("Footprint", footprint), ("Datasheet", sheet), ("Description", ""))]
        if lcsc:
            o.append(_prop("LCSC", lcsc, x, y, hide=True))
        o += [f"(pin {_q(p[0])} (uuid {_id('pin', ref, p[0])}))" for p in d.pins]
        o.append(f'(instances (project "{NAME}" (path "/{ROOT}" (reference {_q(ref)}) (unit 1)))))')
    o.append('(sheet_instances (path "/" (page "1"))) (embedded_fonts no))')
    return "\n".join(o) + "\n"


def files() -> dict[str, str]:
    """Every generated text file, by name."""
    return {
        f"{NAME}.kicad_sch": schematic_text(build()),
        f"{NAME}.kicad_sym": library_text(),
        f"{NAME}.kicad_pro": json.dumps({"meta": {"filename": f"{NAME}.kicad_pro", "version": 3}}, indent=2) + "\n",
        "sym-lib-table": f'(sym_lib_table (version 7)\n  (lib (name "{NAME}")(type "KiCad")'
                         f'(uri "${{KIPRJMOD}}/{NAME}.kicad_sym")(options "")(descr ""))\n)\n',
    }


def main() -> None:
    out = Path(__file__).parent / "out"
    out.mkdir(exist_ok=True)
    for name, text in files().items():
        (out / name).write_text(text)
    from shop import pcbfab
    print(pcbfab.schematic(out / f"{NAME}.kicad_sch"))


if __name__ == "__main__":
    main()
