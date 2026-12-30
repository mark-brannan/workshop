"""One printable page for the four tuning jobs: what to look at in each, and a blank for what it read.

``uv run python projects/calibration/reading_sheet.py`` writes out/reading_sheet.pdf and .png.
The plan views are drawn from the g-code itself; the close-ups are sketches.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.patches import Circle, Rectangle

sys.path.insert(0, str(Path(__file__).parent))

import flow_ratio  # noqa: E402
import tuning  # noqa: E402

INK, RED, GREY = "#111111", "#b3261e", "#555555"
MOVE = re.compile(r"^G1 X([-\d.]+) Y([-\d.]+)(?: E([-\d.]+))? F")


def lines_of(gcode: str) -> list:
    """Printed segments after the purge line, seen from above."""
    out, at = [], None
    for ln in gcode.split(";LAYER_CHANGE", 1)[1].splitlines():
        if m := MOVE.match(ln):
            to = (float(m[1]), float(m[2]))
            if m[3] and at:
                out.append((at, to))
            at = to
    return out


def plan(ax, gcode: str, lw: float, labels: list[tuple[float, float, str]], size: float = 6):
    segs = lines_of(gcode)
    ax.add_collection(LineCollection(segs, colors="#9a9a9a", linewidths=lw))
    for x, y, t in labels:
        ax.text(x, y, t, fontsize=size, weight="bold", ha="center", va="center")
    xs, ys = [p[0] for s in segs for p in s], [p[1] for s in segs for p in s]
    ax.set(xlim=(min(xs) - 4, max(xs) + 4), ylim=(min(ys) - 4, max(ys) + 4))
    ax.set_aspect("equal")
    ax.axis("off")


def corners(ax):
    """Three sketched corners: advance too low, right, too high."""
    for i, (name, bulge, lw) in enumerate([("too low:\nblob on tip", 2.2, 5), ("right:\nsharp, even", 0, 5),
                                           ("too high:\ngap at tip", -1, 5)]):
        x = i * 15
        if bulge < 0:
            ax.plot([x, x + 6.3], [0, 6.3], color=INK, lw=lw, solid_capstyle="butt")
            ax.plot([x, x + 6.3], [16, 9.7], color=INK, lw=lw, solid_capstyle="butt")
            ax.plot([x + 6.3, x + 8, x + 6.3], [6.3, 8, 9.7], color=INK, lw=1.2)
        else:
            ax.plot([x, x + 8, x], [0, 8, 16], color=INK, lw=lw, solid_joinstyle="miter")
        if bulge > 0:
            ax.add_patch(Circle((x + 8, 8), bulge, color=INK))
        ax.text(x + 4, -2, name, ha="center", va="top", fontsize=7.5, color=RED if i == 1 else GREY)
    ax.set(xlim=(-3, 42), ylim=(-10, 18))
    ax.set_aspect("equal")
    ax.axis("off")


def surfaces(ax, names: list[str]):
    """Three sketched tops seen edge-on: lines apart, just touching, piled up."""
    for i, (name, w, h) in enumerate(zip(names, (0.8, 1.02, 1.02), (0.8, 0.8, 0.8))):
        x = i * 7
        for k in range(5):
            ax.add_patch(Rectangle((x + k * 1.0 + (1 - w) / 2, 0), w, h, fc=INK, ec="none"))
            if i == 2:
                ax.add_patch(Circle((x + k * 1.0 + 1, h), 0.22, fc=INK, ec="none"))
        ax.text(x + 2.5, -0.5, name, ha="center", va="top", fontsize=7.5, color=RED if i == 1 else GREY)
    ax.set(xlim=(-1, 20.5), ylim=(-3.2, 1.6))
    ax.set_aspect("equal")
    ax.axis("off")


def block(fig, top: float, n: int, title: str, text: str, blank: str):
    fig.add_artist(plt.Line2D([0.06, 0.94], [top, top], color="#bbbbbb", lw=0.8))
    fig.text(0.06, top - 0.022, f"{n}. {title}", fontsize=12.5, weight="bold")
    fig.text(0.06, top - 0.034, text, fontsize=8.7, va="top", linespacing=1.5)
    fig.text(0.06, top - 0.187, blank, fontsize=10, color=RED, va="top")


def main():
    fa, pa, fr = tuning.FirstLayer(), tuning.PA(), flow_ratio.PRESETS["ASA"]
    fig = plt.figure(figsize=(8.5, 11), facecolor="white")
    fig.text(0.06, 0.962, "K2 Plus tuning: what did each test read?", fontsize=16, weight="bold")
    fig.text(0.94, 0.964, "Date: ____________", fontsize=9.5, ha="right")
    fig.text(0.06, 0.940, "ASA from the spool, 0.4 nozzle, epoxy plate, vents closed.  Filament: ______________________",
             fontsize=9.5)

    block(fig, 0.925, 1, "Shaper: does the printer shake where it did?",
          "input_shaper.gcode. No plastic, bed empty. With auto-levelling on,\nthe bed first heats to 50 and is probed, about 10 minutes. Then\nit hums from low to high, side to side, then front to back.\n"
          "Nothing to look at: an agent reads the two files it leaves.\nIn use now (saved 30 Nov): X 41.2 Hz ei, Y 44.2 Hz mzv.\n"
          "A new reading near those means no change.",
          "Read:  X ________ Hz  type ______     Y ________ Hz  type ______")
    ax = fig.add_axes([0.60, 0.755, 0.33, 0.13])
    ax.axvspan(20, 120, color="#f1f1f1")
    for f, s, c in ((41.2, "X in use: 41.2", INK), (44.2, "Y in use: 44.2", RED)):
        ax.axvline(f, color=c, lw=1.6)
        ax.text(48, 0.78 if c == INK else 0.58, s, color=c, fontsize=8.5)
    ax.set(xlim=(20, 120), ylim=(0, 1), yticks=[])
    ax.tick_params(labelsize=7.5)
    ax.set_xlabel("sweep, Hz", fontsize=8)

    block(fig, 0.700, 2, "First layer: is it even across the bed?",
          "first_layer_ASA.gcode. Nine 40 mm squares,\none layer. Patch 1 is front left,\n3 front right, 9 rear right.\n"
          "Look before peeling, then caliper each\nat its middle. Drawn thickness: 0.20 mm.",
          "Read, mm:  1 ____  2 ____  3 ____  4 ____  5 ____  6 ____  7 ____  8 ____  9 ____")
    plan(fig.add_axes([0.42, 0.535, 0.20, 0.135]), tuning.first_layer(fa), 0.12,
         [(x + 20, y + 20, str(i)) for i, (x, y) in enumerate(tuning.patches(fa), 1)], 8)
    surfaces(fig.add_axes([0.63, 0.545, 0.31, 0.12]), ["nozzle too high:\nlines apart", "right:\nclosed, smooth",
                                                       "too low:\nridges, scraped"])

    block(fig, 0.475, 3, "Pressure advance: which corner is sharpest?",
          f"pressure_advance_ASA.gcode. {len(pa.values)} arrows; the\nnumber under each is its value\nx1000 (40 = 0.040).\n"
          "Look at the tips. Between two that\nlook alike, take the lower.\n"
          "In use now: 0.038, the printer's own.",
          "Read:  sharpest tip, number ______     also good ______ to ______")
    plan(fig.add_axes([0.40, 0.310, 0.29, 0.125]), tuning.pressure_advance(pa), 0.4,
         [(pa.front[0] + 6.5 + i * pa.pitch, pa.front[1] + 5, f"{a * 1000:.0f}") for i, a in enumerate(pa.values)])
    corners(fig.add_axes([0.70, 0.305, 0.24, 0.135]))

    block(fig, 0.250, 4, "Flow: which tile has the smoothest top?",
          f"flow_ratio_ASA.gcode. {len(fr.ratios)} tiles; the number on each tab is\nits flow x100 "
          f"({fr.ratios[0] * 100:.0f} to {fr.ratios[-1] * 100:.0f}). Run a\nfingernail across the top.\n"
          "In use now: 0.95.  Run it after 3 is read.",
          "Read:  smoothest tile, number ______     also good ______ to ______")
    plan(fig.add_axes([0.45, 0.095, 0.20, 0.115]), flow_ratio.build(fr), 0.12,
         [(x + 11, y + 11, f"{q * 100:.0f}") for (x, y), q in zip(flow_ratio.tile_origins(fr), fr.ratios)])
    surfaces(fig.add_axes([0.655, 0.095, 0.29, 0.12]), ["too little:\ngaps", "right:\nclosed, smooth", "too much:\nridges"])

    fig.text(0.06, 0.022, "No job saves a setting on the printer. If job 3 is cancelled, its last advance value stays "
             "until\nSET_PRESSURE_ADVANCE ADVANCE=0.038 or a restart. The close-ups are sketches.",
             fontsize=7.5, color=GREY, linespacing=1.5)
    for ext in ("pdf", "png"):
        fig.savefig(tuning.OUT / f"reading_sheet.{ext}", dpi=130, metadata={"CreationDate": None} if ext == "pdf" else None)


if __name__ == "__main__":
    main()
