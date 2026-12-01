"""The pictures for the README, drawn from model.scad: `shop build` runs this after the meshes.

out/assembly.png  as installed, props off, with the PTFE tube (white) and the brass brush (dark head, brass bristles)
"""

import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from shop.scad import OpenSCAD

HERE = Path(__file__).parent
AT = "10,-26,-9"   # the middle of the part, as installed
# label, camera eye; the nozzle wipes along Y: chute (+Y), tube, lip, brush (-Y)
SHOTS = [
    ("The front side, where the nozzle comes in: the cradle, lips over the head's edges", "100,-95,75"),
    ("Side on, from the back of the chamber: head sunk 2.8 into the jaw", "-170,-18,-5"),
    ("From above: chute side at the top", "10,-18.1,160"),
    ("From the back side, above: the far end open, where the head slides in", "-80,-95,60"),
]
SIZE = (1000, 760)
BG = (29, 31, 33)


def shoot(osc, out, eye, defines=()):
    d = [a for x in ('part="assembly"', "with_props=false", *defines) for a in ("-D", x)]
    osc.run(HERE / "model.scad", out, "--preview", f"--imgsize={SIZE[0]},{SIZE[1]}", "--colorscheme=Tomorrow Night",
            f"--camera={eye},{AT}", "--viewall", *d)


def sheet(osc, path, defines=()):
    font = ImageFont.load_default(26)
    with tempfile.TemporaryDirectory() as tmp:
        pngs = [Path(tmp) / f"{i}.png" for i in range(len(SHOTS))]
        with ThreadPoolExecutor(4) as pool:
            for j in [pool.submit(shoot, osc, p, s[1], defines) for p, s in zip(pngs, SHOTS)]:
                j.result()
        img = Image.new("RGB", (2 * SIZE[0], 2 * (SIZE[1] + 44)), BG)
        draw = ImageDraw.Draw(img)
        for i, (p, s) in enumerate(zip(pngs, SHOTS)):
            x, y = (i % 2) * SIZE[0], (i // 2) * (SIZE[1] + 44)
            img.paste(Image.open(p).convert("RGB"), (x, y + 44))
            draw.text((x + 16, y + 8), s[0], fill=(240, 240, 240), font=font)
        path.parent.mkdir(exist_ok=True)
        img.save(path, optimize=True)
    print(f"   {path}")


if __name__ == "__main__":
    osc = OpenSCAD()
    sheet(osc, HERE / "out" / "assembly.png")
    osc.cleanup()
