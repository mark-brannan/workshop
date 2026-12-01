"""The printer's recorded wipe path drawn on the assembly: out/wipe_overlay.png.

Printer frame to model frame is a turn (+90° about Z) and a shift that pins one shared point, the ANCHOR:
model X = printer Y - Y0 + mx0, model Y = -(printer X - X0) + my0. The chute is toward printer -X and model +Y.
"""

import csv
import re
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from shop.scad import OpenSCAD

HERE = Path(__file__).parent
PATH_CSV = HERE.parent / "k2-plus-mods" / "out" / "2026-12-01-box-nozzle-clean.csv"

# Pencil, from the owner's photos with the nozzle parked at printer (158.5, 374), 2026-12-01: the tip "looks very close to
# the chute edge", over the stock comb's chute end ("that silicone comb starts just before the chute edge"). The chute edge
# is the slot's chute-side face, model Y 0.
# Along the lip, pencil, 2026-12-01 datum session: with the head at printer Y366.8 the nozzle's axis stood 5.1 before the
# first insert's centre in the owner's photo (scaled on the 10.05 insert spacing); the screws are at model X 5 and 15.
ANCHOR_PRINTER = (158.5, 366.8)
ANCHOR_MODEL = (-0.1, 0.0)
# Heights are above the datum: the chute's main top edge (README, The datum). Model Z 0 sits on it unless the lip is cut down there.
NOZZLE_Z = float(re.search(r"^nozzle_z = ([\d.]+);", (HERE / "model.scad").read_text(), re.M)[1])
TIP_Z = NOZZLE_Z        # where the path is drawn: the tip against the part at its lowest setting, the tube's top 0.5 over it
TIP_BAND = (NOZZLE_Z, 6.0)   # the tip: from the lowest setting to the photo read of 2026-12-01 (pencil); the part slides up to meet it
# Phases of the recording, seconds from its start: what each colour is
PHASES = [(2.14, 2.37, "#9e9e9e"), (2.37, 2.90, "#ff1744"), (2.90, 3.98, "#ffd600")]
# (label, eye, centre, orthographic)
VIEWS = [("From above, chute at top. Grey approach, red circles, yellow chute swings", "10,-22,260", "10,-22,0", True),
         (f"From the front. White: chute's top edge. Blue: nozzle tip, {TIP_BAND[0]} to {TIP_BAND[1]} up (pencil)", "-200,-18,-6", "10,-18,-6", True),
         ("From the front of the chamber, above", "-90,-60,70", "10,-10,0", False)]
SIZE = (900, 820)


def to_model(x, y):
    return (y - ANCHOR_PRINTER[1] + ANCHOR_MODEL[0], -(x - ANCHOR_PRINTER[0]) + ANCHOR_MODEL[1])


def path_points(step=0.5):
    rows = [{k: float(v) for k, v in r.items()} for r in csv.DictReader(open(PATH_CSV))]
    t0 = rows[0]["t"]
    pts = []
    for r in rows:
        d_end = r["v0"] * r["dur"] + 0.5 * r["a"] * r["dur"] ** 2
        n = max(1, int(abs(d_end) / step))
        for i in range(n + 1):
            tt = r["dur"] * i / n
            d = r["v0"] * tt + 0.5 * r["a"] * tt * tt
            pts.append((r["t"] - t0 + tt, r["x"] + r["dx"] * d, r["y"] + r["dy"] * d))
    return pts


def scad_source():
    lines = [f'include <{HERE / "model.scad"}>']
    for t0, t1, colour in PHASES:
        seg = [to_model(x, y) for t, x, y in path_points() if t0 <= t <= t1]
        p = ",".join(f"[{a:.2f},{b:.2f}]" for a, b in seg)
        lines.append(f'color("{colour}") for (s = [[{p}]]) for (i = [0:len(s) - 2]) '
                     f"hull() for (q = [s[i], s[i + 1]]) translate([q[0], q[1], {TIP_Z}]) sphere(d = 0.4, $fn = 8);")
    cx, cy = to_model(163, 374)   # where the circles begin
    lines.append(f'color("#4fc3f7", 0.35) translate([{cx:.2f}, {cy:.2f}, {TIP_Z}]) cylinder(d1 = 0.4, d2 = 4, h = 6);')
    lo, hi = TIP_BAND   # two plates in front of the part: an edge from above, a line and a band from the front
    lines.append(f'color("#ffffff") translate([-6, -48, -0.06]) cube([0.2, 64, 0.12]);')
    lines.append(f'color("#4fc3f7", 0.3) translate([-6, -48, {lo}]) cube([0.2, 64, {hi - lo}]);')
    return "\n".join(lines)


if __name__ == "__main__":
    osc = OpenSCAD()
    font = ImageFont.load_default(20)
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "overlay.scad"
        src.write_text(scad_source())
        img = Image.new("RGB", (SIZE[0] * len(VIEWS), SIZE[1] + 40), (29, 31, 33))
        draw = ImageDraw.Draw(img)
        for i, (label, eye, at, ortho) in enumerate(VIEWS):
            png = Path(tmp) / f"{i}.png"
            osc.run(src, png, "--preview", f"--imgsize={SIZE[0]},{SIZE[1]}", "--colorscheme=Tomorrow Night",
                    f"--camera={eye},{at}", f"--projection={'o' if ortho else 'p'}", "-D", 'part="assembly"', "-D", "with_props=false")
            img.paste(Image.open(png).convert("RGB"), (i * SIZE[0], 40))
            draw.text((i * SIZE[0] + 12, 8), label, fill=(240, 240, 240), font=font)
        out = HERE / "out" / "wipe_overlay.png"
        img.save(out, optimize=True)
        print(f"   {out}")
    osc.cleanup()
