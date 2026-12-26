"""Preflight and heat soak for a K2 Plus job (``shop watch``).

    shop watch preflight <file.gcode> --plate frosted|pattern|smooth|epoxy --vents closed|open [--cfs] [--fix]
    shop watch soak <file.gcode> --plate ... [--over-rating] [--bed C] [--chamber C] [--bed-min 15]
    shop watch upload <local.gcode> [--cfs]   send a sliced file; a spool job loses its tool changes
    shop watch start <file.gcode> --plate ... --vents ... [--cfs] [--bed-confirmed]
    shop watch frame <layer> <out.jpg>   the camera frame after that layer, during or after a job
    shop watch next <file.gcode> --plate ... --vents ... [--cfs] [--frames DIR] [--taper-from 60] [--taper-to 70] [--no-taper]

Start looks at the bed first (a fresh camera frame, ``shop bed-clear``) and assumes the printer is set up
(owner, 2026-12-05): CLEAR or UNSURE starts with no question. NOT CLEAR is the evidence that earns one; it
starts only with --bed-confirmed, which the agent passes after the user has seen that frame and said the
bed is clear. A restart before layer 1 refuses only on NOT CLEAR. Vents default to the material's own
(closed for ASA/ABS, open otherwise) and the plate to epoxy.
Start then re-runs preflight, re-sends the feed setting the screen undoes on idle, and starts the job.
Next blocks until the next checkpoint frame (after layers 2 and 10, then whenever 15 minutes of
print time, or 5% of the job's estimated time when that is less, have passed since the last frame, and about
every 10 layers while a part over the tip ratio is printing), the job's end or a fault, tapering speed (M220) on a tall part as it goes. Before layer 1 it restarts
Klipper and the job on a known fault, at most twice; after layer 1 it never touches the job.
At the job's end it takes a final frame, keeps watching for a fault for 10 minutes (--after-min), reads where the
bed is, and writes all of it in plain words to print-status.md, so no one starts from "completed" alone.
Exit 0 frame ready, 3 job ended, 1 fault for the user (one after the end too). It never cancels a print.
Preflight reads only, unless ``--fix`` sends the fixes it names. Soak sends one ``HEAT_HOLD``
and never another, so the macro's own off-timer bounds an unattended soak. Where the printer's own history shows
bed and chamber hot for the last BED_MIN minutes, or for all it holds down to HOT_MIN, soak passes at its first look. Exit 0 pass, 1 fail.
Why each check exists: projects/k2-plus-mods/printer-notes.md.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
from pathlib import Path
import urllib.request
from dataclasses import dataclass, field

from . import bedclear, gcodeage, stop, vent
from .printer import URL, _key, api, bed_words, fetch

ROOT = Path(__file__).resolve().parents[2]

SAFE_Z = 10.0
HIGH_TEMP = ("ASA", "ABS")
HOLD_BED = 90  # END_PRINT holds the bed and chamber hot after a job at this bed target or above (printer-notes.md, heat hold)
PLATES = {"frosted": 120, "smooth": 120, "pattern": 80, "epoxy": None}  # rated bed C; printer notes, Build plates
SSH = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=5", "root@192.168.0.185"]
CONFIG = "/mnt/UDISK/printer_data/config"
GCODES = "/mnt/UDISK/printer_data/gcodes"
# A firmware update resets these; each marker is a string the patched file holds (printer notes, Stalls).
PATCHES = {
    "chamber check re-arms (verify_heater.py)": ("/usr/share/klipper/klippy/extras/verify_heater.py", "last_target = 0"),
    "pre-home Z lift (sensorless.cfg)": (f"{CONFIG}/sensorless.cfg", "filament_used|float == 0"),
    "heat-hold hook in END_PRINT": (f"{CONFIG}/gcode_macro.cfg", "_HEAT_HOLD_SAVE"),
    "start mesh at job bed temp": (f"{CONFIG}/gcode_macro.cfg", "first_layer_bed_temp"),
}
ASKS_REPO = "mark-brannan/workshop"
ASKS_TIMEOUT = 5  # seconds; it reads GitHub
MACROS = ("HEAT_HOLD", "BED_VIEW")
DEFAULT_CHAMBER = 50  # a high-temp file that names no chamber temperature
MAX_CHAMBER = 50  # the skill's ceiling; above it needs the user's word
BED_MIN = 15  # minutes the bed holds target before a soak passes
HOT_MIN = 9  # pencil: least minutes of history, bed and chamber both hot, that count as soaked; how much the printer keeps is unmeasured
OBJECTS = [
    "webhooks",
    "print_stats",
    "toolhead",
    "heater_bed",
    "heater_generic chamber_heater",
    "temperature_sensor chamber_temp",
    "box",
    "gcode_macro _HEAT_HOLD_VARS",
]


@dataclass
class Check:
    level: str  # ok, WARN, FAIL
    text: str
    fix: str = ""  # gcode that clears a FAIL


@dataclass
class Job:
    file: str
    material: str
    bed: float
    height: float
    toolchanges: list[str] = field(default_factory=list)
    chamber: float = 0  # the slicer's chamber temperature; 0 when the file names none
    est_s: float = 0  # the slicer's estimated print time, seconds; 0 when the file names none
    filament_mm: float = 0  # the slicer's planned filament length; 0 when the file names none

    @property
    def high_temp(self) -> bool:
        return self.material.upper()[:3] in HIGH_TEMP


def job_checks(st: dict, job: Job, plate: str, vents: str, cfs: bool, macros: set[str], patches: dict[str, int] | None) -> list[Check]:
    c: list[Check] = []
    web, ps = st["webhooks"]["state"], st["print_stats"]["state"]
    busy = ps in ("printing", "paused")
    c.append(Check("FAIL" if web != "ready" or busy else "ok", f"printer {web}, job {ps}"))
    c.append(Check("ok", f"file {job.material}, bed {job.bed:.0f}, height {job.height:.1f} mm"))

    th = st["toolhead"]
    z = th["position"][2]
    if "z" not in th["homed_axes"]:
        c.append(Check("WARN", "Z unhomed: bed position unknown; the job's start lowers the bed before XY homing"))
    elif z < SAFE_Z:
        c.append(Check("FAIL", f"Z {z:.2f} below {SAFE_Z:.0f}: homing XY here drags the nozzle", f"G90\nG1 Z{SAFE_Z:.0f} F600\nM400"))
    else:
        c.append(Check("ok", f"Z {z:.1f}"))

    rated = PLATES[plate]
    if rated is None:
        c.append(Check("ok", f"plate {plate}: no published rating, bed {job.bed:.0f} (ASA-CF finished at 90 twice here)"))
    else:
        c.append(Check("FAIL" if job.bed > rated else "ok", f"plate {plate} rated {rated} C, bed {job.bed:.0f}"))
    if job.high_temp and job.bed > 100:
        c.append(Check("WARN", f"bed {job.bed:.0f} over 100: verify_heater may fault in a cold room"))
    c.append(Check("FAIL" if job.high_temp and vents != "closed" else "ok", f"rear vents {vents}"))

    enable = int(st.get("box", {}).get("enable", -1))
    if cfs:
        c.append(Check("ok" if enable == 1 else "FAIL", f"CFS printing {'on' if enable == 1 else 'off'}", feed_gcode(True)))
    else:
        c.append(Check("FAIL" if enable != 0 else "ok", f"spool job, CFS printing {'off' if enable == 0 else 'on'}", feed_gcode(False)))
        if job.toolchanges:
            c.append(Check("FAIL", f"spool job but file has tool changes: {'; '.join(job.toolchanges)}; start strips them"))

    for m in MACROS:
        c.append(Check("ok" if m in macros else "FAIL", f"macro {m}" + ("" if m in macros else " missing: re-copy its .cfg")))
    if patches is None:
        c.append(Check("WARN", "patches unread: ssh to the printer failed"))
    else:
        for name, n in patches.items():
            c.append(Check("ok" if n else "FAIL", f"patch: {name}" + ("" if n else " missing; re-apply")))
    return c


@dataclass
class Soak:
    """Pass once the chamber is within ``chamber_band`` of its target and the bed has held target for ``bed_min`` minutes."""

    bed: float
    chamber: float
    deadline_s: float
    bed_min: float = BED_MIN
    band: float = 2
    chamber_band: float = 1
    since: float | None = None

    def seed(self, temps: list[float], targets: list[float], step_s: float = 1.0) -> None:
        """Credit time the bed already spent at target before the soak began (Moonraker's 1 Hz history, ~10 min)."""
        n = 0
        for temp, tgt in zip(reversed(temps), reversed(targets)):
            if tgt < self.bed - 0.5 or temp < self.bed - self.band:
                break
            n += 1
        if n:
            self.since = -n * step_s

    def already_hot(self, beds: list[float], chambers: list[float]) -> bool:
        """Both hot in every reading of the last BED_MIN minutes, or of all the history where it holds less, never under
        HOT_MIN: one hot reading says nothing of the plate and frame. Counts one reading a second, as ``seed`` does."""
        n = min(len(beds), len(chambers), BED_MIN * 60)
        return (n >= HOT_MIN * 60
                and all(abs(b - self.bed) <= self.band for b in beds[-n:])
                and all(c >= self.chamber - self.chamber_band for c in chambers[-n:]))

    def held_min(self, t: float) -> float:
        return 0.0 if self.since is None else (t - self.since) / 60

    def update(self, t: float, st: dict) -> str:
        """Return '' while soaking, 'PASS', or 'FAIL: <why>'."""
        web = st["webhooks"]
        if web["state"] != "ready":
            return f"FAIL: Klipper {web['state']}: {web.get('state_message', '').strip()[:120]}"
        if st["print_stats"]["state"] in ("printing", "paused"):
            return "FAIL: a job started during the soak"
        bed, ch = st["heater_bed"], st["heater_generic chamber_heater"]
        if bed["target"] < self.bed - 0.5 or ch["target"] < self.chamber - 0.5:
            return f"FAIL: targets dropped to bed {bed['target']:.0f}, chamber {ch['target']:.0f} (hold ended or heaters off)"
        if bed["temperature"] >= self.bed - self.band:
            self.since = t if self.since is None else self.since
        else:
            self.since = None
        chamber = st["temperature_sensor chamber_temp"]["temperature"]
        if self.held_min(t) >= self.bed_min and chamber >= self.chamber - self.chamber_band:
            return "PASS"
        if t >= self.deadline_s:
            return f"FAIL: not soaked before the hold ends (bed {self.held_min(t):.0f} min at target, chamber {chamber:.1f} C)"
        return ""


def gcode(script: str) -> None:
    api("/printer/gcode/script", {"script": script}, timeout=60)


class Refused(Exception):
    """A plain-words reason a command cannot go on; printed without a traceback."""


def pick_gcode(name: str, files: list[dict], running: str | None) -> str:
    """The printer file meant by ``name``: itself, or the slicer's ``<stem>_<material>_<time>.gcode`` for a 3MF or bare stem.

    Several slices of one stem: the one printing, else the newest upload."""
    paths = {f["path"]: f.get("modified", 0) for f in files}
    if name in paths:
        return name
    stem = Path(name).stem if Path(name).suffix.lower() in (".3mf", ".gcode", ".stl") else name
    hits = sorted((p for p in paths if p.endswith(".gcode") and (Path(p).stem == stem or p.startswith(stem + "_"))),
                  key=lambda p: paths[p], reverse=True)
    if not hits:
        raise Refused(f"{name} is not on the printer, and no {stem}_*.gcode is either. "
                      "Slice it and send it to the printer from OrcaSlicer, or `shop watch upload <file.gcode>`.")
    pick = running if running in hits else hits[0]
    why = "printing now" if pick == running else "newest upload"
    others = f"; also there: {', '.join(h for h in hits if h != pick)}" if len(hits) > 1 else ""
    print(f"{name} -> {pick} ({why}{others})")
    return pick


def where(e: BaseException) -> str:
    """Which call timed out: the Moonraker path, or the ssh command."""
    if isinstance(e, subprocess.TimeoutExpired):
        return "ssh " + " ".join(map(str, e.cmd))[-60:]
    tb = e.__traceback__
    path = None
    while tb:
        path = tb.tb_frame.f_locals.get("path", path)
        tb = tb.tb_next
    return str(path or "an unknown call").split("&")[0]


def resolve(name: str) -> str:
    """An exact gcode name costs one metadata call (0.06 s); only a stem or 3MF name pays for the
    whole-folder list (434 files, 5-6 s, no paging in Moonraker)."""
    if name.lower().endswith(".gcode"):
        try:
            api("/server/files/metadata?filename=" + urllib.parse.quote(name), timeout=30)
            return name
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
    return pick_gcode(name, api("/server/files/list?root=gcodes", timeout=60), running_file())


def read_job(name: str) -> Job:
    meta = api("/server/files/metadata?filename=" + urllib.parse.quote(name), timeout=30)
    return Job(name, meta.get("filament_type", "?"), float(meta.get("first_layer_bed_temp", 0)), float(meta.get("object_height", 0)), toolchanges(name), float(meta.get("chamber_temp") or 0),
               float(meta.get("estimated_time") or 0), float(meta.get("filament_total") or 0))


def material_of(name: str) -> str | None:
    """The job's filament type, or None when the printer does not say; for the vent, which must never fail a start."""
    try:
        return api("/server/files/metadata?filename=" + urllib.parse.quote(name), timeout=30).get("filament_type")
    except (OSError, ValueError, AttributeError):
        return None


def on_printer(cmd: str, timeout: float = 60) -> str:
    """Run a shell command on the printer. Reads and edits gcode on its own disk: the web front end
    gives 504 or times out on a whole-file download a few seconds after an upload."""
    r = subprocess.run([*SSH, cmd], capture_output=True, text=True, timeout=timeout)
    if r.returncode > 1:  # grep's 1 is "no match"
        raise Refused(f"ssh to the printer failed ({r.returncode}): {r.stderr.strip().splitlines()[-1:]}")
    return r.stdout


def toolchanges(name: str) -> list[str]:
    """The first three tool-change lines (``T0`` and the like) in the file on the printer."""
    out = on_printer(f"grep -n -m 3 '^T[0-9]' {shlex.quote(GCODES + '/' + name)}")
    return [f"line {ln.replace(':', ' ', 1)}" for ln in out.splitlines()]


def read_patches() -> dict[str, int] | None:
    cmd = "; ".join(f"echo $(grep -cF -- {shlex.quote(m)} {shlex.quote(f)} 2>/dev/null)" for f, m in PATCHES.values())
    try:
        out = subprocess.run([*SSH, cmd], capture_output=True, text=True, timeout=30, check=True).stdout.split("\n")
    except (OSError, subprocess.SubprocessError):
        return None
    return {name: int(v or 0) for name, v in zip(PATCHES, out)}


def age_check(name: str) -> Check:
    """WARN when the model changed shape after this gcode was sliced; never a FAIL (gcodeage)."""
    try:
        header = on_printer(f"head -c 400 {shlex.quote(GCODES + '/' + name)}", timeout=30)
        level, text = gcodeage.verdict(name, header, ROOT)
    except (Refused, OSError, subprocess.SubprocessError) as e:
        level, text = "WARN", f"gcode age unchecked: {e}"
    return Check(level, text)


def asks_checks(timeout: float = ASKS_TIMEOUT) -> list[Check]:
    """One WARN per unseen ask (asks, mark-brannan/claude docs/asks.md); never a FAIL, never blocks."""
    asks = shutil.which("asks") or str(Path.home() / ".claude/bin/asks")
    try:
        r = subprocess.run([asks, "--repo", ASKS_REPO, "--unseen"], capture_output=True, text=True, timeout=timeout)
        if r.returncode != 0:
            raise OSError(f"exit {r.returncode}")
    except (OSError, subprocess.SubprocessError):
        return [Check("WARN", "asks not available on this host; unseen asks not checked")]
    out = []
    for line in r.stdout.splitlines():
        _id, days, title = (line.split("\t", 2) + ["", ""])[:3]
        if title:
            out.append(Check("WARN", f"ask unseen {days} days: {title}"))
    return out


def report(checks: list[Check]) -> int:
    for ch in checks:
        print(f"  {ch.level:4s}  {ch.text}" + (f"   fix: {ch.fix.splitlines()[0]}..." if ch.level == "FAIL" and ch.fix else ""))
    fails = sum(ch.level == "FAIL" for ch in checks)
    warns = sum(ch.level == "WARN" for ch in checks)
    print(f"preflight {'FAIL (' + str(fails) + ')' if fails else 'PASS'}" + (f", {warns} WARN above" if warns else ""))
    return 1 if fails else 0


def feed_gcode(cfs: bool) -> str:
    return "BOX_ENABLE_CFS_PRINT ENABLE=1" if cfs else "BOX_ENABLE_CFS_PRINT ENABLE=0\nSET_FILAMENT_SENSOR SENSOR=filament_sensor ENABLE=1"


def preflight(a: argparse.Namespace, fix: bool | None = None) -> int:
    job = read_job(a.file)
    defaults(a, job)
    macros = {o.split(" ", 1)[1] for o in api("/printer/objects/list")["objects"] if o.startswith("gcode_macro ")}
    patches = read_patches()
    print(f"preflight  {a.file}")
    extra = [age_check(a.file), *asks_checks()]
    checks = job_checks(fetch(OBJECTS), job, a.plate, a.vents, a.cfs, macros, patches) + extra
    fixes = [ch.fix for ch in checks if ch.level == "FAIL" and ch.fix]
    strip = bool(job.toolchanges) and not a.cfs
    if not ((a.fix if fix is None else fix) and (fixes or strip)):
        return report(checks)
    for f in fixes:
        print(f"  sent  {f.replace(chr(10), ' / ')}")
        gcode(f)
    if strip:
        restrip(a.file)
        print("  sent  tool changes stripped from the file on the printer")
        job = read_job(a.file)
    return report(job_checks(fetch(OBJECTS), job, a.plate, a.vents, a.cfs, macros, patches) + extra)


def started(st: dict, name: str) -> bool:
    ps = st["print_stats"]
    return ps["state"] == "printing" and ps.get("filename") == name


ANDON = Path(os.environ.get("ANDON_STATE", Path.home() / ".local/state/andon")) / "pulled"


def andon_pulled(verb: str) -> bool:
    """The andon cord (`andon pull`, ~/.claude/bin/andon) stays pulled until the user resets it: nothing starts, heats or restarts."""
    if ANDON.exists():
        print(f"{verb} refused: andon cord pulled {ANDON.read_text().split()[0]}; only the user resets it (andon reset)")
        return True
    if stop.pulled():
        print(f"{verb} refused: shop stop pulled {stop.pulled()}; only the user resets it (shop stop reset)")
        return True
    return False


def bed_ok(confirmed: bool, unattended: bool = False) -> bool:
    """Look at the bed before the bed or nozzle moves, and assume it is set up (owner, 2026-12-05).
    CLEAR or UNSURE passes. NOT CLEAR passes only on the user's word after seeing the frame (--bed-confirmed);
    unattended, it never does."""
    v, looks = bedclear.live()
    frames = ", ".join(str(lk.frame) for lk in looks if lk.frame) or "none"
    views = ", ".join(lk.cam.live for lk in looks if lk.cam.live)
    seen = f"{v.line()}; frames {frames}; live view {views}"
    if v.state == bedclear.NOT_CLEAR and (unattended or not confirmed):
        why = "unattended restart" if unattended else "send the user the frame; only their yes (--bed-confirmed) starts it"
        print(f"start refused: the bed reads NOT CLEAR ({why}): bed {seen}")
        return False
    print(f"  bed  {seen}")
    if confirmed and not unattended:  # the user has said this bed is clear: the free look's references
        bedclear.remember(looks)
    return True


def defaults(a: argparse.Namespace, job) -> None:
    """Assume the printer is set up for the job: the epoxy plate, vents as the material wants them."""
    a.plate = a.plate or "epoxy"
    a.vents = a.vents or ("closed" if job.high_temp else "open")


def start(a: argparse.Namespace, unattended: bool = False) -> int:
    if andon_pulled("start"):
        return 1
    if not bed_ok(getattr(a, "bed_confirmed", False), unattended):
        return 1
    if preflight(a, fix=True):
        print("start refused: preflight failed")
        return 1
    gcode(feed_gcode(a.cfs))  # the screen turns CFS printing back on when the printer goes idle
    if int(fetch(["box"])["box"].get("enable", -1)) != int(a.cfs):
        print("start refused: CFS setting did not hold; set the screen's CFS switch and retry")
        return 1
    try:
        api("/printer/print/start?filename=" + urllib.parse.quote(a.file), {})
    except TimeoutError:  # Moonraker answers late while the start mesh runs; the poll below decides
        print("  start request timed out; checking whether it is printing")
    for _ in range(12):
        time.sleep(5)
        if started(fetch(["print_stats"]), a.file):
            print(f"start  {a.file} printing")
            vent.at_start(material_of(a.file))
            return 0
    print(f"start FAIL: {a.file} not printing 60 s after start")
    return 1


TOOLCHANGE = re.compile(rb"^T\d+\b")


def spool_gcode(data: bytes) -> bytes:
    """The file without its tool-change lines: on a spool job a ``T0`` sends the feed to the CFS."""
    return b"".join(ln for ln in data.splitlines(keepends=True) if not TOOLCHANGE.match(ln))


def put(name: str, data: bytes) -> None:
    boundary = "shopwatch" + str(time.time_ns())
    body = (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{name}"\r\n'
            f"Content-Type: application/octet-stream\r\n\r\n").encode() + data + f"\r\n--{boundary}--\r\n".encode()
    req = urllib.request.Request(f"{URL}/server/files/upload", data=body, headers={
        "X-Api-Key": _key(), "Content-Type": f"multipart/form-data; boundary={boundary}"})
    with urllib.request.urlopen(req, timeout=120) as r:
        r.read()


def restrip(name: str) -> None:
    """Strip the tool changes from the copy already on the printer."""
    on_printer(f"sed -i '/^T[0-9]/d' {shlex.quote(GCODES + '/' + name)}")
    api("/server/files/metascan?filename=" + urllib.parse.quote(name), {}, timeout=60)  # the edit drops Moonraker's metadata


def upload(a: argparse.Namespace) -> int:
    src = Path(a.file)
    data = src.read_bytes()
    if not a.cfs:
        data = spool_gcode(data)
    put(src.name, data)
    print(f"upload {src.name}: {len(data)} bytes" + ("" if a.cfs else ", tool changes stripped for the spool"))
    return 0


def soak(a: argparse.Namespace) -> int:
    if andon_pulled("soak"):
        return 1
    st = fetch(OBJECTS)
    if st["print_stats"]["state"] in ("printing", "paused"):
        print("soak FAIL: a job is running")
        return 1
    job = None if a.bed is not None and a.chamber is not None else read_job(a.file)
    if job and a.chamber is None and not job.high_temp:
        print(f"soak skipped: {job.material} prints with no chamber soak")
        return 0
    bed = a.bed if a.bed is not None else job.bed
    chamber = a.chamber if a.chamber is not None else (job.chamber or DEFAULT_CHAMBER)
    if chamber > MAX_CHAMBER:
        print(f"soak FAIL: chamber {chamber:.0f} over {MAX_CHAMBER} C; pass --chamber to set it")
        return 1
    rated = PLATES[a.plate]
    if rated is not None and bed > rated and not a.over_rating:
        print(f"soak FAIL: bed {bed:.0f} over the {a.plate} plate's {rated} C rating; --over-rating to accept")
        return 1
    hold = int(st["gcode_macro _HEAT_HOLD_VARS"]["hold_min"])
    s = Soak(bed, chamber, (hold - 10) * 60, a.bed_min)
    print(f"soak  bed {bed:.0f}  chamber {chamber:.0f}  hold {hold} min  pass: chamber >= {chamber - s.chamber_band:.0f} C, bed {a.bed_min:.0f} min at target", flush=True)
    holding = st["heater_bed"]["target"] >= bed - 0.5 and st["heater_generic chamber_heater"]["target"] >= chamber - 0.5
    hot = False
    try:
        hist = api("/server/temperature_store", timeout=30)
        b0 = hist["heater_bed"]
        if holding:
            s.seed(b0["temperatures"], b0["targets"])
        hot = a.bed_min <= BED_MIN and s.already_hot(b0["temperatures"], hist["temperature_sensor chamber_temp"]["temperatures"])
    except (OSError, ValueError, KeyError, TypeError) as e:
        print(f"soak  no usable temperature history ({type(e).__name__}: {e}); nothing credited beyond {s.held_min(0):.0f} min", flush=True)
    if holding:  # a second HEAT_HOLD would restart its timer
        print(f"soak  already holding; bed at target {s.held_min(0):.0f} min already", flush=True)
    else:
        gcode(f"HEAT_HOLD BED={bed:.0f} CHAMBER={chamber:.0f}")
    if hot:  # credit the bed's wait only: the look below still wants heaters on, bed in band and chamber warm
        s.since = -a.bed_min * 60
        print("soak  already hot: bed and chamber hot all through the history read; passes at the first look that still reads hot", flush=True)
    t0, last = time.monotonic(), -1
    while True:
        time.sleep(a.poll)
        t = time.monotonic() - t0
        st = fetch(OBJECTS)
        verdict = s.update(t, st)
        if verdict or int(t // 300) != last:
            last = int(t // 300)
            b, ch = st["heater_bed"], st["temperature_sensor chamber_temp"]
            print(f"  {t / 60:4.0f}m  bed {b['temperature']:.1f}/{b['target']:.0f}  chamber {ch['temperature']:.1f}  at target {s.held_min(t):.0f}m", flush=True)
        if verdict:
            print(f"soak {verdict} at {t / 60:.0f}m", flush=True)
            return 0 if verdict == "PASS" else 1


def frame(a: argparse.Namespace) -> int:
    # Frame n is the state after layer n-1 (printer notes, Camera); decoded on the printer, which has ffmpeg.
    src = "/mnt/UDISK/timelapse/main_output.h264"
    # rm first: a frame not yet encoded writes nothing and exits 0, and cat would send the last job's frame.
    cmd = f"rm -f /tmp/watch.jpg && ffmpeg -v error -i {src} -vf 'select=eq(n\\,{a.layer + 1})' -frames:v 1 -y /tmp/watch.jpg && cat /tmp/watch.jpg"
    r = subprocess.run([*SSH, cmd], capture_output=True, timeout=120)
    if r.returncode or not r.stdout.startswith(b"\xff\xd8"):
        print(f"frame FAIL: no frame after layer {a.layer} ({r.stderr.decode(errors='replace').strip()[-200:]})")
        return 1
    with open(a.out, "wb") as f:
        f.write(r.stdout)
    print(f"frame  after layer {a.layer} -> {a.out}")
    return 0


CHECKPOINTS = (2, 10)  # first-layer adhesion; after these, frames come by print time
EVERY_MIN = 15  # print minutes at most between checkpoint frames
EVERY_LAYERS = 5  # least layer gap between checkpoint frames once layers 2 and 10 are framed (count // 10 above 50 layers): a short job ends inside EVERY_MIN
FRAME_SHARE = 0.05  # and at most this share of the job's estimated time: 3 frames in a 22 min job left a 15 min gap in which the part failed (2026-12-03)
TALL_LAYERS = 10  # most layers between checkpoint frames while a part over the tip ratio (footing.RATIO) is printing
SAME_HEIGHT = 0.25  # mm the kept 3MF and the job may differ in height, about a layer; more, and the 3MF was rebuilt since the slice
NOTE_S = 10  # seconds for the whole changed-shape note, ssh and git together: no watch runs meanwhile, so well under a 30 s poll; its git walk took 3.0 s at worst (2026-12-19), its ssh is unmeasured, so running out names the ssh's share
AFTER_MIN = 10  # minutes the watch goes on looking for a fault after the job ends: on 2026-12-03 a key559 shutdown came 5.5 min after watch DONE and sat ten hours unseen
DROPPED_SHARE = 0.97  # filament used under this share of the slicer's plan is named as part of the job not printed
WATCHED_KEEP = 10  # job ends kept in print-status.md's watched-jobs section, newest first
RECOVERABLE = ("key22", "key798", "key559", "key852")  # printer notes, Stalls and Heating
MAX_RECOVERIES = 2
WATCH_OBJECTS = ["webhooks", "print_stats", "virtual_sdcard", "gcode_move"]
KEY = re.compile(r"\bkey\d+\b")
CLOCKED = "clock "  # in a frames folder's job marker, before the earlier job's id


def frame_every(est_s: float) -> float:
    """Print seconds between checkpoint frames: ``EVERY_MIN`` minutes, or ``FRAME_SHARE`` of the job's
    estimated time when that is less, so a short job is not over between two frames."""
    return min(EVERY_MIN * 60.0, FRAME_SHARE * est_s) if est_s > 0 else EVERY_MIN * 60.0


def checkpoint_due(layer: int, done: set[int], elapsed: float = 0.0, count: int = 0, *, every: float = EVERY_MIN * 60,
                   tall: bool = False) -> int | None:
    """The checkpoint to frame at ``layer`` (frames trail by one), if newer than any done.

    Layers 2 and 10 always; after that the newest layer once ``elapsed`` print seconds since the
    last checkpoint frame reach ``every`` (``frame_every``), however many layers that spans, or once it
    is ``max(EVERY_LAYERS, count // 10)`` layers past the last, when the job's layer ``count`` is known (a 35-layer, 25 minute job got frames
    at 2 and 10 and then none: the print ended before the 15 minutes). While a part over the tip ratio is
    printing (``tall``) that gap is never more than ``TALL_LAYERS``."""
    newest, last = layer - 1, max(done, default=0)
    due = [c for c in CHECKPOINTS if last < c <= newest]
    if newest >= CHECKPOINTS[0] and elapsed >= every:
        due.append(newest)
    gaps = ([max(EVERY_LAYERS, count // 10)] if count else []) + ([TALL_LAYERS] if tall else [])
    if gaps and last >= CHECKPOINTS[-1] and newest - last >= min(gaps):
        due.append(newest)
    latest = max(due, default=None)
    return latest if latest is not None and latest > last else None


def reshaped(name: str) -> str:
    """Words for a kept 3MF that changed shape well after the job was sliced, '' when it did not or nobody can say.

    Takes ``NOTE_S`` at most, and says so when that runs out."""
    start, ssh = time.monotonic(), NOTE_S
    try:
        model = gcodeage.model_for(name, ROOT)
        if model is None:
            return ""
        sliced = gcodeage.sliced_at(on_printer(f"head -c 400 {shlex.quote(GCODES + '/' + name)}", timeout=NOTE_S))
        ssh = time.monotonic() - start
        change = gcodeage.last_change(model, ROOT, start + NOTE_S)
    except subprocess.TimeoutExpired:
        return f"{model.name}: not checked for a change since the slice, out of time ({NOTE_S} s, {ssh:.1f} of it the printer's ssh)"
    except Exception:  # noqa: BLE001: a note that can't be made never costs a tall part its frames
        return ""
    if sliced is None or change is None or change.when - sliced <= gcodeage.WITH_SLICE:
        return ""
    return (f"{model.name} changed shape {change.when:%Y-%m-%d %H:%M}, after this job was sliced {sliced:%Y-%m-%d %H:%M}: "
            "the part printing may stand on another foot than that 3MF's")


def tall_to(job: Job) -> float:
    """The height up to which a part over the tip ratio is printing, 0 when the job has none.

    The parts come from the kept 3MF the job was sliced from, judged as the slice guard judges them (``footing``).
    Prints the numbers the print log wants: each part over the ratio, else the one nearest it.
    Raises ``Refused`` when the job has no 3MF to judge it by."""
    from . import footing, threemf  # shapely and trimesh: only a watch pays for them

    model = gcodeage.model_for(job.file, ROOT)
    if model is None:
        raise Refused("no kept 3MF matches its name")
    placed = [(o, *(float(v) for v in o.mesh.bounds[:, 2])) for o in threemf.objects(model)]
    top = max(z1 for _, _, z1 in placed)
    if job.height and abs(top - job.height) > SAME_HEIGHT:
        raise Refused(f"{model.name} is {top:.1f} mm tall and the job {job.height:.1f}, so it is not the model this was sliced from")
    parts = []
    for o, z0, z1 in placed:
        if z0 <= footing.ON_BED:
            contact, height = footing.first_layer(o.mesh), z1 - z0
            foot = footing.mean_width(contact)
            parts.append((footing.tips(contact, height), height / foot if foot >= footing.LINE else float("inf"), height, foot, o.name))
    if not parts:
        raise Refused(f"nothing in {model.name} starts at the bed")
    over = [p for p in parts if p[0]]
    for tips, ratio, height, foot, name in over or [max(parts)]:
        stands = f"ratio {ratio:.2f}" if foot >= footing.LINE else "on an edge or at points, no ratio"
        print(f"  footing  {name}: {height:.1f} mm tall, mean foot {foot:.1f} mm, {stands} (limit {footing.RATIO})"
              + (f"; a frame about every {TALL_LAYERS} layers up to its top" if tips else ""), flush=True)
    return max((p[2] for p in over), default=0.0)


def tall_kept(job: Job, kept: Path | None) -> float | None:
    """``tall_to``, worked out once a job and kept in ``kept``: a 3MF rebuilt during the print changes nothing.

    None when the footing can't be read. No 3MF to judge by is kept as the job's answer; a read that failed any
    other way is tried once more, at the next frame. Whatever goes wrong is a printed line, never the end of the watch."""
    text = ""
    try:
        text = kept.read_text()
        if text == "none":
            return None
        if 0 <= float(text) <= (job.height or 1000) + SAME_HEIGHT:
            return float(text)
    except (AttributeError, OSError, ValueError):
        pass
    try:
        tall = tall_to(job)
        answer = str(tall)
    except Exception as e:  # noqa: BLE001: a running print is watched as usual whatever the 3MF holds
        tall = None
        answer = "none" if isinstance(e, Refused) or text == "retry" else "retry"
        print(f"  footing  not read: {e}; frames as usual" + ("; read once more at the next frame" if answer == "retry" else ""), flush=True)
    if kept:
        try:
            new = kept.with_name(kept.name + ".new")
            new.write_text(answer)
            new.replace(kept)  # whole or not at all
        except OSError as e:
            print(f"  footing  not kept: {e}; read again at the next frame", flush=True)
    return tall


def taper_pct(z: float, height: float, start: float = 60, end: int = 70) -> int:
    """Speed factor for a tall part: 100% up to ``start`` mm, falling linearly to ``end``% at the top."""
    if height <= start or z <= start:
        return 100
    return round(100 - (100 - end) * min(1.0, (z - start) / (height - start)))


def taper_due(z: float, height: float, speed_factor: float, layer: int, sent: int | None,
              start: float = 60, end: int = 70) -> int | None:
    """The M220 percentage to send now, or None. Nothing before layer 1: the start macro holds the g-code queue.

    A speed the user set at the printer (neither 100% nor the last one sent) wins: the taper stands down."""
    if layer < 1 or round(speed_factor * 100) != (100 if sent is None else sent):
        return None
    pct = taper_pct(z, height, start, end)
    return None if pct == round(speed_factor * 100) or pct == sent else pct


def fault_keys(st: dict, store: list[dict], since: float) -> list[str]:
    """Creality fault codes in the state messages and the console since ``since`` (epoch)."""
    text = [st["webhooks"].get("state_message", ""), st["print_stats"].get("message", "")]
    text += [e.get("message", "") for e in store if e.get("time", 0) > since]
    return sorted({k for t in text for k in KEY.findall(t)})


def layer_of(st: dict) -> int:
    sd, info = st.get("virtual_sdcard", {}), st["print_stats"].get("info") or {}
    return int(sd.get("layer") or info.get("current_layer") or 0)


def recoverable(keys: list[str], layer: int, recoveries: int) -> bool:
    return bool(keys) and layer < 1 and recoveries < MAX_RECOVERIES and all(k in RECOVERABLE for k in keys)


def restart_klipper() -> bool:
    """Restart Klipper over ssh; True once it is ready and still ready a minute later (printer notes, key798)."""
    subprocess.run([*SSH, "/etc/init.d/klipper restart"], capture_output=True, timeout=60)
    for _ in range(2):
        for _ in range(36):
            time.sleep(5)
            try:
                if fetch(["webhooks"])["webhooks"]["state"] == "ready":
                    break
            except OSError:
                pass
        else:
            return False
        time.sleep(60)
    return fetch(["webhooks"])["webhooks"]["state"] == "ready"


def running_file() -> str | None:
    ps = fetch(["print_stats"])["print_stats"]
    return ps.get("filename") if ps["state"] in ("printing", "paused") and ps.get("filename") else None


def job_id() -> str:
    """Moonraker's id for the newest job, '' when it cannot say."""
    try:
        jobs = api("/server/history/list?limit=1&order=desc").get("jobs") or []
    except OSError:
        return ""
    return str(jobs[0].get("job_id", "")) if jobs else ""


def fresh_frames(frames: Path, jid: str) -> None:
    """Forget an earlier job's checkpoints in a reused frames folder, or a reprint of the same file gets none."""
    marker = frames / "job"
    known = marker.read_text() if marker.exists() else None
    if not jid or known == jid:
        return
    if known is not None and known.startswith(CLOCKED):  # the print clock already forgot the earlier job's frames
        if jid == known.removeprefix(CLOCKED):
            return  # that job's id again: the printer's history has not caught up
    else:
        forget_frames(frames)
    marker.write_text(jid)


def forget_by_clock(frames: Path) -> None:
    """Forget frames the print clock shows are an earlier job's, keeping that job's id so it is not taken for this one's."""
    forget_frames(frames)
    marker = frames / "job"
    known = marker.read_text() if marker.exists() else ""
    if not known.startswith(CLOCKED):
        marker.write_text(CLOCKED + known)


def forget_frames(frames: Path) -> None:
    for f in [*frames.glob("layer-*.jpg"), frames / "last-duration", frames / "tall-to", frames / "final.jpg"]:
        f.unlink(missing_ok=True)


END_OBJECTS = ["webhooks", "print_stats", "toolhead", "exclude_object"]
STATUS = ROOT / "print-status.md"
WATCHED = "## Watched jobs"
WATCHED_INTRO = (f"What `shop watch` saw at each watched job's end and just after, newest first, the last {WATCHED_KEEP}: "
                 "the printer's own word and the camera's last frame. A model's reading of that frame is marked as one; "
                 "no person has looked at the part yet.")


def fault_words(st: dict, keys: list[str]) -> str:
    """A fault in plain words: its codes, and Klipper's state and message when Klipper is not ready."""
    web = st["webhooks"]
    msg = " ".join((web.get("state_message") or st["print_stats"].get("message") or "").split())[:160]
    codes = ", ".join(keys)
    if web["state"] != "ready":
        return f"Klipper {web['state']}" + (f" ({codes})" if codes else "") + (f": {msg}" if msg else "")
    return f"{codes} in the printer's console, Klipper still ready"


def caption(verdict: str) -> str:
    """The judge's line as a caption: a HIDDEN reply reads "part hidden", so a frame with the toolhead over the
    part is never taken for a look at it."""
    return "part hidden" + verdict[len("HIDDEN"):] if verdict.upper().startswith("HIDDEN") else verdict


def end_words(job: Job, ended: str, layer: int, st: dict | None, watch: str, final: str, look: str = "", shot: int = 0) -> str:
    """What a watched job's end left behind, in plain words: what the printer said, any fault after, what was
    dropped from the job, where the bed is, and the final frame."""
    st = st or {}
    said = "said the job was complete" if ended == "complete" else "went to standby with no job loaded"
    out = [f"{job.file}: the printer {said} at layer {layer}.", watch]
    dropped = list((st.get("exclude_object") or {}).get("excluded_objects") or [])
    if dropped:
        out.append(f"Dropped from the job: {', '.join(map(str, dropped))}.")
    used = float((st.get("print_stats") or {}).get("filament_used") or 0)
    if job.filament_mm and used and used < DROPPED_SHARE * job.filament_mm:
        out.append(f"It used {used:.0f} of the {job.filament_mm:.0f} mm of filament the slicer planned: "
                   f"{1 - used / job.filament_mm:.0%} of the planned filament was never laid down.")
    bed = bed_words(st["toolhead"]) if st.get("toolhead") else "bed position not read"
    out.append(bed[0].upper() + bed[1:] + ".")
    if final:
        after = f" after layer {shot}" + (f" of {layer}" if shot != layer else "") if shot else ""
        out.append(f"Final frame{after}: {final}" + (f"; the model reads it as: {caption(look)}." if look else ", not yet looked at."))
    else:
        out.append("No final frame: the camera gave none.")
    return " ".join(" ".join(out).split())


def record_end(path: Path, entry: str) -> bool:
    """Put ``entry`` first in print-status.md's watched-jobs section, keeping ``WATCHED_KEEP``. The section goes
    above the deferred list, which the print-status report reads to the file's end. False when there is no file."""
    try:
        text = path.read_text()
    except OSError:
        return False
    lines = text.splitlines()
    old: list[str] = []
    if WATCHED in lines:
        i = lines.index(WATCHED)
        j = next((k for k in range(i + 1, len(lines)) if lines[k].startswith("## ")), len(lines))
        old = [ln for ln in lines[i + 1:j] if ln.startswith("- ")]
        del lines[i:j]
    else:
        i = next((k for k, ln in enumerate(lines) if ln.startswith("## Indefinitely deferred")), len(lines))
    block = [WATCHED, "", WATCHED_INTRO, "", f"- {entry}", *old[:WATCHED_KEEP - 1], ""]
    if i and lines[i - 1].strip():
        block.insert(0, "")
    lines[i:i] = block
    path.write_text("\n".join(lines).rstrip("\n") + "\n")
    return True


def grab_final(final: Path, layers: tuple[int, ...]) -> int:
    """The first of ``layers`` the camera has a frame after, written to ``final``; 0 when it has none."""
    return next((n for n in layers if n > 0 and frame(argparse.Namespace(layer=n, out=str(final))) == 0), 0)


def end_of_job(a: argparse.Namespace, job: Job, frames: Path, ended: str, layer: int, since: float | None) -> int:
    """After the printer says the job is over: a final frame, a watch for a fault for ``--after-min`` minutes, then
    the bed, Klipper's state and anything dropped from the job, written to print-status.md. Exit 3, or 1 on a fault."""
    t0 = time.monotonic()
    final = frames / "final.jpg"
    # the last layer's frame, or for now the one before: at "complete" the encoder may not yet have written the last
    shot = grab_final(final, (layer, layer - 1))
    window = max(0.0, getattr(a, "after_min", AFTER_MIN)) * 60
    st, fault, watch, misses, other = None, "", "", 0, False
    while True:
        try:
            now = fetch(END_OBJECTS)
            store = api("/server/gcode_store?count=100")["gcode_store"]
        except OSError as e:
            misses += 1
            if misses >= 10:
                fault = f"the printer stopped answering ({e})"
                break
        else:
            if now["print_stats"]["state"] in ("printing", "paused"):  # its state and faults are the new job's, not this one's
                watch = f"Another job started {(time.monotonic() - t0) / 60:.1f} min after the end; the watch stopped there."
                other = True
                break
            st, misses = now, 0
            keys = fault_keys(st, store, since or 0)
            if keys or st["webhooks"]["state"] != "ready":
                fault = fault_words(st, keys)
                break
        if time.monotonic() - t0 >= window:
            break
        time.sleep(a.poll)
    mins = (time.monotonic() - t0) / 60
    if fault:
        down = st is not None and st["webhooks"]["state"] != "ready"
        watch = f"{mins:.1f} min after the end, a fault: {fault}." + (" The printer is in a fault now." if down else "")
    elif not watch:
        watch = f"No fault in the {mins:.0f} min watched after the end." if window else "No fault at the end; not watched after it (--after-min 0)."
    if shot != layer and not other:  # once more for the last layer's own frame; a new job's timelapse is not this one's
        shot = grab_final(final, (layer,)) or shot
    look = ""
    if shot and getattr(a, "judge_final", False):
        look, a.end_cost = judge(str(final), shot, layer)
    words = end_words(job, ended, layer, st, watch, str(final) if shot else "", look, shot)
    print(f"watch END: {words}", flush=True)
    if record_end(STATUS, f"{dt.datetime.now():%Y-%m-%d %H:%M}, {words}"):
        print(f"  written to {STATUS}")
    else:
        print(f"  not written: no {STATUS}")
    return 1 if fault else 3


def next_(a: argparse.Namespace) -> int:
    a.file = running_file()
    if a.file is None:
        print("watch FAULT: no job is printing")
        return 1
    print(f"watching {a.file}")
    frames = Path(a.frames or Path.home() / ".local/state/print-watch" / Path(a.file).stem)
    frames.mkdir(parents=True, exist_ok=True)
    jid = job_id()
    fresh_frames(frames, jid)
    done = {int(f.stem.split("-")[1]) for f in frames.glob("layer-*.jpg")}
    rec_file = frames / "recoveries"
    at_file = frames / "last-duration"  # print_duration at the last checkpoint frame
    at = float(at_file.read_text()) if at_file.exists() else 0.0
    recoveries = int(rec_file.read_text()) if rec_file.exists() else 0
    job = read_job(a.file)
    height = job.height
    tall_file = frames / "tall-to" if jid else None  # no id, no telling whose answer a kept one is
    tall, read = None, False  # read from layer 1 on: nothing optional holds up the watch for a fault before it
    since, sent, stall, misses, last = None, None, (None, time.monotonic()), 0, 0
    while True:
        try:
            st = fetch(WATCH_OBJECTS)
            store = api("/server/gcode_store?count=100")["gcode_store"]
        except OSError as e:
            misses += 1
            if misses >= 10:
                print(f"watch FAULT: printer unreachable for {misses} polls ({e})")
                return 1
            time.sleep(a.poll)
            continue
        misses = 0
        if since is None:  # the printer's clock, not ours: only console lines after this call count
            since = max((e.get("time", 0) for e in store), default=0)
        ps, layer = st["print_stats"], layer_of(st)
        last = max(layer, last)  # the printer zeroes the layer on completion
        if ps.get("filename") and ps["filename"] != a.file:
            print(f"watch FAULT: the printer is on {ps['filename']}, not {a.file}")
            return 1
        keys = fault_keys(st, store, since)
        dead = st["webhooks"]["state"] != "ready" or ps["state"] in ("error", "paused", "cancelled")
        pos = st["virtual_sdcard"].get("file_position")
        if pos != stall[0]:
            stall = (pos, time.monotonic())
        stalled = layer < 1 and ps["state"] == "printing" and time.monotonic() - stall[1] > a.stall_min * 60
        if keys or dead or stalled:
            why = ", ".join(keys) or (f"stalled {a.stall_min:.0f} min before layer 1" if stalled else f"Klipper {st['webhooks']['state']}, job {ps['state']}")
            if not recoverable(keys, layer, recoveries):
                print(f"watch FAULT at layer {layer}: {why}; {st['webhooks'].get('state_message', '').strip()[:160]}")
                return 1
            if andon_pulled(f"watch FAULT at layer {layer}: {why}; restart"):
                return 1
            recoveries += 1
            rec_file.write_text(str(recoveries))
            print(f"watch RECOVER {recoveries}/{MAX_RECOVERIES}: {why} before layer 1; restarting Klipper and the job", flush=True)
            if not restart_klipper():
                print("watch FAULT: Klipper not ready after restart")
                return 1
            if start(a, unattended=True):  # a home that stalled on a part looks like a stall: the bed is looked at again
                print("watch FAULT: job did not restart")
                return 1
            since, sent, stall = None, None, (None, time.monotonic())
            continue
        if ps["state"] == "complete" or (ps["state"] == "standby" and not ps.get("filename")):
            print(f"watch DONE: job {ps['state']} at layer {last}", flush=True)
            vent.at_end(job.material, hold=job.bed >= HOLD_BED)
            # a watch begun after the last layer never saw one: the job's own count stands in
            return end_of_job(a, job, frames, ps["state"], last or int(st["virtual_sdcard"].get("layer_count") or 0), since)
        if a.taper and ps["state"] == "printing":
            pct = taper_due(st["gcode_move"]["gcode_position"][2], height, st["gcode_move"]["speed_factor"], layer, sent,
                            a.taper_from, a.taper_to)
            if pct is not None:
                try:
                    gcode(f"M220 S{pct}")
                except OSError as e:  # a busy g-code queue times the front end out (504); the next poll tries again
                    print(f"  taper  M220 S{pct} not sent ({e}); retrying", flush=True)
                else:
                    sent = pct
                    print(f"  taper  Z {st['gcode_move']['gcode_position'][2]:.1f} of {height:.1f}: speed {pct}%", flush=True)
        dur = float(ps.get("print_duration") or 0)
        if dur < at:  # a job's print clock only runs forward: these are an earlier job's frames, whatever id came back
            forget_by_clock(frames)
            done, at = set(), 0.0
        if not read and layer >= 1:
            tall, read = tall_kept(job, tall_file), True
            continue  # it can take 11 s, the libraries' first load (2026-12-20): look for a fault again before the frame
        c = checkpoint_due(layer, done, dur - at, int(st["virtual_sdcard"].get("layer_count") or 0), every=frame_every(job.est_s),
                           tall=bool(tall) and st["gcode_move"]["gcode_position"][2] <= tall)
        if c is not None:
            out = frames / f"layer-{c:04d}.jpg"
            if frame(argparse.Namespace(layer=c, out=str(out))) == 0:
                at_file.write_text(str(dur))
                print(f"watch CHECKPOINT layer {c} of {st['virtual_sdcard'].get('layer_count', '?')}: {out}", flush=True)
                a.last_frame = (c, out, int(st["virtual_sdcard"].get("layer_count") or 0))
                changed = "" if done or tall is None else reshaped(a.file)  # after the job's first frame, once; no footing read, nothing to doubt
                if changed:
                    print(f"  footing  {changed}", flush=True)
                return 0
        time.sleep(a.poll)


JUDGE = ("a camera frame of a PETG 3D print on a bed, after layer {layer} of {count}. "
         "Reply with one line only: OK, or PROBLEM: <reason> for spaghetti, a part detached or lifted, "
         "a blob on the nozzle, or an empty bed, or HIDDEN: <what shows> when the toolhead covers the part.")


def judge(path: str, layer: int, count: int | str) -> tuple[str, float]:
    """A cheap model's one-line verdict on a frame, and what the call cost in dollars."""
    line, cost = bedclear.look(path, JUDGE.format(layer=int(layer), count=int(count)))
    return line or "UNCHECKED: the judge gave no answer", cost


def run(a: argparse.Namespace) -> int:
    """Watch to the end, a model looking at each frame. With a file, start it unless it is already printing; without, watch what is printing."""
    if a.file is None and running_file() is None:
        print("run FAIL: nothing is printing; give a file to start one")
        return 1
    if a.file is not None and running_file() != a.file and start(a):
        return 1
    spent = 0.0
    a.judge_final = True  # the end of job's last frame gets the same look
    while True:
        rc = next_(a)
        if rc == 0:
            layer, out, count = a.last_frame
            verdict, cost = judge(str(out), layer, count)
            spent += cost
            bell = "\a" if not verdict.startswith("OK") else ""
            print(f"{bell}watch VERDICT layer {layer}: {caption(verdict)}  (judge ${cost:.4f}, ${spent:.4f} so far)", flush=True)
            continue
        spent += getattr(a, "end_cost", 0.0)
        print("\a" + f"watch ended: {'DONE' if rc == 3 else 'FAULT'}; the print is left as it is; judge cost ${spent:.4f}", flush=True)
        return 0 if rc == 3 else rc


COMMANDS = ("preflight", "start", "next", "run", "soak", "upload", "frame", "-h", "--help")


def main(argv: list[str]) -> int:
    if not argv or argv[0] not in COMMANDS:  # `shop watch [file]` is `run`
        argv = ["run", *argv]
    p = argparse.ArgumentParser(prog="shop watch", allow_abbrev=False)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("preflight", "start", "next", "run"):
        pf = sub.add_parser(name, allow_abbrev=False)  # a shortened flag is never taken for the confirmation
        watching = name == "next"  # a running job needs them only for a pre-layer-1 restart
        if not watching:  # next watches whatever is printing
            pf.add_argument("file", **({"nargs": "?"} if name == "run" else {}))
        pf.add_argument("--plate", choices=PLATES, help="default: epoxy, assumed on the printer")
        pf.add_argument("--vents", choices=("closed", "open"), help="default: closed for ASA/ABS, open otherwise; assumed set")
        pf.add_argument("--cfs", action="store_true", help="feed from the CFS; default is the spool")
        pf.add_argument("--fix", action="store_true", help="send the fixes the failed checks name, then re-check")
        if name in ("start", "run"):
            pf.add_argument("--bed-confirmed", action="store_true",
                            help="the user has seen this session's bed frame and the live view and said the bed is clear")
        if name in ("next", "run"):
            pf.add_argument("--frames", help="where frames go; default ~/.local/state/print-watch/<file stem>")
            pf.add_argument("--no-taper", dest="taper", action="store_false")
            pf.add_argument("--taper-from", type=float, default=60, help="mm where the speed taper starts")
            pf.add_argument("--taper-to", type=int, default=70, help="speed %% at the part's top")
            pf.add_argument("--poll", type=float, default=30)
            pf.add_argument("--stall-min", type=float, default=20, help="minutes at one file position before layer 1")
            pf.add_argument("--after-min", type=float, default=AFTER_MIN, help="minutes to watch for a fault after the job ends")
    sk = sub.add_parser("soak")
    sk.add_argument("file")
    sk.add_argument("--plate", default="epoxy", choices=PLATES)
    sk.add_argument("--over-rating", action="store_true", help="accept a bed above the plate's rating")
    sk.add_argument("--bed", type=float, help="default: the file's first-layer bed temperature")
    sk.add_argument("--chamber", type=float, help=f"default: the file's chamber temperature, else {DEFAULT_CHAMBER}")
    sk.add_argument("--bed-min", type=float, default=BED_MIN)
    sk.add_argument("--poll", type=float, default=30)
    up = sub.add_parser("upload")
    up.add_argument("file")
    up.add_argument("--cfs", action="store_true", help="keep tool changes for a CFS job")
    fr = sub.add_parser("frame")
    fr.add_argument("layer", type=int)
    fr.add_argument("out")
    a = p.parse_args(argv)
    try:
        if a.cmd in ("preflight", "start", "run", "soak") and a.file is not None:
            a.file = resolve(a.file)
        return {"preflight": preflight, "upload": upload, "start": start, "run": run, "soak": soak, "frame": frame, "next": next_}[a.cmd](a)
    except Refused as e:
        print(f"watch {a.cmd}: {e}")
        return 1
    except urllib.error.HTTPError as e:
        print(f"watch {a.cmd}: the printer said {e.code} to {e.url.split('?')[0].removeprefix(URL)}: {e.reason}")
        return 1
    except (urllib.error.URLError, TimeoutError, ConnectionError, subprocess.TimeoutExpired) as e:
        why = getattr(e, "reason", e)
        if isinstance(e, (TimeoutError, subprocess.TimeoutExpired)) or isinstance(why, TimeoutError):
            print(f"watch {a.cmd}: a request to the printer at {URL} timed out ({why}) on {where(e)}; it may be up but busy, so retry before checking the network")
        else:
            print(f"watch {a.cmd}: cannot reach the printer at {URL} ({why}); is it on and on the network?")
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
