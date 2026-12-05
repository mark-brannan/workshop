"""Is the bed clear? One cheap model's look at one camera frame (``shop bed-clear``).

    shop bed-clear                 grab a frame from the printer's camera now, any time, job or none; both looks
    shop bed-clear --free          the free look only: no model, no API cost, the same answer for the same frames
    shop bed-clear --reference     record a frame now as the clear plate at this bed height and light (bed known clear)
    shop bed-clear <frame.jpg>     the model's look at a frame from any source

Two looks. The free one compares the frame with a clear-plate reference from the same bed height and
chamber light (``shop.clearview``); it can only make the answer stricter, never pass what the model
did not. The model's look catches what the free one misses (a dark part on the dark plate).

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
import shutil
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from . import clearview

MODEL = "haiku"
CAMERA = "http://192.168.0.190:4408/camera.html"  # the live view; a browser shows it, a headless one comes back blank
FRAMES = Path.home() / ".local/state/print-watch/bed"
REFS = FRAMES / "ref"
EDGE = ((10.2, 360), (20.4, 465), (121.8, 615))  # (bed Z, frame row at 1080 of the plate's back edge), K2, 2026-12-04
FANS = ((1240, 520, 1450, 710), (1690, 590, 1920, 860))  # chamber-wall fans: fixed in the frame, blades stop anywhere
Z_MATCH = 0.3  # mm: a reference counts within this of the bed's height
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


def pose() -> tuple[float, bool] | None:
    """The bed's height and whether the chamber light is on; None when Z is not homed or the printer does not answer."""
    from .printer import fetch

    try:
        st = fetch(["toolhead", "output_pin LED"])
    except Exception:  # noqa: BLE001 - no pose is an answer: the free look stands aside
        return None
    th = st.get("toolhead", {})
    if "z" not in th.get("homed_axes", ""):
        return None
    return round(float(th["position"][2]), 1), bool(round(float(st.get("output_pin LED", {}).get("value", 0))))


def _name(p: tuple[float, bool]) -> str:
    return f"Z {p[0]:.1f}, light {'on' if p[1] else 'off'}"


def reference(p: tuple[float, bool]) -> Path | None:
    """The clear-plate frame nearest this bed height under the same light, within Z_MATCH."""
    best = None
    for f in REFS.glob(f"z*-light{'on' if p[1] else 'off'}.jpg"):
        z = float(f.name[1:].split("-light")[0])
        if abs(z - p[0]) <= Z_MATCH and (best is None or abs(z - p[0]) < best[0]):
            best = (abs(z - p[0]), f)
    return best[1] if best else None


def record(frame: str | Path, p: tuple[float, bool]) -> Path:
    REFS.mkdir(parents=True, exist_ok=True)
    out = REFS / f"z{p[0]:.1f}-light{'on' if p[1] else 'off'}.jpg"
    shutil.copyfile(frame, out)
    return out


def top(z: float) -> float:
    """Where the plate starts in the frame at this bed height, as a fraction of the height; above it, toolhead and walls."""
    zs, rows = zip(*EDGE)
    return (float(np.interp(z, zs, rows)) + 8) / 1080


def free(frame: str | Path, p: tuple[float, bool] | None) -> Verdict:
    """The free look: CLEAR when the frame matches the clear reference, UNSURE otherwise; never NOT CLEAR on its own."""
    if p is None:
        return Verdict(UNSURE, "no reference compared: bed height unknown (Z not homed, or the printer did not answer)")
    ref = reference(p)
    if ref is None:
        return Verdict(UNSURE, f"no clear reference at {_name(p)} (shop bed-clear --reference, once the bed is known clear)")
    f = clearview.compare(ref, frame, top(p[0]), FANS)
    return Verdict(UNSURE if f.differs else CLEAR, f"{f.line()} at {_name(p)}")


def combine(model: Verdict, cheap: Verdict) -> Verdict:
    """The model's verdict, made stricter where the free look saw a difference."""
    if model.state != NOT_CLEAR and cheap.reason.startswith("differs"):
        return Verdict(UNSURE, f"{cheap.reason}; the model said {model.line()}", model.cost)
    return model


def live(model: str | None = MODEL) -> tuple[Verdict, Path | None, Verdict | None]:
    """Grab a frame now and look at it: the verdict, the frame's path (to show the user), and the free look's own verdict.
    With ``model=None`` only the free look runs, and the verdict is its own."""
    out = FRAMES / time.strftime("bed-%Y%m%d-%H%M%S.jpg")
    for old in sorted(FRAMES.glob("bed-*.jpg"))[:-50]:  # every session start grabs one; keep the last 50
        old.unlink()
    if not grab(out):
        return Verdict(UNSURE, f"no frame from the printer's camera; look at {CAMERA}"), None, None
    p = pose()
    cheap = free(out, p)
    if model is None:
        return cheap, out, cheap
    return combine(check(out, model), cheap), out, cheap


def remember(frame: str | Path) -> Path | None:
    """The user has said this frame shows a clear bed: keep it as the reference for its height and light."""
    p = pose()
    return record(frame, p) if p is not None else None


def check(frame: str | Path, model: str = MODEL) -> Verdict:
    """One look at one frame of the bed."""
    if not Path(frame).is_file():
        return Verdict(UNSURE, f"no frame at {frame}")
    return verdict(*look(frame, ASK, model))


def main(argv: list[str]) -> int:
    if len(argv) > 1 or argv[:1] in (["-h"], ["--help"]):
        print(__doc__)
        return 2
    if argv == ["--reference"]:
        out = FRAMES / time.strftime("bed-%Y%m%d-%H%M%S.jpg")
        p = pose()
        if p is None or not grab(out) or pose() != p:
            print("reference not recorded: " + ("bed height unknown (Z not homed?)" if p is None else "no frame, or the bed or light changed during it"))
            return 2
        v = check(out)
        if not v.clear:  # a reference hides whatever it shows from the free look, so the model must see a clear plate in it
            print(f"reference not recorded: the model said {v.line()}; frame {out}")
            return 2
        print(f"reference {record(out, p)}  ({_name(p)}; the model said CLEAR, look ${v.cost:.4f})")
        return 0
    cheap = None
    if argv and not argv[0].startswith("-"):
        v, frame = check(argv[0]), Path(argv[0])
    else:
        v, frame, cheap = live(None if argv == ["--free"] else MODEL)
    if cheap is not None:
        print(f"free {cheap.line()}")
    if argv != ["--free"]:
        print(f"bed {v.line()}  (look ${v.cost:.4f})")
    if frame is not None:
        print(f"frame {frame}")
    print(f"camera {CAMERA}")
    return EXIT[v.state]


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
