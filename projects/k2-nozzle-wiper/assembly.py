"""The pictures for the README, drawn from model.scad: `shop build` runs this after the meshes.

out/assembly.png  as installed, props off, with the PTFE tube (white) and the brass brush (dark head, brass bristles)
out/seated.png    the same, seated on the chute stand-in (grey; the inserts brass)
out/k2-nozzle-wiper_3d.html  rotatable: the wiper, tube and brush on the chute stand-in, each toggled and see-through
"""

import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from shop.scad import OpenSCAD
from shop.viewer import scad_body, write_viewer

HERE = Path(__file__).parent
AT = "10,-18,-9"   # the middle of the part, as installed
# label, camera eye; the nozzle wipes along Y: chute (+Y), tube, lip, brush (-Y)
SHOTS = [
    ("One side: the brush in its cradle, the far end open, the head butting the jaw", "100,-95,75"),
    ("Side on: the cradle's wall and the brush above it", "-170,-18,-5"),
    ("From above: chute side at the top", "10,-18.1,160"),
    ("The other side: the clear run in front of the mount screws", "-80,-95,60"),
]
SEATED = [   # the front end, X 0, is where the chute's forward wall stands
    ("Front end, from outside the chute: the screw wall beside the forward wall", "-55,-75,45"),
    ("Front end, from inside the chute: the forward wall, the gap, the deck past it", "-55,60,45"),
    ("From above: chute side at the top, the forward wall on the left", "10,-18.1,160"),
    ("Along the lip from the front end: the part in the cut-out, below the main edge", "-150,-4,6"),
]
SIZE = (1000, 760)
BG = (29, 31, 33)


def shoot(osc, out, eye, defines=()):
    d = [a for x in ('part="assembly"', *defines) for a in ("-D", x)]
    osc.run(HERE / "model.scad", out, "--preview", f"--imgsize={SIZE[0]},{SIZE[1]}", "--colorscheme=Tomorrow Night",
            f"--camera={eye},{AT}", "--viewall", *d)


def sheet(osc, path, defines=(), shots=SHOTS):
    font = ImageFont.load_default(26)
    with tempfile.TemporaryDirectory() as tmp:
        pngs = [Path(tmp) / f"{i}.png" for i in range(len(shots))]
        with ThreadPoolExecutor(4) as pool:
            for j in [pool.submit(shoot, osc, p, s[1], defines) for p, s in zip(pngs, shots)]:
                j.result()
        img = Image.new("RGB", (2 * SIZE[0], 2 * (SIZE[1] + 44)), BG)
        draw = ImageDraw.Draw(img)
        for i, (p, s) in enumerate(zip(pngs, shots)):
            x, y = (i % 2) * SIZE[0], (i // 2) * (SIZE[1] + 44)
            img.paste(Image.open(p).convert("RGB"), (x, y + 44))
            draw.text((x + 16, y + 8), s[0], fill=(240, 240, 240), font=font)
        path.parent.mkdir(exist_ok=True)
        img.save(path, optimize=True)
    print(f"   {path}")


if __name__ == "__main__":
    osc = OpenSCAD()
    sheet(osc, HERE / "out" / "assembly.png")
    sheet(osc, HERE / "out" / "seated.png", ("with_chute=true",), SEATED)
    scad = HERE / "model.scad"
    with ThreadPoolExecutor(4) as pool:   # (name, part, colour)
        bodies = list(pool.map(lambda b: scad_body(b[0], scad, [f'part="{b[1]}"'], b[2]), [
            ("wiper", "wiper", "#b9a8e0"), ("spring cartridge", "cartridge", "#e0a050"), ("brush cartridge", "brush_cartridge", "#7ec8a0"), ("PTFE tube", "tube", "#f2f2f2"),
            ("brush", "brush", "#b08d3c"), ("chute stand-in", "chute", "#7d858f")]))
    print("   " + str(write_viewer(HERE / "out" / "k2-nozzle-wiper_3d.html", "k2-nozzle-wiper on the chute stand-in", bodies,
                                    note="as installed · X along the lip, Y to the chute, Z up",
                                    views={"datum corner": ((-2, -2, 0), (-35, -30, 28))}, start="datum corner")))
    osc.cleanup()
