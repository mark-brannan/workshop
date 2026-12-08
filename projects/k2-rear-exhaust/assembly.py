"""The pictures for the README, drawn from model.scad: `shop build` runs this after the meshes.

out/assembly.png  as mounted, the foot from both sides with the door in and pulled, and the print pose
out/foot-section.png  the foot cut at mid depth, to scale, with its dimensions
"""

import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from shop.scad import OpenSCAD
from shop.viewer import STANDIN, scad_body, write_viewer

HERE = Path(__file__).parent
FOOT = "41,-28,-58"   # the door, in the assembly's frame (model x, -z, y)
# label, defines, camera (eye then centre), extra args
SHOTS = [
    ("As mounted, seen from behind the printer: chute right of centre", ['part="assembly"'], "150,-560,140,0,-28,0", ["--viewall"]),
    ("On the bed: flat face down, open side up", ['part="shell"'], "190,-330,300,0,0,20", ["--viewall"]),
    ("Foot from the panel side (panel taken away): door in", ['part="assembly"', "panel=false"], f"135,230,10,{FOOT}", []),
    ("Same: door pulled 45, waste drops through", ['part="assembly"', "panel=false", "door_pull=45"], f"135,230,10,{FOOT}", []),
    ("Foot from behind: the door's lip against the flat face", ['part="assembly"'], f"-60,-270,-10,{FOOT}", []),
    ("Same: door pulled 45", ['part="assembly"', "door_pull=45"], f"-60,-270,-10,{FOOT}", []),
]
SIZE = (1000, 700)
BG = (29, 31, 33)


def shoot(osc, out, defines, camera, extra, size=SIZE):
    d = [a for x in defines for a in ("-D", x)]
    osc.run(HERE / "model.scad", out, "--render", f"--imgsize={size[0]},{size[1]}", "--colorscheme=Tomorrow Night",
            f"--camera={camera}", *extra, *d)


def main():
    osc = OpenSCAD()
    font = ImageFont.load_default(26)
    with tempfile.TemporaryDirectory() as tmp:
        pngs = [Path(tmp) / f"{i}.png" for i in range(len(SHOTS))]
        sect = Path(tmp) / "section.png"
        with ThreadPoolExecutor(4) as pool:
            jobs = [pool.submit(shoot, osc, p, s[1], s[2], s[3]) for p, s in zip(pngs, SHOTS)]
            jobs.append(pool.submit(shoot, osc, sect, ['part="section"'], "40.5,-36,430,40.5,-36,0", ["--projection=ortho"], (1600, 1000)))
            for j in jobs:
                j.result()
        sheet = Image.new("RGB", (2 * SIZE[0], 3 * (SIZE[1] + 44)), BG)
        draw = ImageDraw.Draw(sheet)
        for i, (p, s) in enumerate(zip(pngs, SHOTS)):
            x, y = (i % 2) * SIZE[0], (i // 2) * (SIZE[1] + 44)
            sheet.paste(Image.open(p).convert("RGB"), (x, y + 44))
            draw.text((x + 16, y + 8), s[0], fill=(240, 240, 240), font=font)
        (HERE / "out").mkdir(exist_ok=True)
        sheet.save(HERE / "out" / "assembly.png", optimize=True)
        Image.open(sect).convert("RGB").save(HERE / "out" / "foot-section.png", optimize=True)
    osc.cleanup()
    html = write_3d()
    outlets = write_outlets_3d()
    print(f"   {HERE / 'out' / 'assembly.png'}\n   {HERE / 'out' / 'foot-section.png'}\n   {html}\n   {outlets}")


def write_outlets_3d():
    """The two cutaway joints side by side, the printer's right outlet only: assembled above, the bracket lifted off below;
    and out/outlet-joint-section.png, each cut through the outlet's middle."""
    model = HERE / "model.scad"
    sand, teal = "#d9c08a", "#7fd1c7"
    designs = [("press fit", "press"), ("press fit + thin lip", "press_lip")]
    bodies, views = [], {}
    for k, (name, j) in enumerate(designs):
        base = ['D=29', 'posts_on=false', 'outlets="cutaway"', f'joint="{j}"']
        x = 160 * k
        for row, (ex, z) in enumerate(((0, 0), (70, -200))):
            tag = "fitted" if row == 0 else "lifted off"
            pair = (scad_body(f"{name}, {tag}: shell", model, base + ['part="zoom_shell"'], sand, ghost=False),
                    scad_body(f"{name}, {tag}: bracket", model, base + ['part="zoom_bracket"', f"explode={ex}"], teal, ghost=False))
            for b in pair:
                b.mesh.apply_translation((x, 0, z))
                bodies.append(b)
        views[f"{name}, behind"] = ((x, -28, 0), (x + 90, -260, 60))
        views[f"{name}, lifted, behind"] = ((x, -28, -200), (x + 90, -260, -150))
        views[f"{name}, lifted, panel side"] = ((x, -28, -200), (x + 70, 230, -240))
    views["both, behind"] = ((80, -28, -90), (80, -560, 40))
    # the joint cut flat through the outlet's middle, close on the window's lower edge
    osc, font = OpenSCAD(), ImageFont.load_default(26)
    sheet = Image.new("RGB", (2 * 900, 900 + 44), BG)
    draw = ImageDraw.Draw(sheet)
    with tempfile.TemporaryDirectory() as tmp:
        for k, (name, j) in enumerate(designs):
            png = Path(tmp) / f"{j}.png"
            osc.run(model, png, "--imgsize=900,900", "--colorscheme=Tomorrow Night", "--projection=ortho",
                    "--camera=29,19,70,29,19,0", "-D", "D=29", "-D", "posts_on=false", "-D", 'outlets="cutaway"',
                    "-D", f'joint="{j}"', "-D", 'part="joint_cut"')
            sheet.paste(Image.open(png).convert("RGB"), (900 * k, 44))
            draw.text((900 * k + 16, 8), f"{name}: the box bottom through the back, from the printer's left", fill=(240, 240, 240), font=font)
    draw.text((16, 900), "sand: shell (its back, 2.4 thick, running down)   teal: the box   panel to the left, up is up", fill=(200, 200, 200), font=font)
    sheet.save(HERE / "out" / "outlet-joint-section.png", optimize=True)
    osc.cleanup()
    return write_viewer(HERE / "out" / "k2-rear-exhaust_outlets_3d.html", "k2-rear-exhaust cutaway joints: press fit, press fit + thin lip", bodies,
                        note="the printer's right outlet, seen from behind; left: press fit, right: press fit + thin lip; top row fitted, bottom row the bracket lifted off",
                        views=views)


def write_3d():
    """The rotatable view, as mounted. The panel and outlets are the printer's own, see-through, never printed."""
    model = HERE / "model.scad"
    sand, teal, grey = "#d9c08a", "#7fd1c7", STANDIN
    shell = scad_body("shell (printed)", model, ['part="shell_mounted"'], sand)
    door = scad_body("slide door (printed)", model, ['part="door_mounted"'], teal)
    panel = scad_body("K2 back panel (printer's, not printed)", model, ['part="panel"'], grey, ghost=True)
    panel.hidden = True   # available, unticked: it covered the parts to look at
    left = scad_body("left outlet (printer's, not printed)", model, ['part="outlet_left"'], grey, ghost=True)
    right = scad_body("right outlet (printer's, not printed)", model, ['part="outlet_right"'], grey, ghost=True)
    # The thin shell (29) with its flat outlet brackets, drawn beside the 56 (drawn 2026-12-07, not chosen): 360 to the right
    thin = ['D=29', 'outlets="bracket"', 'posts_on=false']
    variant = [scad_body("thin shell, 29 (drawn beside)", model, thin + ['part="shell_mounted"'], sand, ghost=False),
               scad_body("thin shell's door", model, thin + ['part="door_mounted"'], teal, ghost=False),
               scad_body("left outlet bracket (printed, screwed on)", model, thin + ['part="bracket_left"'], teal, ghost=False),
               scad_body("right outlet bracket (printed, screwed on)", model, thin + ['part="bracket_right"'], teal, ghost=False)]
    for b in variant:
        b.mesh.apply_translation((360, 0, 0))
    # The cutaway (drawn 2026-12-08, not chosen): a window in the back under each outlet, the bracket a box over it,
    # in its two joints, lap at 720 and lip at 1080
    for k, (j, say) in enumerate((("lap", "lap: flange screwed through the back"), ("lip", "lip: walls through to an inside lip"))):
        cut = ['D=29', 'outlets="cutaway"', 'posts_on=false', f'joint="{j}"']
        bodies = [scad_body(f"cutaway shell, {say}", model, cut + ['part="shell_mounted"'], sand, ghost=False),
                  scad_body(f"cutaway {j}: left box bracket", model, cut + ['part="bracket_left"'], teal, ghost=False),
                  scad_body(f"cutaway {j}: right box bracket", model, cut + ['part="bracket_right"'], teal, ghost=False)]
        for b in bodies:
            b.mesh.apply_translation((720 + 360 * k, 0, 0))
        variant += bodies
    # camera views in the viewer's frame: x across (right seen from behind), -y out from the panel, z up
    views = {
        "from behind": ((0, -28, 0), (150, -560, 140)),
        "panel side": ((0, -28, 0), (150, 420, 140)),
        "chute foot, behind": ((41, -28, -58), (-60, -270, -10)),
        "chute foot, panel side": ((41, -28, -58), (135, 230, 10)),
        "screw bosses": ((40.5, -28, 67), (40, 200, 110)),
        "magnet pockets": ((0, 0, 0), (0, 380, 0)),
        "thin shell, brackets": ((360, -28, 40), (520, -330, 260)),
        "bracket screws": ((465, -20, 55), (520, -120, 200)),
        "cutaway lap, behind": ((825, -30, 35), (905, -260, -40)),
        "cutaway lap, panel side": ((825, -20, 35), (880, 200, 20)),
        "cutaway lip, behind": ((1185, -30, 35), (1265, -260, -40)),
        "cutaway lip, panel side": ((1185, -20, 35), (1240, 200, 20)),
    }
    return write_viewer(HERE / "out" / "k2-rear-exhaust_3d.html", "k2-rear-exhaust, as mounted", [shell, door, panel, left, right, *variant],
                        note="shell and door print; the see-through panel and outlets are the printer's own, drawn for place only; to the right, the thin shell with its screwed-on outlet brackets, then the cutaway in its two joints, lap and lip",
                        views=views)


if __name__ == "__main__":
    main()
