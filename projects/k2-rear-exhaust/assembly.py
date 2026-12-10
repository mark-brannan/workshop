"""The pictures for the README, drawn from model.scad: `shop build` runs this after the meshes.

out/assembly.png  as mounted, the foot from both sides with the door in and pulled, and the print pose
out/foot-section.png  the foot cut at mid depth, to scale, with its dimensions
"""

import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from shop.scad import OpenSCAD
from shop.viewer import STANDIN, Scene, scad_body, write_viewer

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
    write_bracket_pose()
    print(f"   {HERE / 'out' / 'assembly.png'}\n   {HERE / 'out' / 'foot-section.png'}\n   {html}\n   {outlets}")


def write_bracket_pose():
    """out/bracket-print-pose.png: both cutaway brackets as they print, mouth on the bed."""
    osc, font = OpenSCAD(), ImageFont.load_default(26)
    cut = ["D=29", "posts_on=false", 'outlets="cutaway"', 'joint="friction_lip"', 'part="brackets"']
    shots = [("From above the bed: mouth down, walls upright", "60,-200,260,0,48,24"),
             ("From the panel side: the ramped corner, no flat roof", "60,300,-120,0,48,24")]
    sheet = Image.new("RGB", (2 * SIZE[0], SIZE[1] + 88), BG)
    draw = ImageDraw.Draw(sheet)
    with tempfile.TemporaryDirectory() as tmp:
        for k, (say, cam) in enumerate(shots):
            png = Path(tmp) / f"{k}.png"
            shoot(osc, png, cut, cam, ["--viewall"])
            sheet.paste(Image.open(png).convert("RGB"), (SIZE[0] * k, 44))
            draw.text((SIZE[0] * k + 16, 8), say, fill=(240, 240, 240), font=font)
    draw.text((16, SIZE[1] + 50), "outlet's mouth on the bed; the box's bottom-front corner ramped at 48 degrees",
              fill=(200, 200, 200), font=font)
    sheet.save(HERE / "out" / "bracket-print-pose.png", optimize=True)
    osc.cleanup()


def write_outlets_3d():
    """The two cutaway joints, one tab each, the printer's right outlet only: fitted on top, the bracket lifted off below;
    and out/outlet-joint-section.png, each cut through the outlet's middle."""
    model = HERE / "model.scad"
    sand, teal = "#d9c08a", "#7fd1c7"
    designs = [("friction fit", "friction"), ("friction fit + thin lip", "friction_lip")]
    scenes = []
    for name, j in designs:
        base = ['D=29', 'posts_on=false', 'outlets="cutaway"', f'joint="{j}"']
        bodies = []
        for ex, z, tag in ((0, 0, "fitted"), (70, -200, "lifted off")):
            for b in (scad_body(f"{tag}: shell", model, base + ['part="zoom_shell"'], sand, ghost=False),
                      scad_body(f"{tag}: bracket", model, base + ['part="zoom_bracket"', f"explode={ex}"], teal, ghost=False)):
                b.mesh.apply_translation((0, 0, z))
                bodies.append(b)
        scenes.append(Scene(name, bodies, note=f"the printer's right outlet, seen from behind, {name}: fitted on top, the bracket lifted off below",
                            views={"behind": ((0, -28, 0), (90, -260, 60)), "lifted, behind": ((0, -28, -200), (90, -260, -150)),
                                   "lifted, panel side": ((0, -28, -200), (70, 230, -240))}))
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
    return write_viewer(HERE / "out" / "k2-rear-exhaust_outlets_3d.html", "k2-rear-exhaust cutaway joints: friction fit, friction fit + thin lip", scenes=scenes)


def write_3d():
    """The rotatable view, as mounted, one tab per design. The panel and outlets are the printer's own, see-through,
    never printed; each tab shows them, so every design is seen in place."""
    model = HERE / "model.scad"
    sand, teal, grey = "#d9c08a", "#7fd1c7", STANDIN
    panel = scad_body("K2 back panel (printer's, not printed)", model, ['part="panel"'], grey, ghost=True)
    panel.hidden = True   # available, unticked: it covered the parts to look at
    left = scad_body("left outlet (printer's, not printed)", model, ['part="outlet_left"'], grey, ghost=True)
    right = scad_body("right outlet (printer's, not printed)", model, ['part="outlet_right"'], grey, ghost=True)
    printers = [panel, left, right]
    # camera views in the viewer's frame: x across (right seen from behind), -y out from the panel, z up
    around = {"from behind": ((0, -28, 0), (150, -560, 140)), "panel side": ((0, -28, 0), (150, 420, 140))}
    first = Scene("first design, 56 deep", [
        scad_body("shell (printed)", model, ['part="shell_mounted"'], sand),
        scad_body("slide door (printed)", model, ['part="door_mounted"'], teal), *printers],
        views={**around,
               "chute foot, behind": ((41, -28, -58), (-60, -270, -10)),
               "chute foot, panel side": ((41, -28, -58), (135, 230, 10)),
               "screw bosses": ((40.5, -28, 67), (40, 200, 110)),
               "magnet pockets": ((0, 0, 0), (0, 380, 0))},
        note="shell and door print; the see-through panel and outlets are the printer's own, drawn for place only")
    # the default build, first in the page: as mounted, and the two brackets as they print
    now = ['D=29', 'outlets="cutaway"', 'posts_on=false', 'joint="friction_lip"']
    current = Scene("current: 29 deep, ramped brackets", [
        scad_body("shell (printed)", model, now + ['part="shell_mounted"'], sand, ghost=False),
        scad_body("slide door (printed)", model, now + ['part="door_mounted"'], teal, ghost=False),
        scad_body("left bracket (printed)", model, now + ['part="bracket_left"'], teal, ghost=False),
        scad_body("right bracket (printed)", model, now + ['part="bracket_right"'], teal, ghost=False), *printers],
        views={**around, "outlet, behind": ((105, -30, 35), (185, -260, -40)), "outlet, panel side": ((105, -20, 35), (160, 200, 20))},
        note="the default build, as mounted")
    printing = Scene("current brackets as they print", [
        scad_body("both brackets, mouth down", model, now + ['part="brackets"'], teal, ghost=False)],
        views={"from above": ((0, 0, 25), (120, -260, 220)), "the ramp": ((0, 0, 25), (60, 300, 120))},
        note="mouth on the bed, ramped corner, no flat roof")
    # drawn 2026-12-07, not chosen
    thin = ['D=29', 'outlets="bracket"', 'posts_on=false']
    brackets = Scene("29 deep, outlet brackets", [
        scad_body("thin shell, 29", model, thin + ['part="shell_mounted"'], sand, ghost=False),
        scad_body("thin shell's door", model, thin + ['part="door_mounted"'], teal, ghost=False),
        scad_body("left outlet bracket (printed, screwed on)", model, thin + ['part="bracket_left"'], teal, ghost=False),
        scad_body("right outlet bracket (printed, screwed on)", model, thin + ['part="bracket_right"'], teal, ghost=False),
        *printers],
        views={**around, "brackets": ((0, -28, 40), (160, -330, 260)), "bracket screws": ((105, -20, 55), (160, -120, 200))},
        note="not chosen: the thin shell with flat outlet brackets screwed on")
    # drawn 2026-12-08, not chosen: a window in the back under each outlet, the bracket a box over it, in two joints
    cutaways = []
    for j, say in (("lap", "flange screwed through the back"), ("lip", "walls through to an inside lip")):
        cut = ['D=29', 'outlets="cutaway"', 'posts_on=false', f'joint="{j}"']
        cutaways.append(Scene(f"cutaway, {j}", [
            scad_body(f"cutaway shell ({j})", model, cut + ['part="shell_mounted"'], sand, ghost=False),
            scad_body(f"left box bracket ({j})", model, cut + ['part="bracket_left"'], teal, ghost=False),
            scad_body(f"right box bracket ({j})", model, cut + ['part="bracket_right"'], teal, ghost=False), *printers],
            views={**around, "outlet, behind": ((105, -30, 35), (185, -260, -40)), "outlet, panel side": ((105, -20, 35), (160, 200, 20))},
            note=f"not chosen: the cutaway, {j} joint: {say}"))
    return write_viewer(HERE / "out" / "k2-rear-exhaust_3d.html", "k2-rear-exhaust, as mounted",
                        scenes=[current, printing, first, brackets, *cutaways])

if __name__ == "__main__":
    main()
