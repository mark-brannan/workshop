"""The shop's cameras: how to grab a still from each, and what the free clear-check needs to know about it.

One row per camera. A machine may have several; ``shop bed-clear <machine>`` looks through all of them.
Add a camera by adding a row: a grab (how to get one still), a live view a person opens, a pose (what
makes this camera's picture of a clear surface differ: a printer's bed height and light, or nothing for
a fixed camera), the surface's region, and boxes that move on their own (fans).

Grab kinds:
    k2-still:<host>   the K2's firmware still tool over ssh (``ai_capture``), job or none
    http:<url>        any snapshot URL that returns an image (an IP camera, go2rtc, a Pi)
    ffmpeg:<input>    anything ffmpeg on this box can read: rtsp://..., /dev/video0, an MJPEG stream
"""

from __future__ import annotations

import io
import os
import shutil
import subprocess
import urllib.request
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image

SSH_OPTS = ["-o", "BatchMode=yes", "-o", "ConnectTimeout=5"]


@dataclass(frozen=True)
class Camera:
    machine: str  # what it watches: "k2", "cnc"
    name: str  # which view of it: "main", "side"
    grab: str  # see the module docstring
    live: str = ""  # a page a person opens to see it now
    pose: str = "fixed"  # "k2": bed Z and chamber light; "fixed": one picture of the clear surface
    top: float | tuple[tuple[float, float], ...] = 0.0  # where the surface starts: a fraction of the height, or (Z, row at 1080) pairs
    ignore: tuple[tuple[int, int, int, int], ...] = ()  # boxes (x0, y0, x1, y1), full-frame pixels, that move on their own

    @property
    def id(self) -> str:
        return f"{self.machine}-{self.name}"


CAMERAS = (
    Camera("k2", "main", "k2-still:root@192.168.0.190", live="http://192.168.0.190:4408/camera.html", pose="k2",
           top=((10.2, 360), (20.4, 465), (121.8, 615)),  # the plate's back edge by bed Z, measured 2026-12-04
           ignore=((1240, 520, 1450, 710), (1690, 590, 1920, 860))),  # the chamber-wall fans
)


def of(machine: str) -> list[Camera]:
    return [c for c in CAMERAS if c.machine == machine]


def grab(cam: Camera, out: str | Path) -> bool:
    """One still from ``cam`` written to ``out`` as JPEG; False when none came."""
    kind, _, target = cam.grab.partition(":")
    try:
        data = {"k2-still": _k2_still, "http": _http, "ffmpeg": _ffmpeg}[kind](target)
    except (OSError, subprocess.TimeoutExpired, KeyError, ValueError):
        return False
    if not data:
        return False
    if not data.startswith(b"\xff\xd8"):  # a PNG or BMP snapshot: store every frame as JPEG
        try:
            buf = io.BytesIO()
            Image.open(io.BytesIO(data)).convert("RGB").save(buf, "JPEG", quality=92)
            data = buf.getvalue()
        except OSError:
            return False
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_bytes(data)
    return True


def _k2_still(host: str) -> bytes:
    # The firmware's tool asks the camera process for one 1080p frame as a BMP; the printer's ffmpeg makes it a JPEG in RAM.
    name = f"shop-bed-{os.getpid()}"
    bmp, jpg = f"/mnt/UDISK/ai_image/{name}", f"/tmp/{name}.jpg"
    cmd = (f"rm -f {bmp} {jpg}; ai_capture main {name} >/dev/null 2>&1; "
           f"ffmpeg -v error -i {bmp} -y {jpg}; rm -f {bmp}; cat {jpg}; rm -f {jpg}")
    return subprocess.run(["ssh", *SSH_OPTS, host, cmd], capture_output=True, timeout=60).stdout


def _http(url: str) -> bytes:
    with urllib.request.urlopen(url, timeout=15) as r:
        return r.read()


def _ffmpeg(src: str) -> bytes:
    if not shutil.which("ffmpeg"):
        return b""
    return subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-frames:v", "1", "-f", "image2", "-c:v", "mjpeg", "-"],
                          capture_output=True, timeout=30).stdout


def pose(cam: Camera) -> str | None:
    """A key naming this camera's picture of the clear surface; None when it cannot be known (an unhomed bed)."""
    if cam.pose == "fixed":
        return "fixed"
    from .printer import fetch

    try:
        st = fetch(["toolhead", "output_pin LED"])
    except Exception:  # noqa: BLE001 - no pose is an answer: the free look stands aside
        return None
    th = st.get("toolhead", {})
    if "z" not in th.get("homed_axes", ""):
        return None
    light = "on" if round(float(st.get("output_pin LED", {}).get("value", 0))) else "off"
    return f"z{float(th['position'][2]):.1f}-light{light}"


Z_MATCH = 0.3  # mm: a K2 reference counts within this of the bed's height


def same(a: str, b: str) -> bool:
    """Do two pose keys name the same picture? A K2 key matches within Z_MATCH under the same light."""
    if a == b:
        return True
    if a.startswith("z") and b.startswith("z"):
        (za, la), (zb, lb) = a[1:].split("-", 1), b[1:].split("-", 1)
        return la == lb and abs(float(za) - float(zb)) <= Z_MATCH
    return False


def top(cam: Camera, key: str) -> float:
    """Where the surface starts in this pose, as a fraction of the frame's height."""
    if isinstance(cam.top, float):
        return cam.top
    z = float(key[1:].split("-", 1)[0]) if key.startswith("z") else cam.top[-1][0]
    zs, rows = zip(*cam.top)
    return (float(np.interp(z, zs, rows)) + 8) / 1080
