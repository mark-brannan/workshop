"""Is the bed clear? A free look and a cheap model's look, through every camera on a machine (``shop bed-clear``).

    shop bed-clear [machine]                every camera of the machine (default k2), now, job or none; both looks
    shop bed-clear [machine] --free         the free look only: no model, no API cost, the same answer for the same frames
    shop bed-clear [machine] --reference    record each camera's frame now as the clear surface in its pose (bed known clear)
    shop bed-clear <frame.jpg>              the model's look at a frame from any source

The free look compares each frame with that camera's clear reference in the same pose (``shop.clearview``);
it can only make the answer stricter, never pass what the model did not. The model catches what it misses
(a dark part on the dark plate). The worst camera decides. Cameras: ``shop.camera``.
Prints the verdict and the look's cost, then each frame's path and live view, for the user to see before
anyone asks them anything. Exit 0 only on CLEAR; 1 on NOT CLEAR; 2 on UNSURE, no frame or no answer.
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


from . import camera, clearview

MODEL = "haiku"
CAMERA = camera.of("k2")[0].live
FRAMES = Path.home() / ".local/state/print-watch/bed"
REFS = FRAMES / "ref"  # one folder per camera, one clear frame per pose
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


def reference(cam: camera.Camera, key: str) -> Path | None:
    """This camera's clear frame for the pose, or the nearest that counts as the same picture."""
    for f in sorted((REFS / cam.id).glob("*.jpg")):
        if camera.same(key, f.stem):
            return f
    return None


def record(cam: camera.Camera, frame: str | Path, key: str) -> Path:
    out = REFS / cam.id / f"{key}.jpg"
    out.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(frame, out)
    return out


def free(cam: camera.Camera, frame: str | Path, key: str | None) -> Verdict:
    """The free look: CLEAR when the frame matches the clear reference, UNSURE otherwise; never NOT CLEAR on its own."""
    if key is None:
        return Verdict(UNSURE, "no reference compared: pose unknown (Z not homed, or the printer did not answer)")
    ref = reference(cam, key)
    if ref is None:
        return Verdict(UNSURE, f"no clear reference for {cam.id} at {key} (shop bed-clear {cam.machine} --reference, once known clear)")
    f = clearview.compare(ref, frame, camera.top(cam, key), cam.ignore)
    return Verdict(UNSURE if f.differs else CLEAR, f"{f.line()} at {key}")


def combine(model: Verdict, cheap: Verdict) -> Verdict:
    """The model's verdict, made stricter where the free look saw a difference."""
    if model.state != NOT_CLEAR and cheap.reason.startswith("differs"):
        return Verdict(UNSURE, f"{cheap.reason}; the model said {model.line()}", model.cost)
    return model


@dataclass(frozen=True)
class Look:
    cam: camera.Camera
    frame: Path | None
    key: str | None
    free: Verdict
    verdict: Verdict


RANK = {CLEAR: 0, UNSURE: 1, NOT_CLEAR: 2}


def worst(looks: list[Look]) -> Verdict:
    """The worst camera decides; with several, its reason names it. No camera at all is not clear."""
    if not looks:
        return Verdict(UNSURE, "no camera for this machine")
    w = max(looks, key=lambda lk: RANK[lk.verdict.state])
    cost = sum(lk.verdict.cost for lk in looks)
    reason = w.verdict.reason if len(looks) == 1 or not w.verdict.reason else f"{w.cam.name}: {w.verdict.reason}"
    return Verdict(w.verdict.state, reason, cost)


def look_through(cam: camera.Camera, model: str | None = MODEL) -> Look:
    out = FRAMES / time.strftime(f"{cam.id}-%Y%m%d-%H%M%S.jpg")
    for old in sorted(FRAMES.glob(f"{cam.id}-*.jpg"))[:-50]:  # every session start grabs one; keep the last 50
        old.unlink()
    if not camera.grab(cam, out):
        v = Verdict(UNSURE, f"no frame from {cam.id}; look at {cam.live or 'the machine'}")
        return Look(cam, None, None, v, v)
    key = camera.pose(cam)
    cheap = free(cam, out, key)
    return Look(cam, out, key, cheap, cheap if model is None else combine(check(out, model), cheap))


def live(machine: str = "k2", model: str | None = MODEL) -> tuple[Verdict, list[Look]]:
    """Every camera of the machine, now: the verdict the worst one gives, and each look (frame, live view) to show the user.
    With ``model=None`` only the free look runs."""
    looks = [look_through(c, model) for c in camera.of(machine)]
    return worst(looks), looks


def remember(looks: list[Look]) -> None:
    """The user has said the surface in these frames is clear: each becomes its camera's reference for that pose."""
    for lk in looks:
        if lk.frame is not None:
            key = camera.pose(lk.cam)
            if key is not None and camera.same(key, lk.key or ""):
                record(lk.cam, lk.frame, key)


def check(frame: str | Path, model: str = MODEL) -> Verdict:
    """One look at one frame of the bed."""
    if not Path(frame).is_file():
        return Verdict(UNSURE, f"no frame at {frame}")
    return verdict(*look(frame, ASK, model))


def main(argv: list[str]) -> int:
    if argv[:1] in (["-h"], ["--help"]):
        print(__doc__)
        return 2
    if argv and argv[0].lower().endswith((".jpg", ".jpeg", ".png")):
        v = check(argv[0])
        print(f"bed {v.line()}  (look ${v.cost:.4f})")
        print(f"frame {argv[0]}")
        return EXIT[v.state]
    words = [w for w in argv if not w.startswith("-")]
    flags = {w for w in argv if w.startswith("-")}
    machine = words[0] if words else "k2"
    if len(words) > 1 or flags - {"--free", "--reference"} or len(flags) > 1 or not camera.of(machine):
        print(__doc__)
        return 2
    if "--reference" in flags:
        rc = 0
        for cam in camera.of(machine):
            out = FRAMES / time.strftime(f"{cam.id}-%Y%m%d-%H%M%S.jpg")
            key = camera.pose(cam)
            if key is None or not camera.grab(cam, out) or camera.pose(cam) != key:
                print(f"{cam.id} reference not recorded: pose unknown, no frame, or the pose changed during it")
                rc = 2
                continue
            v = check(out)
            if not v.clear:  # a reference hides whatever it shows from the free look, so the model must see a clear surface in it
                print(f"{cam.id} reference not recorded: the model said {v.line()}; frame {out}")
                rc = 2
                continue
            print(f"{cam.id} reference {record(cam, out, key)}  (the model said CLEAR, look ${v.cost:.4f})")
        return rc
    cheap_only = "--free" in flags
    v, looks = live(machine, None if cheap_only else MODEL)
    for lk in looks:
        print(f"free {lk.cam.name} {lk.free.line()}")
    if not cheap_only:
        print(f"bed {v.line()}  (look ${v.cost:.4f})")
    for lk in looks:
        if lk.frame is not None:
            print(f"frame {lk.frame}")
        if lk.cam.live:
            print(f"camera {lk.cam.live}")
    return EXIT[v.state] if not cheap_only else (0 if v.clear else 2)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
