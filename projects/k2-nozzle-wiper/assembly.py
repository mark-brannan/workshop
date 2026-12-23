"""The pictures for the README, drawn from model.scad: `shop build` runs this after the meshes.

out/assembly.png  as installed, props off, with the PTFE tube (white) and the brass brush (dark head, brass bristles)
out/seated.png    the same, seated on the chute stand-in (grey; the inserts brass)
out/k2-nozzle-wiper_3d.html  rotatable, the project's one view: the bare mount (part-bare.scad, the current design), tube and
                             brush on the chute stand-in; the S's dovetail and the brush holder's dovetails and the cartridge wiper (model.scad) as "before" tabs
out/k2-nozzle-wiper_bare-print_3d.html  rotatable: the bare plate as it prints
out/k2-nozzle-wiper_s-print_3d.html  rotatable: the tube holder alone, as it prints
"""

import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from shop.scad import OpenSCAD
from shop.viewer import Scene, scad_body, write_viewer

HERE = Path(__file__).parent
DATUM_C = (-0.2, -4.0, 3.1)   # model.scad's datum_c: the datum in its construction frame


def d(x, y, z):   # a construction-frame point in the installed (datum) frame, as model.scad's to_datum(): origin at the datum, machine axes
    return f"{-(y - DATUM_C[1]):g},{x - DATUM_C[0]:g},{z - DATUM_C[2]:g}"


AT = d(10, -18, -9)   # the middle of the part, as installed
# label, camera eye; the nozzle wipes along machine X: chute (-X), tube, chute wall, brush (+X)
SHOTS = [
    ("One side: the brush in its cradle, the far end open, the head butting the jaw", d(100, -95, 75)),
    ("Side on: the cradle's wall and the brush above it", d(-170, -18, -5)),
    ("From above: chute side at the top", d(10, -18.1, 160)),
    ("The other side: the clear run in front of the mount screws", d(-80, -95, 60)),
]
SEATED = [   # the forward wall stands at the part's front end, toward the printer's front door
    ("Front end, from outside the chute: the screw wall beside the forward wall", d(-55, -75, 45)),
    ("Front end, from inside the chute: the forward wall, the gap, the deck past it", d(-55, 60, 45)),
    ("From above: chute side at the top, the forward wall on the left", d(10, -18.1, 160)),
    ("Along the lip from the front end: the part in the cut-out, below the main edge", d(-150, -4, 6)),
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
    cartridge = Scene("cartridge wiper (before)", bodies, {"datum corner": ((-2, -1.8, -3.1), (26, -34.8, 24.9))},
                      "as installed · origin at the datum, machine axes: +X outward from the chute, +Y toward the back of the chamber, Z up",
                      "datum corner")
    tube, chute = bodies[3], bodies[5]

    def bare_scene(name, joint, spring_joint):   # one tab per grip: the brush holder's cleat or dovetails, the S's tail or cleat
        j, sj = f'joint="{joint}"', f'spring_joint="{spring_joint}"'
        return Scene(name, [
            scad_body("bare mount", HERE / "part-bare.scad", ['piece="mount"', j, sj], color="#b9a8e0"),
            scad_body("S spring", HERE / "part-bare.scad", ['piece="spring"', sj], "#e0a050"),
            # round heads on the plate's flat face, at their slots' top ends
            scad_body("M3 heads", HERE / "part-bare.scad", ["screw_heads=true"], "#c0c4c8"),
            scad_body("brush holder", HERE / "part-bare.scad", ['piece="brush"', j], "#7ec8a0"),
            tube, scad_body("brush", HERE / "part-bare.scad", ['piece="brush_standin"'], "#b08d3c"), chute],
            {"datum corner": ((-2, 10, -6), (26, -24, 18)), "along the wipe": ((20, 10, -4), (20, -60, 10)),
             "end on": ((3, 0, -6), (3, -60, -6))},
            "as installed · origin at the datum, machine axes: +X outward from the chute, +Y toward the back of the chamber, Z up",
            "end on")

    with ThreadPoolExecutor(3) as pool:
        scenes = list(pool.map(lambda a: bare_scene(*a), [("S on its dovetail, brush on two cleats", "cleat", "dovetail"), ("S on a cleat (before)", "cleat", "cleat"), ("dovetails (before)", "dovetail", "dovetail")]))
    # the current design opens the project's one view (the page shop view and the Stop hook point at), the older ones as tabs
    print("   " + str(write_viewer(HERE / "out" / "k2-nozzle-wiper_3d.html", "bare mount on the chute stand-in",
                                    scenes=[*scenes, cartridge])))
    pp = HERE / "part-bare-print.scad"   # the derived print as it prints: the parts, and their brims and fins apart
    printed = [scad_body("S, mount and brush holder", pp, ['breakaway_fins="off"'], "#b9a8e0"),
               scad_body("brims and fins", pp, ['breakaway_fins="only"'], "#e0a050")]
    print("   " + str(write_viewer(HERE / "out" / "k2-nozzle-wiper_bare-print_3d.html", "S, bare mount and brush holder as they print", printed,
                                    note="as printed · the bed is Z 0", views={"holder end on": ((75, 10, 15), (75, -80, 15))}, start="holder end on")))
    sp = HERE / "part-s-print.scad"
    print("   " + str(write_viewer(HERE / "out" / "k2-nozzle-wiper_s-print_3d.html", "tube holder alone as it prints",
                                    [scad_body("tube holder", sp, ['breakaway_fins="off"'], "#e0a050"), scad_body("brim", sp, ['breakaway_fins="only"'], "#7d858f")],
                                    note="as printed · the bed is Z 0", views={"socket end on": ((-56, 10, 2), (-56, -40, 14))}, start="socket end on")))
    osc.cleanup()
