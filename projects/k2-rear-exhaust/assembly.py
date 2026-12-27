"""The pictures for the README, drawn from model.scad: `shop build` runs this after the meshes.

out/assembly.png  as mounted, the foot from both sides with the door in and pulled, and the print pose
out/foot-section.png  the foot cut at mid depth, to scale, with its dimensions
out/adapter.png  the segment adapter on the stub: from behind, and cut through the chute's middle
out/screw-bosses.png  the shell's screw pads round the left window, from the panel side
out/test-plate.png  the test plate as it prints, from part-test-plate.scad
out/k2-rear-exhaust_outlets_3d.html  the test print's own 3D view, from part-test-plate.scad
out/k2-rear-exhaust_vent-hinge-concept_3d.html, out/vent-hinge-concept-*.png  a study of the vent lid's hinge, from concept-vent-hinge.scad
"""

import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from shop.scad import OpenSCAD
from shop.travel import Hinge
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
# the vent lids' cone hinge, in the assembly's frame: the cones' axis across both outlets, 15 in from the front wall's
# inside and 3.5 under the shut lid; 0 is shut, 65 its stop. The view's slider and the test's sweep both take this one
VENT_HINGE = Hinge((105, 15 - 50.15, 55 - 3.5), (1, 0, 0), 0, 65)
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
    write_adapter()
    concept = write_vent_hinge_concept()
    print(f"   {HERE / 'out' / 'assembly.png'}\n   {HERE / 'out' / 'foot-section.png'}\n   {html}\n   {outlets}\n   {concept}")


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


def write_adapter():
    """out/adapter.png: the segment adapter on the shell's stub, from behind and cut through the chute's middle (panel on the left)."""
    osc, font = OpenSCAD(), ImageFont.load_default(26)
    shots = [("From behind: sleeve on the stub, cut back round the door's pull", ['part="assembly"'], "230,-330,-40,41,-30,-100", []),
             ("Cut through the chute's middle: the panel on the left", ['part="adapter_cut"'], "-400,-20,-105,40,-20,-105", ["--projection=ortho"])]
    sheet = Image.new("RGB", (2 * SIZE[0], SIZE[1] + 44), BG)
    draw = ImageDraw.Draw(sheet)
    with tempfile.TemporaryDirectory() as tmp:
        for k, (say, cut, cam, extra) in enumerate(shots):
            png = Path(tmp) / f"{k}.png"
            shoot(osc, png, cut, cam, extra)
            sheet.paste(Image.open(png).convert("RGB"), (SIZE[0] * k, 44))
            draw.text((SIZE[0] * k + 16, 8), say, fill=(240, 240, 240), font=font)
    sheet.save(HERE / "out" / "adapter.png", optimize=True)
    osc.cleanup()


def write_vent_section():
    """out/vent-section.png: the right outlet cut through its middle and through a cone's boss: the lid shut, open at
    its stop, and going in. Seen from the side: the panel on the left, the mouth up."""
    osc, font = OpenSCAD(), ImageFont.load_default(26)
    boss = 105 + 29.65 - 1.6   # 1.6 out from the side wall's inside: through the boss, its groove and the cone in it
    shots = [("Shut: cut through the middle", 0, 0, 0, 105), ("Shut: cut 1.6 from the side wall, through a cone's boss", 0, 0, 0, boss),
             ("Fans on: open to its stop, 65, the lid's top on the strips", 65, 0, 0, 105),
             ("Going in: tilted 70, each cone over its way in", 70, 5, 7, boss)]
    w, h = 900, 760
    sheet = Image.new("RGB", (2 * w, 2 * (h + 44)), BG)
    draw = ImageDraw.Draw(sheet)
    with tempfile.TemporaryDirectory() as tmp:
        for k, (say, pose, slide, lift, x) in enumerate(shots):
            png = Path(tmp) / f"{k}.png"
            shoot(osc, png, ['part="vent_cut"', f"vent_pose={pose}", f"vent_slide={slide}", f"vent_lift={lift}", f"vent_cut_x={x}"],
                  "-40,-28,62,105,-28,62", ["--projection=ortho"], (w, h))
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
    """out/k2-rear-exhaust_outlets_3d.html: the test print's own view, and nothing else. Every body is drawn from
    part-test-plate.scad, the file that prints, so the page cannot show a bracket or a cut the test print does not have."""
    plate = HERE / "part-test-plate.scad"
    sand, teal = "#d9c08a", "#7fd1c7"

    def bodies(explode=0, pose=0):
        ex = [f"explode={explode}"]
        return [scad_body("shell piece, cut round the left window (printed)", plate, ['part="test_shell_mounted"'], sand),
                scad_body("left bracket (printed)", plate, ['part="bracket_left"', *ex], teal),
                scad_body("left vent lid (printed)", plate, ['part="vent_lid_left"', *ex, f"vent_pose={pose}"], sand),
                hidden(scad_body("full shell (the main model)", plate, ['part="shell_mounted"'], STANDIN))]

    views = {"behind": ((-105, -30, 35), (-185, -260, -40)), "panel side": ((-105, -20, 35), (-160, 200, 20)),
             "down the mouth": ((-105, -28, 30), (-105, -60, 220))}
    scenes = [Scene("as it fits", bodies(), views=views, note="the test print's two pieces as mounted, the lid shut"),
              Scene("lifted off", bodies(explode=70), views=views, note="the bracket and its lid lifted 70 straight up off the shell piece"),
              Scene("vent open", bodies(pose=65), views=views, note="the lid at its stop, 65 degrees, its top on the strip up each side wall: fans on"),
              Scene("as it prints", [scad_body("test plate", plate, [], teal)],
                    views={"from above": ((80, 0, 25), (200, -260, 220))}, note="part-test-plate.scad as it lies on the bed")]
    return write_viewer(HERE / "out" / "k2-rear-exhaust_outlets_3d.html", "k2-rear-exhaust, the test print", scenes=scenes)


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
        hinged(scad_body("left vent lid (printed)", model, ['part="vent_lid_left"'], sand)),
        hinged(scad_body("right vent lid (printed)", model, ['part="vent_lid_right"'], sand)),
        scad_body("segment adapter (pencil, not printed)", model, ['part="adapter_mounted"'], teal), *printers],
        views={**around, "adapter, from the side": ((41, -30, -110), (-260, -60, -100)), "adapter, behind": ((41, -30, -110), (120, -330, -60)), "outlet, behind": ((105, -30, 35), (185, -260, -40)), "outlet, panel side": ((105, -20, 35), (160, 200, 20))},
        note="the default build, as mounted; each vent lid's slider opens it, from shut to its stop at 65 degrees")
    vents = Scene("vents open (pencil)", [
        scad_body("left bracket (printed)", model, ['part="bracket_left"'], teal),
        scad_body("right bracket (printed)", model, ['part="bracket_right"'], teal),
        scad_body("left vent lid, open 65", model, ['part="vent_lid_left"', "vent_pose=65"], sand),
        scad_body("right vent lid, open 65", model, ['part="vent_lid_right"', "vent_pose=65"], sand)],
        views={"outlet, behind": ((105, -30, 65), (185, -200, 130)), "down the mouth": ((105, -28, 60), (105, -60, 220)),
               "outlet, panel side": ((105, -20, 65), (160, 160, 120))},
        note="the lids at their stop, 65 degrees, each one's top on the strip up each side wall: fans on")
    printing = Scene("current brackets as they print", [
        scad_body("both brackets, mouth down", model, ['part="brackets"'], teal)],
        views={"from above": ((0, 0, 25), (120, -260, 220)), "the ramp": ((0, 0, 25), (60, 300, 120))},
        note="mouth on the bed, ramped corner, no flat roof")
    adapter = Scene("segment adapter as it prints", [
        scad_body("segment adapter, ball rim on the bed", HERE / "part-adapter.scad", [], teal)],
        views={"from above": ((0, 0, 40), (140, -170, 150))}, note="the ball's rim on the bed, its line upright; the sleeve leans 30 degrees")
    return write_viewer(HERE / "out" / "k2-rear-exhaust_3d.html", "k2-rear-exhaust, as mounted",
                        scenes=[current, vents, printing, adapter])


def hidden(body):
    body.hidden = True
    return body


def hinged(lid):
    lid.joint = VENT_HINGE
    return lid


def write_vent_hinge_concept():
    """out/k2-rear-exhaust_vent-hinge-concept_3d.html and out/vent-hinge-concept-*.png: a study of two captive hinges for
    the vent lid, drawn from concept-vent-hinge.scad on a plain stand-in of the outlet. Not the model and not a print.
    The cone hinge's tabs come first; each has a still of one hinge and one of its lips."""
    scad = HERE / "concept-vent-hinge.scad"
    sand, teal = "#d9c08a", "#7fd1c7"
    # the study's frame: x across, y from the front wall toward the panel-side wall, z up to the mouth
    lips_in, side_in = "the lips over the tail, one corner", "one hinge, through the side wall"
    cone_used = {"one hinge, from below": ((2.5, 13, 10.5), (20, 28, -6)), lips_in: ((7, 7, 14), (30, 34, 42)),
                 side_in: ((2, 14, 11), (-26, 18, 10)), "the whole lid, from the side": ((0, 20, 20), (-95, 24, 24)),
                 "down the mouth": ((29.6, 21, 14), (29.6, 30, 135)), "the seat, from below": ((29.6, 30, 13), (44, 12, -34)),
                 "a stop strip": ((2, 13, 24), (24, 2, 36))}
    cone_lid = {"one end, its cone": ((3, 32.8, 4), (-13, 21, 15)), "the edges under the lips and on the seat": ((29.6, 22, 3), (62, -22, 52))}
    cone_piece = {"a hinge, from the bed side": ((2, 30, 26), (19, 20, 10)), "the lips over a tail corner, from the bed side": ((6, 38, 22), (30, 14, -6)),
                  "up the mouth, from the bed side": ((29.6, 22, 24), (29.6, 18, -75)), "a stop strip, from the bed side": ((2, 31, 13), (22, 18, 2))}
    used = {"hinge, through the side wall": ((2, 13, 10.5), (-26, 17, 8.5)), "hinge, from below": ((2, 12, 10.5), (15, 5, 2)),
            "the stop": ((29.6, 4, 6), (50, 24, -4)), "down the mouth": ((29.6, 22, 13), (29.6, 12, 110))}
    lid_up = {"one end": ((3, 32.8, 3), (-12, 22, 13)), "from above": ((29.6, 22, 2), (60, -20, 50))}
    piece_up = {"a hinge, from the bed side": ((2, 32, 27), (17, 22, 12)), "a hinge, from above": ((2, 32.8, 28), (20, 22, 42)),
                "the stop's ledge, from the bed side": ((29.6, 41, 35), (44, 22, 22))}
    scenes, shots = [], []
    for hinge, pre in [("cone", ""), ("knife", "knife: ")]:
        h = [f'hinge="{hinge}"']
        piece = scad_body("outlet stand-in with the hinge's seats (study)", scad, [*h, 'part="bracket"'], teal)

        def lid(pose=0, slide=0, up=0):
            return scad_body("vent lid (study)", scad, [*h, 'part="lid"', f"pose={pose}", f"slide={slide}", f"lift={up}"], sand)

        flat = scad_body("vent lid, top face down (study)", scad, [*h, 'part="lid_print"'], sand)
        down = scad_body("outlet stand-in, mouth down (study)", scad, [*h, 'part="bracket_print"'], teal)
        if hinge == "cone":
            tabs = [("shut", [piece, lid()], cone_used, "the lid level: its long side's chamfered edge on the 45 degree seat round three walls, "
                     "a lip over the tail on the front wall (y 0) and on both side walls, the bosses under its cut-back edges"),
                    ("open at its stop", [piece, lid(65)], cone_used, "65 degrees: the lid's top against a strip on each side wall; "
                     "the counterweight's foot hangs below the cones' axis, so its weight still pulls it toward shut"),
                    ("half open", [piece, lid(30)], cone_used, "30 degrees: the tail drops away from its lips, the long side lifts off its seat"),
                    ("going in", [piece, lid(75, 6.57, 10)], cone_used, "tilted 75 degrees, tail down, sliding down its own slope: the tail passes "
                     "panel-side of the side lips, each cone drops down its way in, then the lid is laid back to 65 or less and slid 5.5 toward "
                     "the front wall, over the detent, to its home under the roof"),
                    ("lid as it prints", [flat], cone_lid, "top face on the bed; the cones, the bar and its six blind pilots up"),
                    ("bracket piece as it prints", [down], cone_piece, "mouth on the bed: the lips' flat faces up, the seat and the stop strips at 45 degrees or steeper; "
                     "each boss's top is the one flat face that prints over air")]
        else:
            tabs = [("shut", [piece, lid()], used, "the lid level, on its pivot; the front wall and its lip are at y 0"),
                    ("open at its stop", [piece, lid(45)], used, "45 degrees: the nub under the tail's tip on the front wall's ledge"),
                    ("going in", [piece, lid(40, 4, 3)], used, "tilted 40 degrees: each knife end drops onto the land panel-side of its cap, "
                     "then the lid slides 4 toward the front wall and the edge drops into the V"),
                    ("lid as it prints", [flat], lid_up, "top face on the bed, pivot, bar and nub up"),
                    ("bracket piece as it prints", [down], piece_up, "mouth on the bed: what lies over the pivot in use prints first")]
        for name, bodies, views, note in tabs:
            names = list(views)
            start = side_in if hinge == "cone" and name in ("open at its stop", "half open", "going in") else names[0]   # the bar hides the hinge from below
            scenes.append(Scene(pre + name, bodies, views=views, note=f"{hinge} hinge, a study on a plain stand-in: {note}", start=start))
            png = f"vent-hinge-concept-{pre.replace(': ', '-')}{name.replace(' ', '-')}"
            shots.append((scenes[-1], views[start], f"{png}.png"))
            if hinge == "cone":
                shots.append((scenes[-1], views[lips_in if lips_in in views else names[1]], f"{png}-lips.png"))
    for scene, view, png in shots:
        _scene_png(scene, view, HERE / "out" / png)
    return write_viewer(HERE / "out" / "k2-rear-exhaust_vent-hinge-concept_3d.html", "k2-rear-exhaust, vent hinge study", scenes=scenes)


def _scene_png(scene, view, png, size=(1200, 900)):
    """One still of a viewer tab from one of its camera views, on a dark ground: every body see-through, the stand-in more so."""
    import os

    os.environ.setdefault("PYVISTA_OFF_SCREEN", "true")
    import numpy as np
    import pyvista as pv

    p = pv.Plotter(off_screen=True, window_size=list(size))
    p.set_background("#1d1f21")
    for b in scene.bodies:
        faces = np.hstack([np.full((len(b.mesh.faces), 1), 3), b.mesh.faces]).ravel()
        mesh = pv.PolyData(np.asarray(b.mesh.vertices, dtype=float), faces)
        through = "stand-in" in b.name and len(scene.bodies) > 1
        p.add_mesh(mesh, color=b.color, opacity=0.4 if through else 0.8 if len(scene.bodies) > 1 else 1.0, smooth_shading=False, ambient=0.35, diffuse=0.7, specular=0.05)
        p.add_mesh(mesh.extract_feature_edges(feature_angle=30), color="#101214" if not through else "#bfeee8", line_width=1.5)
    target, eye = view
    p.camera.position, p.camera.focal_point, p.camera.up, p.camera.view_angle = eye, target, (0, 0, 1), 35
    p.camera.reset_clipping_range()
    p.add_text(scene.name, font_size=12, color="#f0f0f0")
    p.screenshot(str(png))
    p.close()

if __name__ == "__main__":
    main()
