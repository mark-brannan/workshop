"""Side view (looking along -X) of the built mount, cut on the camera axis, with the 5.4 x 35 head drawn in the bore
and the nozzle estimate marked. Run after `shop build`: uv run python projects/k2-nozzle-cam-mount/side_view.py"""

import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh

HERE = Path(__file__).parent
TILT = math.atan(0.0775)                 # model.scad axis_tilt
U = np.array([math.cos(TILT), math.sin(TILT)])   # (y, z), pointing back
NOZZLE = np.array([-8.5, 8.41 + (-8.5 - 13) * 0.0775])   # pencil, README
HEAD_D, HEAD_LEN = 5.4, 35.0
LENS = 40.0                              # lens distance from the nozzle drawn here: the middle of 30..50
FRONT, LEN = 30.0, 40.0                  # tube front and length, along the axis from the nozzle


def at(s):
    return NOZZLE + s * U


def main():
    mesh = trimesh.load(HERE / "out" / "k2-nozzle-cam-mount_scad.stl")
    sec = mesh.section(plane_origin=[-0.04, 0, 0], plane_normal=[1, 0, 0])
    bg, fg, part, cam, mark = "#1e1e1e", "#e8e8e8", "#f0a030", "#5ab4ff", "#ff5a5a"
    fig, ax = plt.subplots(figsize=(14, 7), facecolor=bg)
    ax.set_facecolor(bg)
    for p in sec.discrete:
        ax.fill(p[:, 1], p[:, 2], color=part, alpha=0.35, lw=0)
        ax.plot(p[:, 1], p[:, 2], color=part, lw=1.2)
    n = np.array([-U[1], U[0]])
    a, b = at(LENS), at(LENS + HEAD_LEN)
    head = np.array([a + n * HEAD_D / 2, b + n * HEAD_D / 2, b - n * HEAD_D / 2, a - n * HEAD_D / 2])
    ax.fill(head[:, 0], head[:, 1], color=cam, alpha=0.6, lw=1.5, ec=cam)
    ax.text(*(at(LENS + HEAD_LEN / 2) + n * 7.5), "camera head 5.4 x 35", color=cam, ha="center", fontsize=11)
    ax.plot(*NOZZLE, marker="v", ms=14, color=mark)
    ax.text(NOZZLE[0], NOZZLE[1] - 4.5, "nozzle (estimate, pencil)", color=mark, ha="center", fontsize=11)
    ax.plot(*np.array([at(-2), at(FRONT + LEN + 6)]).T, color=fg, lw=0.6, ls=(0, (6, 4)))
    for s, label, dy in [(FRONT, "tube front 30", -8), (LENS, "lens 40 (drawn here)", -13), (FRONT + LEN, "tube end 70", -18)]:
        p = at(s)
        ax.annotate("", xy=p - n * (abs(dy) - 1.5), xytext=NOZZLE - n * (abs(dy) - 1.5),
                    arrowprops=dict(arrowstyle="<->", color=fg, lw=0.9))
        ax.plot(*np.array([p, p - n * abs(dy)]).T, color=fg, lw=0.6)
        ax.text(*(p - n * (abs(dy) + 2.2)), label, color=fg, ha="right", fontsize=10)
    ax.text(at(15)[0], at(15)[1] + 11, "author's cradle\n(open underneath)", color=part, ha="center", fontsize=10)
    ax.text(26.5, 30, "board plate", color=part, ha="center", rotation=90, fontsize=10)
    ax.set_aspect("equal")
    ax.set_xlim(-20, 70)
    ax.set_ylim(-18, 40)
    ax.tick_params(colors=fg)
    for sp in ax.spines.values():
        sp.set_color("#555555")
    ax.set_xlabel("Y, mm (nozzle toward -Y)", color=fg)
    ax.set_ylabel("Z, mm", color=fg)
    ax.set_title("k2-nozzle-cam-mount, no-Cartographer: cut at the camera axis, seen from +X; distances along the axis",
                 color=fg, fontsize=12)
    ax.grid(color="#333333", lw=0.5)
    out = HERE / "out" / "k2-nozzle-cam-mount_side.png"
    fig.savefig(out, dpi=110, facecolor=bg, bbox_inches="tight")
    print(out)


if __name__ == "__main__":
    main()
