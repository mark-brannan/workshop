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


def header_pads(p: Params) -> list[tuple]:
    """Pads are (ref, num, net name or None, x, y, w, h, drill, copper side)."""
    return [("J1", str(i + 1), net, (i - 1.5) * p.pitch, p.row_y, p.pad_d, p.pad_d, p.drill, "*") for i, net in enumerate(HEADER)]


def up_socket(ref: str, cy: float) -> tuple[list, list]:
    """Pads and outline of a top-side socket, mouth toward -y: KiCad's JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal
    land pattern, turned 180 degrees."""
    pads = [(ref, str(i + 1), net, 1.5 - i, cy + 2.0, 0.6, 1.55, 0, "F") for i, net in enumerate(QWIIC)]
    pads += [(ref, "MP", None, x, cy - 1.875, 1.2, 1.8, 0, "F") for x in (2.8, -2.8)]
    lines = []     # the body's sides and mouth, clear of the pads
    for x in (-3.11, 3.11):
        lines.append((ref, (x, cy - 0.715), (x, cy + 1.785)))
        lines.append((ref, (x, cy + 1.785), (2.06 if x > 0 else -2.06, cy + 1.785)))
    lines.append((ref, (-1.94, cy - 2.685), (1.94, cy - 2.685)))
    return pads, lines


def build(p: Params = Params()) -> dict:
    pads = header_pads(p)
    socket, lines = up_socket("J2", 0.0)
    pads += socket
    hx, hy = {n: (i - 1.5) * p.pitch for i, n in enumerate(HEADER)}, p.row_y
    paths = {
        "GND": [(1.5, 2.0), (hx["GND"], 2.0), (hx["GND"], hy)],
        "VCC": [(0.5, 2.0), (0.5, 3.0), (hx["VCC"], 3.77), (hx["VCC"], hy)],
        "SCL": [(-1.5, 2.0), (-1.5, 3.5), (hx["SCL"], hy)],
        "SDA": [(-0.5, 2.0), (-0.5, 0.9), (-0.9, 0.5), (hx["SDA"] + 0.4, 0.5), (hx["SDA"], 0.9), (hx["SDA"], hy)],
    }
    tracks = [(net, a, b, p.power_w if net in ("GND", "VCC") else p.signal_w, "F.Cu")
              for net, pts in paths.items() for a, b in zip(pts, pts[1:])]
    half = 1.5 * p.pitch + p.pad_d / 2 + p.margin
    outline = (-half, -(1.875 + 0.9 + p.margin), half, p.row_y + p.pad_d / 2 + p.margin)
    return {"pads": pads, "tracks": tracks, "outline": outline, "lines": lines, "silk": silk(p), "p": p}


def silk(p: Params) -> list[tuple]:
    """(x, y, text, layer, height)"""
    out = [(-3.7, 2.55, "SDA", "F.SilkS", 0.8), (3.7, 2.55, "GND", "F.SilkS", 0.8)]
    out += [((i - 1.5) * p.pitch, p.row_y - 1.9, n, "B.SilkS", 0.8) for i, n in enumerate(HEADER)]
    out += [(0, 0.3, "I2C 3V3", "B.SilkS", 1.0), (0, -1.6, f"QWIIC  {p.rev}", "B.SilkS", 1.0)]
    return out


def to_kicad(b: dict, models: dict | None = None) -> str:
    """`models` (ref -> STEP path) is for pictures only; the fab file carries none.
    A board with other nets or footprint names gives `nets` and `names` (ref -> name) in `b`. A pad as wide as its
    drill is a bare hole, unplated. `vias` are (net, x, y, size, drill), all tented. `zones` are dicts: net (None is a keepout
    for tracks, vias and pours), layers, points, and `fills` (layer, points) once pcbfab.fill has run. `ties` (ref -> "2, 4")
    names pads that join two nets on purpose."""
    p, ox, oy = b["p"], 100.0, 100.0
    nets, names = b.get("nets", NETS), b.get("names", {})
    o = ['(kicad_pcb (version 20221018) (generator "workshop")', ' (general (thickness 1.6))', ' (paper "A4")',
         ' (layers (0 "F.Cu" signal) (31 "B.Cu" signal) (34 "B.Paste" user) (35 "F.Paste" user) (36 "B.SilkS" user "B.Silkscreen") '
         '(37 "F.SilkS" user "F.Silkscreen") (38 "B.Mask" user) (39 "F.Mask" user) (44 "Edge.Cuts" user) (48 "B.Fab" user) (49 "F.Fab" user))',
         f' (setup (pad_to_mask_clearance {p.mask_expansion}))', ' (net 0 "")']
    o += [f' (net {n} "{name}")' for name, n in nets.items()]
    for ref in dict.fromkeys(q[0] for q in b["pads"]):
        mine = [q for q in b["pads"] if q[0] == ref]
        name, attr = ("PinHeader_1x04_P2.54mm", "through_hole") if mine[0][7] else ("JST_SH_SM04B-SRSS-TB_Horizontal", "smd")
        name = names.get(ref, name)
        side = "B" if mine[0][8] == "B" else "F"
        flip = " (justify mirror)" if side == "B" else ""
        fab = f'(effects (font (size 1 1) (thickness 0.15)){flip})'
        o.append(f' (footprint "workshop:{name}" (layer "{side}.Cu") (at {ox} {oy}) (attr {attr})')
        o.append(f'  (fp_text reference "{ref}" (at 0 0) (layer "{side}.Fab") {fab})')
        o.append(f'  (fp_text value "{name}" (at 0 0) (layer "{side}.Fab") hide {fab})')
        if ref in b.get("ties", {}):
            o.append(f'  (net_tie_pad_groups "{b["ties"][ref]}")')
        for _, num, net, x, y, w, h, drill, _ in mine:
            tag = f' (net {nets[net]} "{net}")' if net else ""
            solid = " (zone_connect 2)" if b.get("zones") and min(w, h) < 0.5 else ""      # too narrow for thermal spokes
            wide = " (thermal_bridge_width 1.4)" if b.get("zones") and drill >= 1.3 else ""     # a power terminal's four spokes
            if drill and w == drill:
                o.append(f'  (pad "" np_thru_hole circle (at {x:.3f} {y:.3f}) (size {w} {h}) (drill {drill}) (layers "*.Cu" "*.Mask"))')
            elif drill:
                shape = "rect" if num == "1" else "circle"
                o.append(f'  (pad "{num}" thru_hole {shape} (at {x:.3f} {y:.3f}) (size {w} {h}) (drill {drill}) (layers "*.Cu" "*.Mask"){tag}{wide})')
            else:
                o.append(f'  (pad "{num}" smd roundrect (at {x:.3f} {y:.3f}) (size {w} {h}) (layers "{side}.Cu" "{side}.Paste" "{side}.Mask") (roundrect_rratio 0.25){tag}{solid})')
        for r, a, c in b["lines"]:
            if r == ref:
                o.append(f'  (fp_line (start {a[0]:.3f} {a[1]:.3f}) (end {c[0]:.3f} {c[1]:.3f}) (layer "{side}.SilkS") (width 0.13))')
        if models and ref in models:
            o.append(f'  (model "{models[ref]}" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))')
        o.append(' )')
    for net, a, c, w, layer in b["tracks"]:
        o.append(f' (segment (start {ox + a[0]:.3f} {oy + a[1]:.3f}) (end {ox + c[0]:.3f} {oy + c[1]:.3f}) (width {w}) (layer "{layer}") (net {nets[net]}))')
    for net, x, y, size, drill in b.get("vias", []):
        o.append(f' (via (at {ox + x:.3f} {oy + y:.3f}) (size {size}) (drill {drill}) (layers "F.Cu" "B.Cu") (net {nets[net]}))')
    pts = lambda ps: "(pts " + " ".join(f"(xy {ox + x:.4f} {oy + y:.4f})" for x, y in ps) + ")"
    for z in b.get("zones", []):
        o.append(f' (zone (net {nets.get(z["net"], 0)}) (net_name "{z["net"] or ""}") (layers {" ".join(chr(34) + la + chr(34) for la in z["layers"])}) (hatch edge 0.5)')
        o.append('  (connect_pads (clearance 0.25)) (min_thickness 0.25) (filled_areas_thickness no)')
        if z["net"] is None:
            o.append('  (keepout (tracks not_allowed) (vias not_allowed) (pads allowed) (copperpour not_allowed) (footprints allowed))')
        o.append(f'  (fill{" yes" if z.get("fills") else ""} (thermal_gap 0.3) (thermal_bridge_width 0.8))')
        o.append(f'  (polygon {pts(z["points"])})')
        o += [f'  (filled_polygon (layer "{la}") {pts(ps)})' for la, ps in z.get("fills", [])]
        o.append(' )')
    for x, y, text, layer, size in b["silk"]:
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


def assembled(b: dict, out: Path, parts_by_ref: dict, views: tuple, zoom: float = 0.8) -> None:
    import tempfile
    from build123d import Compound, export_step
    from shop import pcbfab
    with tempfile.TemporaryDirectory(dir=out, prefix="_assembled") as d:
        tmp, models = Path(d), {}
        for ref, parts in parts_by_ref.items():
            models[ref] = tmp / f"{ref}.step"
            export_step(Compound(children=parts), str(models[ref]))
        pcb = tmp / "assembled.kicad_pcb"
        pcb.write_text(to_kicad(b, models))
        for name, rotate in views:
            if pcbfab.render3d(pcb, tmp / f"{name}.png", rotate, zoom):
                (tmp / f"{name}.png").replace(out / f"assembled-{name}.png")


def make(b: dict, name: str, out: Path) -> None:
    from shop import pcbfab
    out.mkdir(parents=True, exist_ok=True)
    pcb = out / f"{name}.kicad_pcb"
    pcb.write_text(to_kicad(b))
    print(pcbfab.fab(pcb, out / "fab", (1000, 900, 1.0)))
    x0, y0, x1, y1 = b["outline"]
    area = (x1 - x0) * (y1 - y0) / 645.16
    print(f"{name}: {x1 - x0:.2f} x {y1 - y0:.2f} mm, {area:.3f} sq in, ${area * 5:.2f} for three")


def main() -> None:
    out = Path(__file__).parent / "out"
    b = build()
    make(b, NAME, out)
    assembled(b, out, stand_ins(b["p"]), (("front", "-50,0,-25"), ("socket", "-55,0,155")))


if __name__ == "__main__":
    main()
