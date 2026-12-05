"""Is the bed clear? One cheap model's look at one camera frame (``shop bed-clear``).

    shop bed-clear                 grab a frame from the printer's camera now, any time, job or none, and look at it
    shop bed-clear <frame.jpg>     look at a frame from any source

Prints CLEAR, NOT CLEAR: what and where, or UNSURE: why, with the look's cost; then the frame's path
and the camera's live view, for the user to see before anyone asks them anything.
Exit 0 only on CLEAR; 1 on NOT CLEAR; 2 on UNSURE, no frame or no answer. Anything the model says that is
not a plain CLEAR counts as not clear, so a caller that gates a move on exit 0 fails closed.

The parts stand alone so a caller composes them: ``look`` asks a model one question about one
image, ``verdict`` reads its line, ``check`` is the two together for a bed. Where the frame comes
from is the caller's business: ``shop watch frame``, a phone photo, a live view.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path

MODEL = "haiku"
CAMERA = "http://192.168.0.190:4408/camera.html"  # the live view; a browser shows it, a headless one comes back blank
FRAMES = Path.home() / ".local/state/print-watch/bed"
CLEAR, NOT_CLEAR, UNSURE = "CLEAR", "NOT CLEAR", "UNSURE"
EXIT = {CLEAR: 0, NOT_CLEAR: 1, UNSURE: 2}
ASK = ("a camera frame of a 3D printer's build plate, taken before the bed or nozzle moves. "
       "Is there anything on the plate that a nozzle could hit: a printed part, loose filament, spaghetti, a tool? "
       "Ignore the plate's own markings and scratches. Reply with one line only: CLEAR, or NOT CLEAR: what and where, "
       "or UNSURE: why.")


@dataclass(frozen=True)
class Verdict:
    state: str  # CLEAR, NOT CLEAR or UNSURE
    reason: str = ""
    cost: float = 0.0  # dollars the look cost

    @property
    def clear(self) -> bool:
        return self.state == CLEAR

    def line(self) -> str:
        return self.state + (f": {self.reason}" if self.reason else "")


def look(path: str | Path, ask: str, model: str = MODEL, timeout: float = 180) -> tuple[str, float]:
    """A cheap model's one-line answer about one image, and what the call cost in dollars. ("", 0.0) when it gave none."""
    p = Path(path).resolve()
    try:
        # Run from an empty folder: the image's own folder could hold project settings, and those can run commands.
        with tempfile.TemporaryDirectory(prefix="shop-look-") as empty:
            r = subprocess.run(["claude", "-p", "--model", model, "--tools", "Read", "--allowedTools", "Read", "--setting-sources", "project",
                                "--strict-mcp-config", "--output-format", "json", f"Read the image {p}: {ask}"],
                               capture_output=True, text=True, timeout=timeout, cwd=empty)
        j = json.loads(r.stdout)
        return str(j["result"]).strip().splitlines()[0], float(j.get("total_cost_usd", 0))
    except (OSError, subprocess.TimeoutExpired, ValueError, KeyError, IndexError, TypeError):
        return "", 0.0


def verdict(line: str, cost: float = 0.0) -> Verdict:
    """Read the model's line. Only a line that is CLEAR and nothing more is clear."""
    s = line.strip().strip("*`. ").strip()
    up = s.upper()
    if up == CLEAR:
        return Verdict(CLEAR, "", cost)
    if up.startswith(NOT_CLEAR):
        return Verdict(NOT_CLEAR, s[len(NOT_CLEAR):].lstrip(": ").strip(), cost)
    if up.startswith(UNSURE):
        return Verdict(UNSURE, s[len(UNSURE):].lstrip(": ").strip(), cost)
    return Verdict(UNSURE, f"the model's answer was not a verdict ({s[:80]})" if s else "the model gave no answer", cost)


def grab(out: str | Path) -> bool:
    """A frame from the printer's camera now, job or none, written to ``out`` as JPEG; False when none came.

    The firmware's own still tool asks the camera process for one 1080p frame and writes a BMP under
    /mnt/UDISK/ai_image; the printer's ffmpeg turns it into a JPEG in RAM, and the BMP is removed.
    """
    from .printwatch import SSH  # printwatch imports this module

    name = f"shop-bed-{os.getpid()}"
    bmp, jpg = f"/mnt/UDISK/ai_image/{name}", f"/tmp/{name}.jpg"
    cmd = (f"rm -f {bmp} {jpg}; ai_capture main {name} >/dev/null 2>&1; "
           f"ffmpeg -v error -i {bmp} -y {jpg}; rm -f {bmp}; cat {jpg}; rm -f {jpg}")
    try:
        r = subprocess.run([*SSH, cmd], capture_output=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return False
    if not r.stdout.startswith(b"\xff\xd8"):
        return False
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_bytes(r.stdout)
    return True


def live(model: str = MODEL) -> tuple[Verdict, Path | None]:
    """Grab a frame now and look at it. The frame's path comes back so the user can be shown it."""
    out = FRAMES / time.strftime("bed-%Y%m%d-%H%M%S.jpg")
    if not grab(out):
        return Verdict(UNSURE, f"no frame from the printer's camera; look at {CAMERA}"), None
    return check(out, model), out


def check(frame: str | Path, model: str = MODEL) -> Verdict:
    """One look at one frame of the bed."""
    if not Path(frame).is_file():
        return Verdict(UNSURE, f"no frame at {frame}")
    return verdict(*look(frame, ASK, model))


def main(argv: list[str]) -> int:
    if len(argv) > 1 or argv[:1] in (["-h"], ["--help"]):
        print(__doc__)
        return 2
    v, frame = (check(argv[0]), Path(argv[0])) if argv else live()
    print(f"bed {v.line()}  (look ${v.cost:.4f})")
    if frame is not None:
        print(f"frame {frame}")
    print(f"camera {CAMERA}")
    return EXIT[v.state]


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
