"""Colour renders of the BME688 box, and the clash check.

Usage: uv run python assembly.py   (writes out/assembly*.png; one openscad run per component)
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
    "pod": ("#e0a030", 0.55, 0),
    "screws_boss": ("#222222", 1, 30),
    "board": ("#7a1fa2", 1, 14),
    "pigtail": ("#d03030", 1, 14),
    "sp13": ("#c0c0c8", 1, 0),
    "lid": ("#9aa4ad", 0.12, 45),
    "vent": ("#f0f0f0", 1, 45),
}


def main() -> int:
    pv.OFF_SCREEN = True
    with tempfile.TemporaryDirectory() as d:
        meshes = build(HERE / "assembly.scad", [*PARTS, "clash"], Path(d))
    vol, where = clash_volume(meshes)
    print(f"overlap between components {vol:.2f} mm3 {where}")
    inside = [n for n in PARTS if n not in ("lid", "vent")]
    shot(OUT / "assembly.png", PARTS, meshes, [
        ("lid off, from the connector side", inside, False, "iso"),
        ("top, lid off", inside, False, "xy"),
        ("through the connector wall, lid on", list(PARTS), False, "xz"),
        ("exploded", list(PARTS), True, "iso"),
    ])
    sheet(OUT / "assembly_views.png", PARTS, meshes, list(PARTS), size=500)
    return int(vol > 0)


if __name__ == "__main__":
    sys.exit(main())
