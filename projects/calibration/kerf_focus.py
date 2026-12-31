"""K40 kerf and focus test files: two DXFs and a picture of them.

The sheet to fill at the laser is K40-CARD.md.

    uv run python projects/calibration/kerf_focus.py
"""

from __future__ import annotations

import tempfile
from pathlib import Path

import ezdxf
from shop.scad import LIGHTBURN_LAYERS, finish_dxf

OUT = Path(__file__).parent / "out"

PIECES = 10
PIECE = 10.0  # square side, drawn
SLOTS = (2.5, 2.6, 2.7, 2.8, 2.9, 3.0, 3.1)  # drawn widths, slot 1 first
TOOTH = 6.0
COMB_H = 22.0
SLOT_DEPTH = 12.0
COMB_Y = PIECE + 8.0

MARKS = 15  # focus marks, numbered 0 to 14
MARK_PITCH = 10.0
MARK_LEN = 12.0

# Seven-segment digits, not DXF text: finish_dxf copies only lines and polylines.
# Segment -> end points in a unit cell (x 0..1, y 0..2).
SEGMENTS = {
    "a": ((0, 2), (1, 2)), "b": ((1, 2), (1, 1)), "c": ((1, 1), (1, 0)), "d": ((0, 0), (1, 0)),
    "e": ((0, 1), (0, 0)), "f": ((0, 2), (0, 1)), "g": ((0, 1), (1, 1)),
}
DIGITS = ("abcdef", "bc", "abged", "abgcd", "fgbc", "afgcd", "afgedc", "abc", "abcdefg", "abcdfg")


def number(n: int, cx: float, y: float, w: float = 2.0) -> list:
    """Line segments of ``n``, centred on ``cx``, its foot at ``y``; 2 x ``w`` tall."""
    text = str(n)
    x = cx - (len(text) * w + (len(text) - 1)) / 2
    lines = []
    for ch in text:
        for s in DIGITS[int(ch)]:
            lines.append(tuple((x + px * w, y + py * w) for px, py in SEGMENTS[s]))
        x += w + 1
    return lines


def kerf_geometry() -> dict[str, dict[str, list]]:
    """Per layer: ``lines`` (end point pairs) and ``loops`` (closed outlines). Inner cuts come first."""
    length = PIECES * PIECE
    cuts = [((i * PIECE, 0.0), (i * PIECE, PIECE)) for i in range(1, PIECES)]
    strip = [(0.0, 0.0), (length, 0.0), (length, PIECE), (0.0, PIECE)]

    top = COMB_Y + COMB_H
    comb = [(0.0, COMB_Y)]
    labels = []
    x = 0.0
    edge = []  # the toothed top edge, left to right
    for i, width in enumerate(SLOTS, 1):
        x += TOOTH
        edge += [(x, top), (x, top - SLOT_DEPTH), (x + width, top - SLOT_DEPTH), (x + width, top)]
        labels += number(i, x + width / 2, COMB_Y + 3)
        x += width
    x += TOOTH
    comb += [(x, COMB_Y), (x, top), *reversed(edge), (0.0, top)]
    return {"score": {"lines": labels, "loops": []}, "cut": {"lines": cuts, "loops": [strip, comb]}}


def focus_geometry() -> dict[str, dict[str, list]]:
    lines = []
    for i in range(MARKS):
        x = i * MARK_PITCH
        lines.append(((x, 6.0), (x, 6.0 + MARK_LEN)))
        lines += number(i, x, 0.0)
    return {"score": {"lines": lines, "loops": []}}


def write_dxf(geometry: dict, path: Path) -> Path:
    """Through ``finish_dxf``, so the layers are the ones every project's DXF carries."""
    with tempfile.TemporaryDirectory() as tmp:
        parts = {}
        for layer, g in geometry.items():
            doc = ezdxf.new("R2010")
            msp = doc.modelspace()
            for a, b in g["lines"]:
                msp.add_line(a, b)
            for loop in g["loops"]:
                msp.add_lwpolyline(loop, close=True)
            parts[layer] = Path(tmp) / f"{layer}.dxf"
            doc.saveas(parts[layer])
        return finish_dxf(parts, path)


def write_png(path: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fg, bg = "#e8e8e8", "#1e1f22"
    fig, axes = plt.subplots(2, 1, figsize=(11, 6.5), facecolor=bg, height_ratios=(2.6, 1))
    views = (
        (axes[0], kerf_geometry(), "k40_kerf.dxf: kerf strip (below) and slot comb (above)"),
        (axes[1], focus_geometry(), "k40_focus.dxf: focus marks; prop the right-hand end"),
    )
    for ax, geometry, title in views:
        for layer, g in geometry.items():
            color = "#%02x%02x%02x" % LIGHTBURN_LAYERS[layer]
            color = "#4da3ff" if layer == "score" else color  # pure blue is unreadable on dark
            for loop in g["loops"]:
                ax.plot(*zip(*loop, loop[0]), color=color, lw=1.2)
            for a, b in g["lines"]:
                ax.plot(*zip(a, b), color=color, lw=1.2)
        ax.set_title(f"{title}\nred = cut, blue = score", color=fg, fontsize=10)
        ax.set_aspect("equal")
        ax.set_facecolor(bg)
        ax.axis("off")
    fig.savefig(path, dpi=110, facecolor=bg, bbox_inches="tight")
    plt.close(fig)


def main(out: Path = OUT) -> None:
    out.mkdir(parents=True, exist_ok=True)
    write_dxf(kerf_geometry(), out / "k40_kerf.dxf")
    write_dxf(focus_geometry(), out / "k40_focus.dxf")
    write_png(out / "k40_kerf_focus.png")


if __name__ == "__main__":
    main()
