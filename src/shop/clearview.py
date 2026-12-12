"""Is a surface as it was when clear? A free, deterministic look: one frame against a reference frame
of the same surface, from the same camera pose, under the same light. No model, no network.

Machine-agnostic: the caller owns the pose (a printer's bed height and chamber light, a router's fixed
camera) and the region that counts (``top``: the fraction of the frame above which nothing counts, so
a toolhead or gantry parked above the surface is ignored). Same frames in, same answer out.

Blind spot: an object close to the surface's own shade and texture (a black part on a black plate).
A caller that must catch those adds a second look; this one only ever says "matches" or "differs".
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

SIZE = (480, 270)  # compared at quarter scale: faster, and JPEG noise averages out
BLUR = 1.5
LEVEL = 30  # grey levels: clear-vs-clear peaked at 19 after a bed move away and back (K2, 2026-12-04)
MIN_BLOB = 3  # connected pixels at SIZE over LEVEL before a frame differs: ~3 mm of white part on the K2


@dataclass(frozen=True)
class Finding:
    differs: bool
    peak: float  # largest grey-level difference in the region, after brightness matching
    blob: int  # pixels in the largest connected patch over LEVEL
    where: tuple[int, int]  # that patch's centre, in the full frame's pixels (x, y)

    def line(self) -> str:
        if self.differs:
            return f"differs from the clear reference near x {self.where[0]}, y {self.where[1]} ({self.blob} px over {LEVEL}, peak {self.peak:.0f})"
        return f"matches the clear reference (peak {self.peak:.0f} of {LEVEL})"


def prep(path: str | Path) -> tuple[np.ndarray, tuple[int, int]]:
    im = Image.open(path).convert("L")
    full = im.size
    return np.asarray(im.resize(SIZE, Image.BILINEAR).filter(ImageFilter.GaussianBlur(BLUR)), dtype=np.float32), full


def largest_patch(mask: np.ndarray) -> tuple[int, tuple[float, float]]:
    """Pixels in the largest 4-connected patch of ``mask``, and its centre (row, col)."""
    seen = np.zeros_like(mask, dtype=bool)
    best, centre = 0, (0.0, 0.0)
    h, w = mask.shape
    for y0, x0 in zip(*np.nonzero(mask)):
        if seen[y0, x0]:
            continue
        q, cells = deque([(y0, x0)]), []
        seen[y0, x0] = True
        while q:
            y, x = q.popleft()
            cells.append((y, x))
            for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= yy < h and 0 <= xx < w and mask[yy, xx] and not seen[yy, xx]:
                    seen[yy, xx] = True
                    q.append((yy, xx))
        if len(cells) > best:
            best, centre = len(cells), tuple(np.mean(cells, axis=0))
    return best, centre


def compare(reference: str | Path, frame: str | Path, top: float = 0.0,
            ignore: tuple[tuple[int, int, int, int], ...] = ()) -> Finding:
    """``ignore``: boxes (x0, y0, x1, y1) in the full frame's pixels that move on their own, such as a fan."""
    ref, _ = prep(reference)
    new, full = prep(frame)
    d = np.abs(ref - new * (np.median(ref) + 1) / (np.median(new) + 1))  # a small exposure shift is not an object
    sx, sy = SIZE[0] / full[0], SIZE[1] / full[1]
    for x0, y0, x1, y1 in ignore:
        d[int(y0 * sy):int(y1 * sy) + 1, int(x0 * sx):int(x1 * sx) + 1] = 0
    row = min(int(top * SIZE[1]), SIZE[1] - 1)
    d = d[row:]
    blob, (cy, cx) = largest_patch(d > LEVEL)
    where = (int(cx * full[0] / SIZE[0]), int((cy + row) * full[1] / SIZE[1]))
    return Finding(blob >= MIN_BLOB, float(d.max()), blob, where)
