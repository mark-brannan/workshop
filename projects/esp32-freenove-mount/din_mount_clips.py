"""Where the two DIN clips sit on the three ESP32 breakout mounts, read from din_mount.scad for the views and the checks."""

import re
from pathlib import Path

HERE = Path(__file__).parent
CLIP_STL = HERE.parent / "din-rail-psu-mount" / "ref_din_clip_heat_insert.stl"
HOOK_OFFSET = 5  # the clip's hook sits this far past its first hole row


def clip_list(name: str) -> list[float]:
    found = re.search(rf"^{name}\s*=\s*\[([^\]]*)\]", (HERE / "din_mount.scad").read_text(), re.M)
    if not found:
        raise ValueError(f"din_mount.scad sets no list named {name}")
    return [float(v) for v in found.group(1).split(",")]


CLIP_XS = clip_list("clip_xs")
CLIP_YS = clip_list("clip_ys")
CLIP_RAIL_Y = CLIP_YS[0] + HOOK_OFFSET  # the clip's rail centre in its own model, x; it lands on y = 0 across the rail
