"""The Creality K2 Plus over Moonraker (``shop printer``): read-only status and events, and
``shop printer gcode <MACRO>``, which sends one macro from a named list and nothing else."""

from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from . import stop

URL = os.environ.get("K2PLUS_URL", "http://192.168.0.190:4408")
KEY_FILE = Path.home() / ".config/secrets/k2plus_api_key.env"
OBJECTS = [
    "webhooks",
    "print_stats",
    "virtual_sdcard",
    "extruder",
    "heater_bed",
    "temperature_sensor chamber_temp",
    "heater_generic chamber_heater",
    "toolhead",
    "filament_switch_sensor filament_sensor",
    "output_pin fan0",
    "output_pin fan1",
    "output_pin fan2",
    "fan_feedback",
    "heater_fan hotend_fan",
]


FANS = ["part", "chamber", "aux"]  # fan0..fan2: toolhead, rear chamber vents, side model cooling
# Tach channel per fan, measured by running each fan alone (2026-11-14). Only the part fan
# reports one (on fan2_speed); chamber and aux gave 0 on every channel at full speed.
# The hotend fan reads on fan1_speed (nozzle at 75 C). fan0, fan3, fan4 never read nonzero.
TACH = {"part": "fan2_speed", "hotend": "fan1_speed"}


def _key() -> str:
    if os.environ.get("K2PLUS_API_KEY"):
        return os.environ["K2PLUS_API_KEY"]
    for line in KEY_FILE.read_text().splitlines():
        if line.startswith("K2PLUS_API_KEY="):
            return line.split("=", 1)[1].strip()
    raise RuntimeError(f"K2PLUS_API_KEY not in the environment or {KEY_FILE}")


def api(path: str, body: dict | None = None, timeout: float = 10) -> dict:
    """GET (or POST with ``body``) a Moonraker endpoint; return its ``result``."""
    data = json.dumps(body).encode() if body is not None else None
    headers = {"X-Api-Key": _key(), **({"Content-Type": "application/json"} if data else {})}
    with urllib.request.urlopen(urllib.request.Request(f"{URL}{path}", data=data, headers=headers), timeout=timeout) as r:
        return json.load(r)["result"]


def fetch(objects: list[str] = OBJECTS) -> dict:
    return api("/printer/objects/query?" + "&".join(urllib.parse.quote(o) for o in objects))["status"]


def _hm(seconds: float) -> str:
    m = int(seconds // 60)
    return f"{m // 60}h{m % 60:02d}m"


def _temp(o: dict) -> str:
    return f"{o['temperature']:.1f} / {o['target']:.0f} C"


def bed_words(toolhead: dict) -> str:
    """Where the bed is, in plain words: its Z once Z is homed; unknown when it is not (after a shutdown,
    say), whatever number Klipper still holds."""
    if "z" not in (toolhead.get("homed_axes") or ""):
        return "bed position unknown: Z is not homed"
    return f"bed at Z {toolhead['position'][2]:.1f} mm"


def format_status(s: dict) -> str:
    ps, sd = s["print_stats"], s.get("virtual_sdcard", {})
    meta = sd.get("cur_print_data", {}).get("metadata", {})
    lines = [
        f"printer  {s['webhooks']['state']}",
        f"job      {ps['state']}  {ps['filename'] or '-'}",
    ]
    if ps["filename"]:
        done = ps["print_duration"]
        est = meta.get("estimated_time")
        lines.append(
            f"progress {sd.get('progress', 0) * 100:.0f}%  layer {sd.get('layer', 0)}/{sd.get('layer_count', '?')}"
            f"  {_hm(done)}" + (f" of ~{_hm(est)}" if est else "")
        )
        if meta:
            lines.append(
                f"slicer   {meta.get('filament_type', '?')}  {meta.get('layer_height', '?')} mm layers"
                f"  {meta.get('filament_weight_total', '?')} g  height {meta.get('object_height', '?')} mm"
            )
    lines.append(f"nozzle   {_temp(s['extruder'])}  ({s['extruder']['nozzle_diameter']} mm)")
    lines.append(f"bed      {_temp(s['heater_bed'])}")
    ch = s.get("heater_generic chamber_heater") or {}
    sensor = s.get("temperature_sensor chamber_temp") or {}
    if sensor:
        lines.append(f"chamber  {sensor['temperature']:.1f} C  target {ch.get('target', 0):.0f}  heater {ch.get('power', 0) * 100:.0f}%")
    pos = s["toolhead"]["position"]
    lines.append(f"toolhead x{pos[0]:.1f} y{pos[1]:.1f} z{pos[2]:.2f}  homed {s['toolhead']['homed_axes'] or 'none'}")
    pins = [s.get(f"output_pin fan{i}") for i in range(3)]
    if all(pins):
        tach = s.get("fan_feedback", {})
        lines.append(
            "fans     "
            + "  ".join(f"{FANS[i]} {p['value'] * 100:.0f}%" + (f" ({tach.get(TACH[FANS[i]], '?')} tach)" if FANS[i] in TACH else "") for i, p in enumerate(pins))
            + f"  hotend {s.get('heater_fan hotend_fan', {}).get('speed', 0) * 100:.0f}% ({tach.get(TACH['hotend'], '?')} tach)"
        )
    fs = s.get("filament_switch_sensor filament_sensor")
    if fs:
        lines.append(f"filament {'detected' if fs['filament_detected'] else 'NONE'}")
    return "\n".join(lines)


BED_DROP_MM = 50  # a Z rise this big between two logged readings is the bed driving down,
BED_DROP_S = 10  # when the readings are this close in time (the 2026-12-03 drop took 3 s)
_STAMP = r"(?P<t>(?:\d{4}-\d{2}-\d{2}[ T])?\d{2}:\d{2}:\d{2})"
_Z = re.compile(r"(?:act_z|Current Z)[ =:]+(?P<z>-?\d+(?:\.\d+)?)")
_KEY = re.compile(r"key\d+")


def fetch_log() -> str:
    """The printer's klippy.log, as Moonraker serves it (a plain-text download)."""
    req = urllib.request.Request(f"{URL}/server/files/logs/klippy.log", headers={"X-Api-Key": _key()})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode(errors="replace")


def events(log: str) -> list[tuple[str, str, str]]:
    """Notable lines of a klippy.log as (stamp, kind, detail): bed drops, shutdowns, restarts, job starts.

    A line is read when it starts with a ``[YYYY-MM-DD ]HH:MM:SS`` stamp. Z comes from ``act_z`` and
    ``Current Z`` readings; a rise of ``BED_DROP_MM`` or more within ``BED_DROP_S`` seconds is a bed
    drop. A restart or job start forgets the last reading.
    """
    out: list[tuple[str, str, str]] = []
    last: tuple[float, float] | None = None  # (z, seconds of day)
    for line in log.splitlines():
        m = re.match(rf"\s*{_STAMP}\s+(?P<msg>.*)", line)
        if not m:
            continue
        t, msg = m["t"], m["msg"]
        if z := _Z.search(msg):
            z_now, s_now = float(z["z"]), _seconds(t)
            if last and z_now - last[0] >= BED_DROP_MM and 0 <= s_now - last[1] <= BED_DROP_S:
                out.append((t, "bed drop", f"Z {last[0]:g} to {z_now:g}"))
            last = (z_now, s_now)
        if "shutdown" in msg.lower():
            k = _KEY.search(msg)
            out.append((t, "shutdown", f"{k[0]}: {msg.strip()}" if k else msg.strip()))
        elif re.search(r"firmware restart|klippy ready|Start printer at", msg, re.I):
            out.append((t, "restart", msg.strip()))
            last = None
        elif re.search(r"job started", msg, re.I):
            out.append((t, "job start", msg.strip()))
            last = None
    return out


def stamped_lines(log: str) -> int:
    """How many lines of ``log`` carry a stamp ``events`` can read."""
    return sum(bool(re.match(rf"\s*{_STAMP}\s", line)) for line in log.splitlines())


def format_events(evs: list[tuple[str, str, str]], stamped: int | None = None) -> str:
    if evs:
        return "\n".join(f"{t}  {kind:9s} {detail}" for t, kind, detail in evs)
    if stamped == 0:
        return "no events (no line carried a readable HH:MM:SS stamp, so the log format may differ)"
    return "no events"


def _seconds(stamp: str) -> float:
    h, m, s = stamp[-8:].split(":")
    return int(h) * 3600 + int(m) * 60 + int(s)


# The only macros `shop printer gcode` sends, each bare (no parameters). One more is one more entry here.
GCODE_MACROS = ("BOX_NOZZLE_CLEAN",)
GCODE_TIMEOUT = 300  # seconds; Moonraker answers a gcode script only once the macro has run
BUSY = ("printing", "paused")


class Refused(Exception):
    """A plain-words reason the macro was not sent."""


def send_macro(name: str) -> str:
    """Send ``name``, bare, when it is on ``GCODE_MACROS``, no job is running or paused and the cord is not pulled.

    Returns the line to print. Raises ``Refused`` before any printer call for a name off the list or a pulled
    cord, and before the send for a job in progress."""
    if name not in GCODE_MACROS:
        raise Refused(f"{name!r} is not on the list; shop printer gcode sends only {', '.join(GCODE_MACROS)}")
    if mark := stop.pulled():
        raise Refused(f"the stop cord is pulled ({mark}); `shop stop reset` is the user's")
    state = fetch(["print_stats"])["print_stats"]["state"]
    if state in BUSY:
        raise Refused(f"a job is {state}; not sending {name}")
    api("/printer/gcode/script", {"script": name}, timeout=GCODE_TIMEOUT)
    return f"{name}: done"


def gcode_main(args: list[str]) -> int:
    """``shop printer gcode <MACRO>``: exit 0 once the printer ran it, 2 refused, 1 when the printer said no."""
    if len(args) != 1:
        print(f"usage: shop printer gcode <MACRO>   one of: {', '.join(GCODE_MACROS)}")
        return 2
    try:
        print(send_macro(args[0]))
    except Refused as e:
        print(f"gcode: refused: {e}")
        return 2
    except urllib.error.HTTPError as e:
        print(f"gcode: the printer said {e.code}: {e.read().decode(errors='replace').strip()[:300]}")
        return 1
    except (urllib.error.URLError, TimeoutError) as e:
        print(f"gcode: no answer from the printer: {getattr(e, 'reason', e)}")
        return 1
    return 0


def main(args: list[str] | None = None) -> int:
    args = args or []
    if args[:1] == ["gcode"]:
        return gcode_main(args[1:])
    if args[:1] == ["events"]:
        # With a path: a saved klippy.log, no printer call.
        log = Path(args[1]).read_text(errors="replace") if len(args) > 1 else fetch_log()
        print(format_events(events(log), stamped_lines(log)))
        return 0
    print(format_status(fetch()))
    return 0
