"""Assembled relay box for the rotatable view: box, lid turned over onto it, stand-in boards and receptacle.

Run by ``shop build``; writes out/workshop-relay-box_3d.html (generated, never committed).
"""
from pathlib import Path

from shop.viewer import STANDIN, scad_body, write_viewer

HERE = Path(__file__).parent
M = HERE / "model.scad"

write_viewer(HERE / "out" / "workshop-relay-box_3d.html", "workshop relay box: logic bay left, mains bay right, front toward you", [
    scad_body("box", M, ['part="box"'], "#b9a8e0"),
    scad_body("lid", M, ['part="lid_placed"'], "#7fb7a4", ghost=True),
    scad_body("stand-ins: ESP32 board, relay board, receptacle", M, ['part="standins"'], STANDIN),
])
