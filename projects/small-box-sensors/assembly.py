"""Colour renders of both builds in the box, and the clash check.

Usage: uv run python assembly.py   (writes out/assembly-<variant>*.png; one openscad run per component)
"""
import sys
import tempfile
from pathlib import Path

import pyvista as pv

from shop.components import build, clash_volume, sheet, shot

HERE = Path(__file__).parent
OUT = HERE / "out"

# component: (colour, opacity, exploded dz). Order is assembly order.
PARTS = {
    "box": ("#6b7680", 0.22, -30),
    "screws_stack": ("#222222", 1, -8),
    "carrier": ("#e0a030", 1, 0),
    "screws_boss": ("#222222", 1, 30),
    "board_lo": ("#7a1fa2", 1, 10),
    "spacer": ("#e8c070", 1, 20),
    "board_hi": ("#1f5fbf", 1, 30),
    "qwiic": ("#d03030", 1, 30),
    "sp13": ("#c0c0c8", 1, 0),
    "vent": ("#f0f0f0", 1, 0),
    "lid": ("#9aa4ad", 0.12, 55),
}


def main() -> int:
    pv.OFF_SCREEN = True
    rc = 0
    for variant in ("env", "imu"):
        with tempfile.TemporaryDirectory() as d:
            names = [n for n in (*PARTS, "clash") if n != "vent" or variant == "env"]
            meshes = build(HERE / "assembly.scad", names, Path(d), f'variant="{variant}"')
        vol, where = clash_volume(meshes)
        print(f"{variant}: overlap between components {vol:.2f} mm3 {where}")
        rc |= vol > 0
        inside = [n for n in PARTS if n != "lid"]
        shot(OUT / f"assembly-{variant}.png", PARTS, meshes, [
            ("lid off, from the connector side", inside, False, "iso"),
            ("top, lid off", inside, False, "xy"),
            ("through the connector wall", list(PARTS), False, "xz"),
            ("exploded", list(PARTS), True, "iso"),
        ])
        sheet(OUT / f"assembly-{variant}_views.png", PARTS, meshes, list(PARTS), size=500)
    return rc


if __name__ == "__main__":
    sys.exit(main())
