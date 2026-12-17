"""setup.sh names every tool the box lacks and exits non-zero; a full box exits 0."""
import os
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASICS = ("awk", "uname", "dirname", "sh")


def _box(tmp: Path, present: list[str], doctor: str) -> dict:
    """A PATH holding only coreutils basics plus stub tools; the real PATH can't leak in."""
    bin = tmp / "bin"
    bin.mkdir()
    for b in BASICS:
        (bin / b).symlink_to(shutil.which(b))
    for name in ["uv", *present]:
        (bin / name).write_text("#!/bin/sh\nexit 0\n")
        (bin / name).chmod(0o755)
    (bin / "shop").write_text("#!/bin/sh\nprintf '%s\\n' \"$DOCTOR\"\n")
    (bin / "shop").chmod(0o755)
    return {"PATH": str(bin), "HOME": str(tmp), "WORKSHOP_NO_INSTALL": "1", "DOCTOR": doctor}


FULL_CMDS = ["node", "ffmpeg", "montage", "docker", "orca-slicer", "openscad"]


def _run(env: dict) -> subprocess.CompletedProcess:
    return subprocess.run(["/bin/sh", str(ROOT / "setup.sh")], env=env, capture_output=True, text=True)


FULL = "OpenSCAD    yes  default modeller\nOrcaSlicer  yes  print\nSupportFins yes  fins"


def test_full_box_passes(tmp_path):
    r = _run(_box(tmp_path, FULL_CMDS, FULL))
    assert r.returncode == 0, r.stderr


def test_every_missing_tool_is_named(tmp_path):
    r = _run(_box(tmp_path, [], "OpenSCAD    -    default modeller\nOrcaSlicer  -    print\nSupportFins -    fins"))
    assert r.returncode == 1
    for name in ("node", "OpenSCAD", "OrcaSlicer", "SupportFins", "ffmpeg", "montage", "kicad-cli or docker"):
        assert name in r.stderr, (name, r.stderr)


def test_one_missing_tool_is_the_only_one_named(tmp_path):
    cmds = [c for c in FULL_CMDS if c != "orca-slicer"]
    r = _run(_box(tmp_path, cmds, FULL.replace("OrcaSlicer  yes", "OrcaSlicer  -  ")))
    assert r.returncode == 1
    assert "OrcaSlicer" in r.stderr and "OpenSCAD" not in r.stderr and "ffmpeg" not in r.stderr


def test_gui_only_orcaslicer_is_still_missing(tmp_path):
    """doctor counts the GUI app; slicing needs `orca-slicer` on PATH, so setup.sh names it."""
    cmds = [c for c in FULL_CMDS if c != "orca-slicer"]
    r = _run(_box(tmp_path, cmds, FULL))
    assert r.returncode == 1
    assert "OrcaSlicer" in r.stderr, r.stderr
