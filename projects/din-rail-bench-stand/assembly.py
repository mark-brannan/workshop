"""The stand with a mains inlet on its left end: the rotatable view and the README's pictures.

Run by ``shop build``; writes out/din-rail-bench-stand_3d.html (generated, never committed) and
out/din-rail-bench-stand_inlet_<name>.png. Front of the desk is +X.
"""
from pathlib import Path

import pyvista as pv
import trimesh
from shop.viewer import STANDIN, Body, Scene, scad_body, write_viewer

HERE = Path(__file__).parent
M = HERE / "model.scad"


def body(name, show, color):
    return scad_body(name, M, [f'show="{show}"'], color)


box = body("inlet bracket", "inlet-bracket", "#8fb3e0")
lid = body("lid", "lid", "#7fb7a4")
lid_off = body("lid, drawn off", "lid-off", "#7fb7a4")
inlet = body("stand-in: C14 inlet, fuse", "inlet", STANDIN)
switch = body("stand-in: its switch", "switch", "#d98c8c")
gland = body("stand-in: cord gland", "gland", "#c9c97a")
cord = body("stand-in: mains cord to the back rail", "cord", "#50555c")
other = body("end bracket, unchanged", "bracket", "#b9a8e0")
rails = body("rails", "rails", "#c0c4c8")
ac = body("back rail's modules, 55 deep", "ac-modules", "#d98c8c")
front = body("front modules", "modules", "#e0b37a")
plate = trimesh.load(HERE / "out" / "din-rail-bench-stand_inlet.stl", force="mesh")

AT = (30, -145, 48)       # the middle of the box
STAND = (65, -20, 75)
NEAR = {
    "from behind": (AT, (-230, -260, 150)),
    "outer end, the lid": (AT, (60, -430, 120)),
    "from inside, the cord gland": (AT, (190, 90, 150)),
    "from the front": (AT, (330, -250, 170)),
}
write_viewer(HERE / "out" / "din-rail-bench-stand_3d.html", "DIN-rail bench stand, mains inlet on the left end", scenes=[
    Scene("stand", [box, lid, inlet, switch, gland, cord, other, rails, ac, front],
          {"from behind": (STAND, (-430, -330, 250)), "from the front": (STAND, (520, -390, 290)),
           **{f"box: {k}": v for k, v in NEAR.items()}}, start="from behind"),
    Scene("box, lid off", [box, lid_off, inlet, switch, gland, cord, rails], NEAR, start="outer end, the lid"),
    Scene("as printed", [Body("inlet bracket and lid", plate, "#8fb3e0")]),
])

pv.OFF_SCREEN = True


def picture(name, bodies, views, glass=()):
    """One PNG, a panel for each (label, target, eye); the bodies in ``glass`` are see-through."""
    p = pv.Plotter(off_screen=True, shape=(1, len(views)), window_size=(800 * len(views), 700), border=False)
    for i, (label, target, eye) in enumerate(views):
        p.subplot(0, i)
        p.set_background("#1e1e1e")
        p.add_text(label, font_size=11, color="#e8e8e8")
        for b in bodies:
            see = any(b is g for g in glass)
            m = pv.wrap(b.mesh)
            p.add_mesh(m, color=b.color, opacity=0.22 if see else 1.0, smooth_shading=False, ambient=0.25)
            if not see:
                p.add_mesh(m.extract_feature_edges(30), color="#101010", line_width=1.5)
        p.camera_position = [eye, target, (0, 0, 1)]
    out = HERE / "out" / f"din-rail-bench-stand_inlet_{name}.png"
    p.screenshot(str(out))
    p.close()
    print(out)


picture("stand", [box, lid, inlet, switch, gland, cord, other, rails, ac, front],
        [("from behind", STAND, (-430, -330, 250)), ("from the front", STAND, (520, -390, 290))], glass=(ac, front))
picture("box", [box, lid, inlet, switch, gland, cord, rails, ac],
        [("from behind", AT, (-190, -330, 130)), ("from inside: the cord gland, over the back rail", AT, (150, 130, 150))], glass=(ac,))
picture("open", [box, lid_off, inlet, switch, gland, rails],
        [("lid off, from the outer end and above", (40, -165, 50), (-90, -430, 210)),
         ("lid off, from the outer end and the front", (40, -165, 50), (260, -400, 190))])
picture("inside", [box, inlet, switch, gland, rails],
        [("inside the box, square on from the outer end", (42, -145, 48), (42, -400, 48))])
