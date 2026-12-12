"""Draw the desk presence sensor's soldering guides: power.svg and signals.svg.

Both show the boards as they lie in the box, seen through the open back
(the side you solder from), with the D1 mini lifted out to the left. Wires
are drawn as loose leads, pad to pad, in their real colours. Colours and cut
lengths come from the wiring table in ../README.md; keep the two in step.

Run: python3 draw.py  (writes the SVGs beside this file)
"""

from pathlib import Path

HERE = Path(__file__).parent

# Pad positions, in the drawing's coordinates.
# OLED, right to left from this side: GND, VCC, SCL, SDA.
OLED = {"SDA": (424, 186), "SCL": (437, 186), "VCC": (449, 186), "GND": (462, 186)}
# TM1637 header is on its left edge from this side.
TM = {"CLK": (346, 369), "DIO": (346, 381), "VCC": (346, 394), "GND": (346, 407)}
# LD2410C, right to left from this side: 5V, GND, OUT, RX, TX.
RADAR = {"TX": (418, 478), "RX": (430.7, 478), "OUT": (443, 478), "GND": (455.7, 478), "5V": (468, 478)}
D1_LEFT = ["5V", "G", "D4", "D3", "D2", "D1", "RX", "TX"]
D1_RIGHT = ["3V3", "D8", "D7", "D6", "D5", "D0", "A0", "RST"]
D1 = {n: (67, 379 + 13 * i) for i, n in enumerate(D1_LEFT)}
D1 |= {n: (181, 379 + 13 * i) for i, n in enumerate(D1_RIGHT)}

COLOUR = {"red": "#ff5a5a", "black": "#050505", "yellow": "#ffd84d", "blue": "#4da3ff",
          "green": "#4cd67a", "white": "#f2f2f2"}

STYLE = """<style>
.t{fill:#e6e9ee}.dim{fill:#8b95a3}.h{fill:#f2f4f7;font-size:16px;font-weight:600}
.brd{fill:#1d3b2a;stroke:#5f9c74;stroke-width:1.5}
.d1{fill:#1b3350;stroke:#4f77ad;stroke-width:1.5}
.pin{fill:#e8c35a;stroke:#fff3c4;stroke-width:.8}
.off{fill:#3a4250;stroke:#77808c;stroke-width:.8}
.pl{fill:#c9d1da;font-size:9px}.pd{fill:#6b7480;font-size:9px}
.lead{fill:none;stroke-width:4;stroke-linecap:round}
.halo{fill:none;stroke:#aeb4bb;stroke-width:7;stroke-linecap:round}
.joint{fill:#fff3c4;stroke:#15181d;stroke-width:1}
.mid{fill:none;stroke:#ffe27a;stroke-width:2}
</style>"""


def pads(board, used, labels):
    """Pads of one board; used ones gold. labels: name -> (dx, dy, anchor)."""
    out = []
    for name, (x, y) in board.items():
        out.append(f'<circle class="{"pin" if name in used else "off"}" cx="{x}" cy="{y}" r="3.5"/>')
        if name in labels:
            dx, dy, anchor = labels[name]
            cls = "pl" if name in used else "pd"
            out.append(f'<text x="{x + dx}" y="{y + dy}" text-anchor="{anchor}" class="{cls}">{name}</text>')
    return out


def base(title, subtitle, used):
    """Box, boards and D1 mini; used is the set of pad keys like 'TM.CLK'."""
    def u(prefix):
        return {k.split(".")[1] for k in used if k.startswith(prefix + ".")}
    s = [STYLE, '<rect width="760" height="680" fill="#15181d"/>',
         f'<text x="20" y="26" class="h">{title}</text>',
         f'<text x="20" y="44" class="dim">{subtitle}</text>',
         '<text x="20" y="60" class="dim">Seen through the open back, the side you solder from. D1 mini lifted out to the left, same way up.</text>',
         # box
         '<rect x="330" y="166" width="226" height="402" rx="4" fill="#1f2329" stroke="#77808c" stroke-width="2"/>',
         '<rect x="426" y="158" width="28" height="12" fill="#15181d"/>',
         '<text x="462" y="152" class="dim" font-size="10">cable slot</text>',
         # OLED
         '<rect class="brd" x="374" y="177" width="138" height="138" rx="3"/>',
         '<text x="443" y="255" text-anchor="middle" class="t" font-weight="600">OLED</text>']
    s += pads(OLED, u("OLED"), {"SDA": (0, 14, "middle"), "SCL": (0, 24, "middle"),
                                "VCC": (0, 14, "middle"), "GND": (0, 24, "middle")})
    s += ['<rect class="brd" x="339" y="329" width="208" height="118" rx="3"/>',
          '<text x="450" y="392" text-anchor="middle" class="t" font-weight="600">TM1637</text>']
    s += pads(TM, u("TM"), {n: (8, 3, "start") for n in TM})
    s += ['<rect class="brd" x="388" y="469" width="110" height="80" rx="3"/>',
          '<text x="443" y="525" text-anchor="middle" class="t" font-weight="600">radar</text>']
    s += pads(RADAR, u("RADAR"), {n: (0, 16 if i % 2 == 0 else 26, "middle")
                                  for i, n in enumerate(RADAR)})
    s += ['<rect x="379" y="364" width="128" height="171" rx="4" fill="none" stroke="#4f77ad" '
          'stroke-width="1.2" stroke-dasharray="5 4"/>',
          '<text x="502" y="545" text-anchor="end" fill="#6d8fbf" font-size="10">D1 goes here, last</text>',
          # D1 mini, lifted out
          '<rect class="d1" x="60" y="349" width="128" height="171" rx="5"/>',
          '<rect x="107" y="338" width="34" height="20" rx="2" fill="#9aa0a6"/>',
          '<text x="124" y="332" text-anchor="middle" class="dim" font-size="10">USB, up</text>',
          '<rect x="104" y="420" width="40" height="80" rx="2" fill="#2b2f36" stroke="#666"/>',
          '<text x="124" y="464" text-anchor="middle" class="dim" font-size="10">can</text>',
          '<text x="124" y="300" text-anchor="middle" class="t" font-weight="600">D1 mini</text>',
          '<text x="124" y="316" text-anchor="middle" class="dim" font-size="10">can side toward you</text>']
    d1_used = u("D1")
    for name, (x, y) in D1.items():
        s.append(f'<circle class="{"pin" if name in d1_used else "off"}" cx="{x}" cy="{y}" r="4"/>')
        cls = "pl" if name in d1_used else "pd"
        if x < 124:
            s.append(f'<text x="{x + 9}" y="{y + 3}" class="{cls}">{name}</text>')
        else:
            s.append(f'<text x="{x - 8}" y="{y + 3}" text-anchor="end" class="{cls}">{name}</text>')
    return s


def lead(path, colour, a, b, label, at, anchor="middle", flag=False):
    """One loose wire: path from pad a to pad b, joints at both ends, a label.

    flag puts two white bands on the wire near pad a."""
    out = []
    if colour == "black":
        out.append(f'<path fill="none" stroke="#aeb4bb" stroke-width="7" stroke-linecap="round" d="{path}"/>')
    out.append(f'<path fill="none" stroke="{COLOUR[colour]}" stroke-width="4" stroke-linecap="round" d="{path}"/>')
    if flag:
        out.append(f'<path fill="none" stroke="#fff" stroke-width="5" stroke-dasharray="0 16 5 5 5 100000" d="{path}"/>')
    for x, y in (a, b):
        out.append(f'<circle class="joint" cx="{x}" cy="{y}" r="2.5"/>')
    fill = "#e6e9ee" if colour == "black" else COLOUR[colour]
    out.append(f'<text x="{at[0]}" y="{at[1]}" text-anchor="{anchor}" fill="{fill}" font-size="11">{label}</text>')
    return out


def svg(parts, footer):
    body = "\n".join(parts + [f'<text x="20" y="{650 + 16 * i}" class="dim" font-size="11">{line}</text>'
                              for i, line in enumerate(footer)])
    return ('<svg viewBox="0 0 760 680" xmlns="http://www.w3.org/2000/svg" '
            f'font-family="system-ui, sans-serif" font-size="12">\n{body}\n</svg>\n')


def power():
    used = {"OLED.GND", "OLED.VCC", "TM.VCC", "TM.GND", "RADAR.GND", "RADAR.5V", "D1.5V", "D1.G", "D1.3V3"}
    s = base("Power: daisy chain", "3V3 → TM1637 → OLED · G → radar → TM1637 → OLED · 5V → radar alone", used)
    p5, pg, p3 = D1["5V"], D1["G"], D1["3V3"]
    s += lead(f"M{p5[0]},{p5[1]} C20,380 20,615 260,612 C430,610 480,540 {RADAR['5V'][0]},{RADAR['5V'][1]}",
              "red", p5, RADAR["5V"], "red, flagged · 5 V, radar only · 55", (260, 628), flag=True)
    s += lead(f"M{pg[0]},{pg[1]} C35,395 40,592 250,592 C410,592 458,530 {RADAR['GND'][0]},{RADAR['GND'][1]}",
              "black", pg, RADAR["GND"], "black · 50", (250, 586))
    s += lead(f"M{RADAR['GND'][0]},{RADAR['GND'][1]} C452,455 352,455 {TM['GND'][0]},{TM['GND'][1]}",
              "black", RADAR["GND"], TM["GND"], "black · 60", (472, 461), "start")
    s += lead(f"M{TM['GND'][0]},{TM['GND'][1]} C290,400 300,110 {OLED['GND'][0]},{OLED['GND'][1]}",
              "black", TM["GND"], OLED["GND"], "black · 85", (300, 250), "end")
    s += lead(f"M{p3[0]},{p3[1]} C250,379 280,394 {TM['VCC'][0]},{TM['VCC'][1]}",
              "red", p3, TM["VCC"], "red · 40", (262, 375))
    s += lead(f"M{TM['VCC'][0]},{TM['VCC'][1]} C318,330 330,165 {OLED['VCC'][0]},{OLED['VCC'][1]}",
              "red", TM["VCC"], OLED["VCC"], "red · 85", (300, 290), "end")
    s += [f'<circle fill="none" stroke="#ffe27a" stroke-width="2" cx="{x}" cy="{y}" r="7"/>' for x, y in (RADAR["GND"], TM["VCC"], TM["GND"])]
    return svg(s, ["○ mid-chain joint: twist the in and out wires, tin as one, solder to the pad.",
                   "Lengths in mm, cut before soldering. Board drawings are not to scale; go by the names printed on each board."])


def signals():
    used = {"OLED.SCL", "OLED.SDA", "TM.CLK", "TM.DIO", "RADAR.TX", "RADAR.RX",
            "D1.D1", "D1.D2", "D1.D5", "D1.D6", "D1.D7", "D1.D8"}
    s = base("Signals", "Yellow = clock, blue = data, on both displays · radar TX → D7, RX → D8 (they cross)", used)
    s += lead(f"M{OLED['SCL'][0]},{OLED['SCL'][1]} C437,85 15,95 18,330 C19,420 45,444 {D1['D1'][0]},{D1['D1'][1]}",
              "yellow", OLED["SCL"], D1["D1"], "yellow · 95 · SCL → D1", (240, 258))
    s += lead(f"M{OLED['SDA'][0]},{OLED['SDA'][1]} C424,100 30,110 32,330 C33,415 45,431 {D1['D2'][0]},{D1['D2'][1]}",
              "blue", OLED["SDA"], D1["D2"], "blue · 95 · SDA → D2", (240, 240))
    s += lead(f"M{TM['CLK'][0]},{TM['CLK'][1]} C280,369 250,431 {D1['D5'][0]},{D1['D5'][1]}",
              "yellow", TM["CLK"], D1["D5"], "yellow · 45 · CLK → D5", (262, 350))
    s += lead(f"M{TM['DIO'][0]},{TM['DIO'][1]} C280,381 250,418 {D1['D6'][0]},{D1['D6'][1]}",
              "blue", TM["DIO"], D1["D6"], "blue · 45 · DIO → D6", (262, 336))
    s += lead(f"M{RADAR['TX'][0]},{RADAR['TX'][1]} C418,452 280,470 {D1['D7'][0]},{D1['D7'][1]}",
              "green", RADAR["TX"], D1["D7"], "green · 50 · TX → D7", (262, 492))
    s += lead(f"M{RADAR['RX'][0]},{RADAR['RX'][1]} C431,440 290,440 {D1['D8'][0]},{D1['D8'][1]}",
              "white", RADAR["RX"], D1["D8"], "white · 50 · RX → D8", (262, 506))
    return svg(s, ["Power is in power.svg; dim pads here carry power or nothing. Radar OUT is not wired.",
                   "Lengths in mm, cut before soldering. Board drawings are not to scale; go by the names printed on each board."])


if __name__ == "__main__":
    (HERE / "power.svg").write_text(power())
    (HERE / "signals.svg").write_text(signals())
