"""The pictures for the README, drawn from model.scad: `shop build` runs this after the meshes.

out/assembly.png  as mounted, the foot from both sides with the door in and pulled, and the print pose
out/foot-section.png  the foot cut at mid depth, to scale, with its dimensions
out/screw-bosses.png  the shell's screw pads round the left window, from the panel side
out/test-plate.png  the test plate as it prints, from part-test-plate.scad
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


def shoot(osc, out, defines, camera, extra, size=SIZE, scad="model.scad"):
    d = [a for x in defines for a in ("-D", x)]
    osc.run(HERE / scad, out, "--render", f"--imgsize={size[0]},{size[1]}", "--colorscheme=Tomorrow Night",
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
    write_joint_pictures()
    write_vent_section()
    print(f"   {HERE / 'out' / 'assembly.png'}\n   {HERE / 'out' / 'foot-section.png'}\n   {html}\n   {outlets}")


def write_bracket_pose():
    """out/bracket-print-pose.png: both cutaway brackets as they print, mouth on the bed."""
    osc, font = OpenSCAD(), ImageFont.load_default(26)
    cut = ['part="brackets"']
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


def write_vent_section():
    """out/vent-section.png: the right outlet cut through its middle and through a saddle, lid shut and at its stop.
    Seen from the side: the panel on the left, the mouth up."""
    osc, font = OpenSCAD(), ImageFont.load_default(26)
    shots = [("Shut: cut through the middle", 0, 105), ("Fans on: open to its stop, 65", 65, 105),
             ("Shut: cut 2 from the side wall, through a saddle", 0, 132.6), ("Open: the lid on the saddle's shoulder", 65, 132.6)]
    w, h = 900, 760
    sheet = Image.new("RGB", (2 * w, 2 * (h + 44)), BG)
    draw = ImageDraw.Draw(sheet)
    with tempfile.TemporaryDirectory() as tmp:
        for k, (say, pose, x) in enumerate(shots):
            png = Path(tmp) / f"{k}.png"
            shoot(osc, png, ['part="vent_cut"', f"vent_pose={pose}", f"vent_cut_x={x}"], "-40,-28,62,105,-28,62", ["--projection=ortho"], (w, h))
            sheet.paste(Image.open(png).convert("RGB"), (w * (k % 2), (h + 44) * (k // 2) + 44))
            draw.text((w * (k % 2) + 16, (h + 44) * (k // 2) + 8), say, fill=(240, 240, 240), font=font)
    sheet.save(HERE / "out" / "vent-section.png", optimize=True)
    osc.cleanup()


def write_joint_pictures():
    """The README's joint pictures, drawn from the model each build so they never show a retired joint:
    out/screw-bosses.png (the shell's pads round the left window, panel side) and out/test-plate.png (as it prints)."""
    osc = OpenSCAD()
    shoot(osc, HERE / "out" / "screw-bosses.png", ['part="shell_mounted"'], "-55,150,22,-105,-14,46", [], (1200, 800))
    shoot(osc, HERE / "out" / "test-plate.png", [], "105,-250,240,20,0,20", [], (1200, 800), scad="part-test-plate.scad")
    osc.cleanup()


def write_outlets_3d():
    """out/k2-rear-exhaust_outlets_3d.html: the printer's right outlet close up, drawn from the same model and the same
    defaults as the full view, so the two never differ: fitted, the bracket and lid lifted off, and the lid open."""
    model = HERE / "model.scad"
    sand, teal = "#d9c08a", "#7fd1c7"

    def bodies(explode=0, pose=0):
        ex = [f"explode={explode}"]
        return [scad_body("shell, the right outlet's corner (printed)", model, ['part="zoom_shell"'], sand),
                scad_body("right bracket (printed)", model, ['part="zoom_bracket"', *ex], teal),
                scad_body("right vent lid (printed)", model, ['part="zoom_vent_lid"', *ex, f"vent_pose={pose}"], sand)]

    views = {"behind": ((0, -28, 0), (90, -260, 60)), "panel side": ((0, -28, 0), (70, 230, 40)),
             "down the mouth": ((0, -28, 30), (0, -60, 220))}
    scenes = [Scene("fitted", bodies(), views=views, note="the printer's right outlet, as mounted, the lid shut"),
              Scene("lifted off", bodies(explode=70), views=views, note="the bracket and its lid lifted 70 straight up off the shell"),
              Scene("vent open", bodies(pose=65), views=views, note="the lid at its stop, 65 degrees: fans on")]
    return write_viewer(HERE / "out" / "k2-rear-exhaust_outlets_3d.html", "k2-rear-exhaust, the right outlet", scenes=scenes)


def write_3d():
    """The rotatable view of the current design: as mounted, and the brackets as they print. Every part opens see-through. The panel is the printer's own, never printed."""
    model = HERE / "model.scad"
    sand, teal, grey = "#d9c08a", "#7fd1c7", STANDIN
    panel = scad_body("K2 back panel (printer's, not printed)", model, ['part="panel"'], grey)
    panel.hidden = True   # available, unticked: it covered the parts to look at
    printers = [panel]
    # camera views in the viewer's frame: x across (right seen from behind), -y out from the panel, z up
    around = {"from behind": ((0, -28, 0), (150, -560, 140)), "panel side": ((0, -28, 0), (150, 420, 140))}
    # the default build, first in the page: as mounted, and the two brackets as they print
    current = Scene("current: 29 deep, ramped brackets", [
        scad_body("shell (printed)", model, ['part="shell_mounted"'], sand),
        scad_body("slide door (printed)", model, ['part="door_mounted"'], teal),
        scad_body("left bracket (printed)", model, ['part="bracket_left"'], teal),
        scad_body("right bracket (printed)", model, ['part="bracket_right"'], teal),
        scad_body("left vent lid (printed)", model, ['part="vent_lid_left"'], sand),
        scad_body("right vent lid (printed)", model, ['part="vent_lid_right"'], sand), *printers],
        views={**around, "outlet, behind": ((105, -30, 35), (185, -260, -40)), "outlet, panel side": ((105, -20, 35), (160, 200, 20))},
        note="the default build, as mounted")
    vents = Scene("vents open (pencil)", [
        scad_body("left bracket (printed)", model, ['part="bracket_left"'], teal),
        scad_body("right bracket (printed)", model, ['part="bracket_right"'], teal),
        scad_body("left vent lid, open 65", model, ['part="vent_lid_left"', "vent_pose=65"], sand),
        scad_body("right vent lid, open 65", model, ['part="vent_lid_right"', "vent_pose=65"], sand)],
        views={"outlet, behind": ((105, -30, 65), (185, -200, 130)), "down the mouth": ((105, -28, 60), (105, -60, 220)),
               "outlet, panel side": ((105, -20, 65), (160, 160, 120))},
        note="the lids at their stop, 65 degrees: fans on")
    printing = Scene("current brackets as they print", [
        scad_body("both brackets, mouth down", model, ['part="brackets"'], teal)],
        views={"from above": ((0, 0, 25), (120, -260, 220)), "the ramp": ((0, 0, 25), (60, 300, 120))},
        note="mouth on the bed, ramped corner, no flat roof")
    # the test plate, drawn from its own part file so the view shows what prints, options and all: its two pieces as
    # mounted, in place on the full shell (unticked), and the plate as it lies on the bed
    plate = HERE / "part-test-plate.scad"
    fitting = Scene("test plate: the left joint as it fits", [
        scad_body("shell piece (printed)", plate, ['part="test_shell_mounted"'], sand),
        scad_body("left bracket (printed)", plate, ['part="bracket_left"'], teal),
        hidden(scad_body("full shell (the design)", model, ['part="shell_mounted"'], grey)), hidden(panel)],
        views={"outlet, behind": ((-105, -30, 35), (-185, -260, -40)), "outlet, panel side": ((-105, -20, 35), (-160, 200, 20))},
        note="cut from the same shell and bracket as the assembly")
    on_bed = Scene("test plate as it prints", [scad_body("test plate", plate, [], teal)],
                   views={"from above": ((80, 0, 25), (200, -260, 220))}, note="part-test-plate.scad, fins and all")
    return write_viewer(HERE / "out" / "k2-rear-exhaust_3d.html", "k2-rear-exhaust, as mounted",
                        scenes=[current, vents, printing, fitting, on_bed])


def hidden(body):
    body.hidden = True
    return body

if __name__ == "__main__":
    main()
