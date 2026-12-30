"""Qwiic header board: four 2.54 mm header holes, SDA SCL VCC GND, to one Qwiic / STEMMA QT socket (JST SM04B-SRSS-TB).

All copper is on top, no vias. A Qwiic socket runs GND VCC SDA SCL, so SDA and SCL must swap: SDA leaves its pad
forward, under the socket's body, and goes round the outside of SCL.
Axes are KiCad's (y down), top view. The cable leaves toward -y; the header row is at the +y edge.
Writes out/qwiic-header-board.kicad_pcb and, where the box has KiCad (shop.pcbfab), the rule check, Gerbers,
upload zip and pictures.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

NAME = "qwiic-header-board"
NETS = {"GND": 1, "VCC": 2, "SDA": 3, "SCL": 4}
HEADER = ("SDA", "SCL", "VCC", "GND")          # pin 1 to 4, left to right from the top
QWIIC = ("GND", "VCC", "SDA", "SCL")           # socket pin 1 to 4, the Qwiic standard


@dataclass
class Params:
    pitch: float = 2.54
    pad_d: float = 1.7
    drill: float = 1.0          # 0.64 square header pin
    row_y: float = 4.15         # header row behind the socket's centre
    margin: float = 0.42        # copper to board edge; OSH Park's floor is 0.381
    signal_w: float = 0.3
    power_w: float = 0.4
    mask_expansion: float = 0.05
    rev: str = "A"


def build(p: Params = Params()) -> dict:
    pads = []      # ref, num, net name or None, x, y, w, h, drill
    for i, net in enumerate(HEADER):
        pads.append(("J1", str(i + 1), net, (i - 1.5) * p.pitch, p.row_y, p.pad_d, p.pad_d, p.drill))
    # KiCad's JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal land pattern, turned 180 degrees
    for i, net in enumerate(QWIIC):
        pads.append(("J2", str(i + 1), net, 1.5 - i, 2.0, 0.6, 1.55, 0))
    for x in (2.8, -2.8):
        pads.append(("J2", "MP", None, x, -1.875, 1.2, 1.8, 0))
    hx, hy = {n: (i - 1.5) * p.pitch for i, n in enumerate(HEADER)}, p.row_y
    paths = {
        "GND": [(1.5, 2.0), (hx["GND"], 2.0), (hx["GND"], hy)],
        "VCC": [(0.5, 2.0), (0.5, 3.0), (hx["VCC"], 3.77), (hx["VCC"], hy)],
        "SCL": [(-1.5, 2.0), (-1.5, 3.5), (hx["SCL"], hy)],
        "SDA": [(-0.5, 2.0), (-0.5, 0.9), (-0.9, 0.5), (hx["SDA"] + 0.4, 0.5), (hx["SDA"], 0.9), (hx["SDA"], hy)],
    }
    tracks = [(net, a, b, p.power_w if net in ("GND", "VCC") else p.signal_w)
              for net, pts in paths.items() for a, b in zip(pts, pts[1:])]
    half = 1.5 * p.pitch + p.pad_d / 2 + p.margin
    outline = (-half, -(1.875 + 0.9 + p.margin), half, p.row_y + p.pad_d / 2 + p.margin)
    return {"pads": pads, "tracks": tracks, "outline": outline, "p": p}


def silk(b: dict) -> list[tuple]:
    """(x, y, text, layer, height)"""
    p = b["p"]
    out = [(-3.7, 2.55, "SDA", "F.SilkS", 0.8), (3.7, 2.55, "GND", "F.SilkS", 0.8)]
    out += [((i - 1.5) * p.pitch, p.row_y - 1.9, n, "B.SilkS", 0.8) for i, n in enumerate(HEADER)]
    out += [(0, 0.3, "I2C 3V3", "B.SilkS", 1.0), (0, -1.6, f"QWIIC  {p.rev}", "B.SilkS", 1.0)]
    return out


def to_kicad(b: dict, models: dict | None = None) -> str:
    """`models` (ref -> STEP path) is for pictures only; the fab file carries none."""
    p, ox, oy = b["p"], 100.0, 100.0
    o = ['(kicad_pcb (version 20221018) (generator "workshop")', ' (general (thickness 1.6))', ' (paper "A4")',
         ' (layers (0 "F.Cu" signal) (31 "B.Cu" signal) (35 "F.Paste" user) (36 "B.SilkS" user "B.Silkscreen") '
         '(37 "F.SilkS" user "F.Silkscreen") (38 "B.Mask" user) (39 "F.Mask" user) (44 "Edge.Cuts" user) (49 "F.Fab" user))',
         f' (setup (pad_to_mask_clearance {p.mask_expansion}))', ' (net 0 "")']
    o += [f' (net {n} "{name}")' for name, n in NETS.items()]
    font = '(effects (font (size 1 1) (thickness 0.15)))'
    for ref, name, attr in (("J1", "PinHeader_1x04_P2.54mm", "through_hole"), ("J2", "JST_SH_SM04B-SRSS-TB_Horizontal", "smd")):
        o.append(f' (footprint "workshop:{name}" (layer "F.Cu") (at {ox} {oy}) (attr {attr})')
        o.append(f'  (fp_text reference "{ref}" (at 0 0) (layer "F.Fab") {font})')
        o.append(f'  (fp_text value "{name}" (at 0 0) (layer "F.Fab") hide {font})')
        for r, num, net, x, y, w, h, drill in b["pads"]:
            if r != ref:
                continue
            tag = f' (net {NETS[net]} "{net}")' if net else ""
            if drill:
                shape = "rect" if num == "1" else "circle"
                o.append(f'  (pad "{num}" thru_hole {shape} (at {x:.3f} {y:.3f}) (size {w} {h}) (drill {drill}) (layers "*.Cu" "*.Mask"){tag})')
            else:
                o.append(f'  (pad "{num}" smd roundrect (at {x:.3f} {y:.3f}) (size {w} {h}) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25){tag})')
        if ref == "J2":     # the body's sides and mouth, clear of the pads
            for x in (-3.11, 3.11):
                o.append(f'  (fp_line (start {x} -0.715) (end {x} 1.785) (layer "F.SilkS") (width 0.13))')
                o.append(f'  (fp_line (start {x} 1.785) (end {2.06 if x > 0 else -2.06} 1.785) (layer "F.SilkS") (width 0.13))')
            o.append('  (fp_line (start -1.94 -2.685) (end 1.94 -2.685) (layer "F.SilkS") (width 0.13))')
        if models and ref in models:
            o.append(f'  (model "{models[ref]}" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))')
        o.append(' )')
    for net, a, c, w in b["tracks"]:
        o.append(f' (segment (start {ox + a[0]:.3f} {oy + a[1]:.3f}) (end {ox + c[0]:.3f} {oy + c[1]:.3f}) (width {w}) (layer "F.Cu") (net {NETS[net]}))')
    for x, y, text, layer, size in silk(b):
        mirror = " (justify mirror)" if layer == "B.SilkS" else ""
        o.append(f' (gr_text "{text}" (at {ox + x:.3f} {oy + y:.3f}) (layer "{layer}") '
                 f'(effects (font (size {size} {size * 0.88:.2f}) (thickness 0.15)){mirror}))')
    x0, y0, x1, y1 = b["outline"]
    for a, c, d, e in ((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)):
        o.append(f' (gr_line (start {ox + a:.3f} {oy + c:.3f}) (end {ox + d:.3f} {oy + e:.3f}) (layer "Edge.Cuts") (width 0.1))')
    return "\n".join(o) + "\n)\n"


def stand_ins(p: Params) -> dict:
    """The two parts as simple solids, y up, z = 0 on the board's top face."""
    from build123d import Align, Box, Color, Pos
    low = (Align.CENTER, Align.CENTER, Align.MIN)
    metal, black, cream = Color(0.8, 0.8, 0.82), Color(0.08, 0.08, 0.08), Color(0.9, 0.87, 0.78)
    header = [Pos(0, -p.row_y, -1.6 - 2.54) * Box(4 * p.pitch, 2.54, 2.54, align=low)]
    header[0].color = black
    for i in range(4):
        pin = Pos((i - 1.5) * p.pitch, -p.row_y, -1.6 - 2.54 - 6) * Box(0.64, 0.64, 11.5, align=low)
        pin.color = metal
        header.append(pin)
    body = Pos(0, 0.45, 0) * Box(6.0, 4.25, 2.95, align=low) - Pos(0, 1.4, 0.6) * Box(4.8, 2.6, 1.7, align=low)
    body.color = cream
    socket = [body]
    for i in range(4):
        for part in (Pos(i - 1.5, -2.1, 0) * Box(0.25, 1.1, 0.25, align=low), Pos(i - 1.5, 1.0, 1.3) * Box(0.25, 2.0, 0.25, align=low)):
            part.color = metal
            socket.append(part)
    return {"J1": header, "J2": socket}


def assembled(b: dict, out: Path) -> None:
    import tempfile
    from build123d import Compound, export_step
    from shop import pcbfab
    with tempfile.TemporaryDirectory(dir=out, prefix="_assembled") as d:
        tmp, models = Path(d), {}
        for ref, parts in stand_ins(b["p"]).items():
            models[ref] = tmp / f"{ref}.step"
            export_step(Compound(children=parts), str(models[ref]))
        pcb = tmp / "assembled.kicad_pcb"
        pcb.write_text(to_kicad(b, models))
        for name, rotate in (("front", "-50,0,-25"), ("socket", "-55,0,155")):
            if pcbfab.render3d(pcb, tmp / f"{name}.png", rotate, 0.8):
                (tmp / f"{name}.png").replace(out / f"assembled-{name}.png")


def main() -> None:
    from shop import pcbfab
    out = Path(__file__).parent / "out"
    out.mkdir(exist_ok=True)
    b = build()
    pcb = out / f"{NAME}.kicad_pcb"
    pcb.write_text(to_kicad(b))
    print(pcbfab.fab(pcb, out / "fab", (1000, 900, 1.0)))
    assembled(b, out)
    x0, y0, x1, y1 = b["outline"]
    area = (x1 - x0) * (y1 - y0) / 645.16
    print(f"board {x1 - x0:.2f} x {y1 - y0:.2f} mm, {area:.3f} sq in, ${area * 5:.2f} for three")


if __name__ == "__main__":
    main()
