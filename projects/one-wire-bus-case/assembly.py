"""The case as used, for the rotatable view: tray, lid on, the built board and its seven cables.

Run by ``shop build``; writes out/one-wire-bus-case_3d.html (generated, never committed).
"""
from pathlib import Path

import pyvista as pv
from shop.viewer import STANDIN, Scene, scad_body, write_viewer

HERE = Path(__file__).parent
M = HERE / "model.scad"

BASE = scad_body("base", M, ['part="base"'], "#b9a8e0")
LID = scad_body("lid", M, ['part="lid_placed"'], "#7fb7a4")
BOARD = scad_body("stand-in: board and screw blocks", M, ['part="board"'], "#2f8f55")
CABLES = scad_body("stand-in: cables", M, ['part="cables"'], STANDIN)
write_viewer(HERE / "out" / "one-wire-bus-case_3d.html", "one-wire bus case: MASTER is the side with one cable",
             [BASE, LID, BOARD, CABLES])

# out/one-wire-bus-case_assembled.png: lid off, and lid lifted
p = pv.Plotter(off_screen=True, shape=(1, 2), window_size=(1900, 950))
for j, (eye, at) in enumerate((((-85, -95, 110), (0, 0, 4)), ((-95, -110, 5), (0, 0, 20)))):
    p.subplot(0, j)
    p.set_background("#15181d")
    for b, c in ((BASE, "#b9a8e0"), (BOARD, "#2f8f55"), (CABLES, "#d8a24a")):
        p.add_mesh(pv.wrap(b.mesh), color=c)
    if j:
        p.add_mesh(pv.wrap(LID.mesh).translate((0, 0, 24)), color="#7fb7a4")
    p.camera_position = [eye, at, (0, 0, 1)]
p.screenshot(HERE / "out" / "one-wire-bus-case_assembled.png")

GB = scad_body("gauge-base", M, ['part="gauge_base"'], "#b9a8e0")
write_viewer(HERE / "out" / "one-wire-bus-case_gauge_3d.html", "one-wire bus case: fit gauge", scenes=[
    Scene("as it fits", [GB, scad_body("gauge-lid", M, ['part="gauge_lid_placed"'], "#7fb7a4")]),
    Scene("as it prints", [scad_body("gauge plate", HERE / "part-gauge.scad", [], "#b9a8e0")]),
])
