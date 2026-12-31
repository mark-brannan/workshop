"""Assembled mount: board on the standoffs, two DIN clips screwed to the back. Writes out/assembly.png and out/assembly_exploded.png.

Usage: uv run python assembly.py   (reads out/esp32-mrd066a-mount_scad.stl, so build first)
The board is a stand-in slab (63 x 77 x 1.6, owner's calipers; thickness assumed), not a model of the module.
"""
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "esp32-freenove-mount"))
from din_mount_assembly import draw_assembly  # noqa: E402

if __name__ == "__main__":
    draw_assembly(HERE, board=(63, 77), head_r=2.0,
                  plan="board short side along the rail (X); long side and clips across it (Y)")
