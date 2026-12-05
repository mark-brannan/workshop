"""The picture of the base and module as fitted, redrawn by `shop build` from the fresh meshes.

out/k2-nozzle-cam-mount_base-module_assembled.png: the module on the base, from two sides, with the camera head
(5.4 x 35, lens at 40 mm), the nozzle estimate (red) and the lens's 30 and 50 mm marks on the sight line.
"""

import sys
from pathlib import Path

import numpy as np
import pyvista as pv
from shop.scad import split_bodies

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from test_base_module import FACE, MODULE_AT, NOZZLE, R, U  # noqa: E402  (one copy of the placement)

LENS_DRAWN = 40.0
HEAD_D, HEAD_LEN = 5.4, 35.0
BG = "#1e1e1e"


def main():
    module, base = split_bodies(HERE / "out" / "k2-nozzle-cam-mount_base-module.stl")
    m = np.eye(4)
    m[:3, :3] = R
    m[:3, 3] = FACE - R @ MODULE_AT
    module.apply_transform(m)
    head = pv.Cylinder(center=NOZZLE + (LENS_DRAWN + HEAD_LEN / 2) * U, direction=U, radius=HEAD_D / 2, height=HEAD_LEN)
    marks = {s: NOZZLE + s * U for s in (30, 50)}
    shots = [("side on to the sight line, from the front-left", (-0.62, -0.72, 0.3)), ("from the nozzle's side, below", (0.35, -1.0, -0.35))]
    p = pv.Plotter(off_screen=True, shape=(1, 2), window_size=(1800, 900))
    for i, (label, v) in enumerate(shots):
        p.subplot(0, i)
        p.set_background(BG)
        p.add_mesh(pv.wrap(base), color="#d98c2b", smooth_shading=False)
        p.add_mesh(pv.wrap(module), color="#4f9fd8")
        p.add_mesh(head, color="#c8c8c8", opacity=0.85)
        p.add_mesh(pv.Sphere(radius=1.4, center=NOZZLE), color="#ff4040")
        p.add_mesh(pv.Line(NOZZLE, NOZZLE + 75 * U), color="#ffffff", line_width=1)
        for s, q in marks.items():
            p.add_mesh(pv.Disc(center=q, inner=0, outer=4.2, normal=U, c_res=48), color="#7CFC00", opacity=0.7)
        p.add_point_labels(np.array([NOZZLE, *marks.values()]), ["nozzle (estimate)", "lens 30 mm", "lens 50 mm"],
                           font_size=14, text_color="white", shape_opacity=0.0, point_size=1, always_visible=True)
        p.add_text(f"(b) base + camera module, assembled; {label}", font_size=11, color="white")
        c = (NOZZLE + FACE) / 2 + np.array([0, 0, 4])
        p.camera_position = [tuple(c + np.array(v) * 135), tuple(c), (0, 0, 1)]
    out = HERE / "out" / "k2-nozzle-cam-mount_base-module_assembled.png"
    p.screenshot(out)
    print(f"   png          {out}")


if __name__ == "__main__":
    main()
