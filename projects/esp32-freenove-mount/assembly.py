"""Assembled mount: board on the standoffs, two DIN clips screwed to the back. Writes out/assembly.png and out/assembly_exploded.png.

Usage: uv run python assembly.py   (reads out/esp32-freenove-mount_scad.stl, so build first)
The board is a stand-in slab (87 x 75 x 1.6, vendor drawing; thickness assumed), not a model of the module.
"""
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from din_mount_assembly import draw_assembly  # noqa: E402

if __name__ == "__main__":
    draw_assembly(HERE, board=(87, 75), head_r=3.0,
                  plan="board long side along the rail (X); clips span the short side (Y)")
