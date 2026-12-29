"""One printable page: five caliper readings on the K2 Plus's back panel and waste chute, with a blank for each one asked for.

``uv run python projects/k2-plus-mods/dimensions/caliper_sheet.py`` writes caliper-sheet.pdf and .png beside this file.
Every number drawn is pencil, from README.md here. Frame: seen from behind, origin at the middle grille's centre.
"""
from math import dist
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle

HERE = Path(__file__).parent
X0, X1, Y0, Y1 = 17.5, 63.5, 43.4, 85.4          # the hole, as three drawn-to-fit parts have it
PX0, PX1, PY0, PY1 = 17.3, 56.9, 52.2, 85.0      # the black rectangle in Creality's picture
SCREWS = [(15.0, 67.05), (66.0, 67.05)]          # 1503481; the shell's holes stand here
NOTCHES = 45.2                                   # the picture's two notches, apart
PITCH = 105.0                                    # one grille to the next, as the shell has it
FIELD = 80.0                                     # the perforated field, off the picture
MOUTH, SIDE, FRONT = 47.8, 39.8, 33.2            # 1413532's hopper: front to back, side to side, rim to floor at the front wall
INK, DIM, FAINT = "#111111", "#b3261e", "#8a8a8a"

ROWS = [  # name, where the jaws go, as drawn, the other number, what it changes
    ("1a", "Chute hole, inside, side to side", X1 - X0, f"picture {PX1 - PX0:.1f}", "wider: a rib of the shell\nstands in the hole"),
    ("1b", "Chute hole, inside, top to bottom", Y1 - Y0, f"picture {PY1 - PY0:.1f}", "the shell's cover: an edge to sand"),
    ("1c", "Middle grille's centre to the hole's\nbottom left corner", dist((0, 0), (X0, Y0)),
     f"picture {dist((0, 0), (PX0, PY0)):.1f}", "with 1a and 1d, where the hole is"),
    ("1d", "Middle grille's centre to the hole's\nbottom right corner", dist((0, 0), (X1, Y0)),
     f"picture {dist((0, 0), (PX1, PY0)):.1f}", "the same"),
    ("2", "Screw heads beside the hole: there?  yes / no\nLeft edge of one to left edge of the other",
     "50.95", f"picture: no heads,\nnotches {NOTCHES}", "the shell's holes take 50.4\nto 51.6; else a reprint"),
    ("3a", "Middle grille's holes, across the whole field", FIELD, "others draw 90", "nothing: the shell covers 90"),
    ("3b", "Middle grille's centre to the right one's", PITCH, "104.0; photo 102.0", "a part that screws to a grille"),
    ("4", "Steel sheet, thickness at the hole's edge", None, "none found", "a part that clips to the\nedge; none drawn"),
    ("5a", "Chute's mouth in the chamber, front to back", MOUTH, "none found", "a part that hangs in the\nchute; none drawn"),
    ("5b", "Chute's mouth, side to side", SIDE, "none found", "the same"),
    ("5c", "Rim straight down to the floor, at the front wall", FRONT, "none found", "the same"),
]


def arrow(ax, a, b, label, at, ha="center"):
    ax.annotate("", b, a, arrowprops=dict(arrowstyle="<->", color=DIM, lw=1.3, shrinkA=0, shrinkB=0))
    ax.text(*at, label, color=DIM, fontsize=11, weight="bold", ha=ha, va="center",
            bbox=dict(fc="white", ec="none", pad=1.2))


def bare(ax, title):
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, fontsize=10, loc="left", color=INK)


def back(ax):
    for x in (0, PITCH):
        ax.add_patch(Circle((x, 0), FIELD / 2, fc="#f1f1f1", ec=INK, lw=1.2))
        ax.add_patch(Circle((x, 0), 1.3, fc="white", ec=INK, lw=1))
    ax.add_patch(Rectangle((X0, Y0), X1 - X0, Y1 - Y0, fc="#dddddd", ec=INK, lw=1.6))
    ax.add_patch(Rectangle((PX0, PY0), PX1 - PX0, PY1 - PY0, fill=False, ec=FAINT, lw=1, ls="--"))
    for x, y in SCREWS:
        ax.add_patch(Circle((x, y), 2.75, fc="white", ec=INK, lw=1.2))
    arrow(ax, (X0, 77), (X1, 77), "1a", (40.5, 77))
    arrow(ax, (54, Y0), (54, Y1), "1b", (54, 60))
    arrow(ax, (0, 0), (X0, Y0), "1c", (6.5, 26))
    arrow(ax, (0, 0), (X1, Y0), "1d", (34, 23.2))
    left = [x - 2.75 for x, _ in SCREWS]
    for x in left:
        ax.plot([x, x], [67, 97], color=DIM, lw=0.7)
    arrow(ax, (left[0], 95), (left[1], 95), "2", (37.8, 95))
    arrow(ax, (-FIELD / 2, -8), (FIELD / 2, -8), "3a", (-14, -8))
    for x in (0, PITCH):
        ax.plot([x, x], [0, -50], color=DIM, lw=0.7)
    arrow(ax, (0, -48), (PITCH, -48), "3b", (52.5, -48))
    ax.annotate("4: the sheet's\nedge, anywhere\nround the hole", (X1, 52), (80, 62), fontsize=9, color=DIM, va="center",
                arrowprops=dict(arrowstyle="->", color=DIM, lw=1.1))
    ax.text(-42, 74, "Dashed: the smaller\nhole in Creality's\npicture", fontsize=8.5, color="#555555", va="center")
    ax.set(xlim=(-44, 147), ylim=(-53, 101))
    bare(ax, "From behind the printer: middle and right grilles, chute hole between them")


def mouth(ax):
    ax.add_patch(Rectangle((-2.6, -2.6), SIDE + 5.2, MOUTH + 5.2, fc="#cccccc", ec=INK, lw=1.2))
    ax.add_patch(Rectangle((0, 0), SIDE, MOUTH, fc="white", ec=INK, lw=1.2))
    arrow(ax, (28, 0), (28, MOUTH), "5a", (28, 34))
    arrow(ax, (0, 15), (SIDE, 15), "5b", (12, 15))
    ax.text(SIDE / 2, MOUTH + 4.5, "back of the printer", ha="center", va="bottom", fontsize=8.5)
    ax.text(SIDE / 2, -4.5, "door side", ha="center", va="top", fontsize=8.5)
    ax.set(xlim=(-6, SIDE + 6), ylim=(-11, MOUTH + 12))
    bare(ax, "In the chamber, looking down")


def side(ax):
    drop = MOUTH * 0.566                         # 29.5 degrees
    ax.plot([0, 0, MOUTH], [0, -FRONT, -FRONT - drop], color=INK, lw=3)
    ax.plot([MOUTH, MOUTH], [0, -25], color=INK, lw=3)
    arrow(ax, (3, 0), (3, -FRONT - 1.7), "5c", (3, -15))
    ax.text(0, 3, "door side", fontsize=8.5, ha="center")
    ax.text(MOUTH, 3, "back", fontsize=8.5, ha="center")
    ax.set(xlim=(-10, MOUTH + 8), ylim=(-FRONT - drop - 4, 10))
    bare(ax, "The same, cut from the side")


def table(ax):
    ax.axis("off")
    ax.set(xlim=(0, 100), ylim=(0, 1))
    cols = [0, 4.5, 40, 47, 63, 77]            # name, where, drawn, other, blank, changes
    heads = ["", "Put the jaws", "Drawn", "Other number", "Reading", "What it changes"]
    step = 1 / (len(ROWS) + 1)
    for x, h in zip(cols, heads):
        ax.text(x, 1 - step / 2, h, fontsize=8.5, weight="bold", va="center")
    for i, (name, where, drawn, other, changes) in enumerate(ROWS, 1):
        y = 1 - (i + 0.5) * step
        ax.plot([0, 100], [y + step / 2] * 2, color="#bbbbbb", lw=0.6)
        ax.text(cols[0], y, name, fontsize=10, weight="bold", color=DIM, va="center")
        ax.text(cols[1], y, where, fontsize=8, va="center")
        ax.text(cols[2], y, "?" if drawn is None else drawn if isinstance(drawn, str) else f"{drawn:.1f}", fontsize=9, va="center")
        ax.text(cols[3], y, other, fontsize=7.5, va="center", color="#444444")
        if name[0] in "12":                  # asked for only if the shell does not fit
            ax.plot([cols[4], cols[4] + 10], [y - step * 0.3] * 2, color=INK, lw=0.9)
        else:
            ax.text(cols[4], y, "not needed yet", fontsize=7.5, style="italic", va="center", color="#444444")
        ax.text(cols[5], y, changes, fontsize=6.6, va="center", color="#444444")


def main():
    fig = plt.figure(figsize=(8.5, 11), facecolor="white")
    fig.text(0.06, 0.965, "K2 Plus back panel and chute: five readings", fontsize=16, weight="bold")
    fig.text(0.94, 0.967, "Date: ____________", fontsize=9.5, ha="right")
    fig.text(0.06, 0.917, "Before any calipers: old chute cover off, hold the printed exhaust shell to the panel. If both chute screws\n"
                          "start and no rib stands in the hole, it fits as printed: skip 1 and 2. Nothing drawn today needs 3, 4 or 5.", fontsize=9.5, linespacing=1.5)
    back(fig.add_axes([0.05, 0.545, 0.90, 0.335]))
    mouth(fig.add_axes([0.10, 0.375, 0.34, 0.15]))
    side(fig.add_axes([0.54, 0.375, 0.38, 0.15]))
    table(fig.add_axes([0.05, 0.045, 0.91, 0.315]))
    fig.text(0.06, 0.02, "Millimetres. Every number printed here is pencil. A grille's centre is the small hole in the middle of its "
                         "pattern. Not to scale.", fontsize=7.5, color="#444444")
    for ext in ("pdf", "png"):
        fig.savefig(HERE / f"caliper-sheet.{ext}", dpi=130, metadata={"CreationDate": None} if ext == "pdf" else None)


if __name__ == "__main__":
    main()
