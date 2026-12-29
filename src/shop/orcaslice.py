"""Slice a model 3MF headless with a shared profile, or the resolved settings of a saved OrcaSlicer project.

    shop slice <asa|asa-cf|settings.3mf> <model.3mf> <outdir> [--bed "Textured PEI Plate"] [--arrange auto|0|1] [--tip-ok "<words>"]

The CLI cannot resolve a preset's ``inherits`` from the packed system bundles, so it can't use a
user preset file directly. A project 3MF saved from the GUI carries every setting already
resolved; this grafts that project's settings onto the model, slices it, and leaves in
``<outdir>``. A shared profile is the same settings kept as ``profiles/<name>.json``:

* ``<model name>.3mf``: Orca's own project export, with the grafted settings put back verbatim
  (the export truncates ``inherits_group``, and Orca then refuses its own file). Given the
  project's ``out/`` as ``<outdir>``, this replaces the bare model, and ``shop build`` keeps it;
* ``<model stem>.gcode``: plate 1's g-code; its header lines are printed to check before upload,
  then a quote: its grams, cost at the filament profile's price, and estimated time, then every bridge
  region with its Z and x/y extent (``shop.bridges``); one longer than ~10 mm comes back as a warning.

Then the kept 3MF is sliced again as ``shop build`` would (``shop.orcacheck``) and Orca's warnings
printed, with any floating island in the g-code (``shop.floating``).
A part taller than ``footing.RATIO`` times its mean foot, with no full brim (Orca's outer
brim, or a modelled one hugging its first-layer outline), is refused: exit 1, its g-code deleted,
unless ``--tip-ok "<the user's words, date>"``. ASA and ABS have their part fan capped at ``FAN_CAP``
percent, whatever the borrowed project says (best-practices.md, Part fan); the fan is read back from the
g-code, and a slice over the cap is refused with nothing kept. Orca runs in a throwaway directory with its own ``--datadir``, so it never touches a GUI's
config. ``--arrange auto`` arranges a one-object model with no placement (a 3MF straight from ``shop build``),
keeps the placement of one that has it (any ``shop plate``), and refuses a model of several objects with
none: Orca arranges each object on its own, and a modelled brim or fin lands away from its part.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from . import bridges, footing, ledger, orcacheck

PROFILES = Path(__file__).resolve().parents[2] / "profiles"
PROFILE_HELP = {
    "asa": "ASA, from the 2026-12-10 wire spool holder, but the part fan at the shop's cap of 30; that print ran at 80",
    "asa-cf": "ASA-CF, from one print only, the 2026-11-29 heater-fan box",
}

SETTINGS = "Metadata/project_settings.config"
ITEM = re.compile(r"<item\b[^>]*>")
CHECK = ("printer_settings_id", "print_settings_id", "filament_settings_id", "filament_type",
         "curr_bed_type", "brim_type", "brim_width", "layer_height", "nozzle_temperature =", "total filament used [g]")
# ASA and ABS curl and split between layers in a strong draught; a small plate runs at fan_max_speed on every
# layer, since fan_cooling_layer_time catches them all. Borrowed, pencil (best-practices.md, Part fan).
FAN_CAP = 30
FAN_CAPPED = ("ASA", "ABS")
FAN_KEYS = ("fan_max_speed", "fan_min_speed", "overhang_fan_speed")
OVERRIDES = "different_settings_to_system"  # [process, one per filament, printer], each "key;key"


def cap_fan(settings: dict) -> list[str]:
    """Cap the part fan in place for each ASA or ABS filament; returns what changed, as ``key a -> b``.

    Each capped key is also listed as that filament's override: where the model 3MF was sliced before,
    Orca puts every unlisted value back to its preset's, and the fan ran at 80.
    """
    hot = [t in FAN_CAPPED for t in settings.get("filament_type", [])]
    changed = []
    for k in FAN_KEYS:
        v = settings.get(k)
        if not isinstance(v, list):
            continue
        new = [f"{min(float(x), FAN_CAP):g}" if i < len(hot) and hot[i] else x for i, x in enumerate(v)]
        if new != v:
            settings[k] = new
            changed.append(f"{k} {','.join(v)} -> {','.join(new)}")
    listed = settings.get(OVERRIDES)
    if isinstance(listed, list):
        for i, capped in enumerate(hot, start=1):
            if capped and i < len(listed):
                keys = [k for k in listed[i].split(";") if k]
                listed[i] = ";".join(keys + [k for k in FAN_KEYS if k in settings and k not in keys])
    return changed


def fan_over(gcode: Path) -> list[str]:
    """Each ASA or ABS fan value over the cap in the g-code's own settings lines, or not readable there."""
    found = {}
    with gcode.open(errors="replace") as f:
        for line in f:
            if line.startswith("; "):
                key, eq, value = line[2:].partition(" = ")
                if eq and key in ("filament_type", *FAN_KEYS):
                    found[key] = value.strip()
    if "filament_type" not in found:
        return ["filament_type not found"]
    hot = [t in FAN_CAPPED for t in found["filament_type"].split(";")]
    over = []
    for k in FAN_KEYS if any(hot) else ():
        values = found[k].split(",") if k in found else []
        if len(values) != len(hot):
            over.append(f"{k} not found")
        for v, h in zip(values, hot):
            try:
                ok = not h or float(v) <= FAN_CAP
            except ValueError:
                ok = False
            if not ok:
                over.append(f"{k} {v}")
    return over


def settings_source(arg: str) -> Path:
    """A shared profile's file for its name, else ``arg`` as a path; raises ValueError when it is neither."""
    if arg in PROFILE_HELP:
        path = PROFILES / f"{arg}.json"
        if not path.is_file():
            raise ValueError(f"{arg}: shared profile file missing, looked for {path}")
        return path
    path = Path(arg)
    if not path.is_file():
        raise ValueError(f"{arg}: no such file, and not a shared profile ({', '.join(PROFILE_HELP)})")
    return path


def read_settings(threemf: Path) -> dict:
    if threemf.suffix == ".json":
        return json.loads(threemf.read_text(encoding="utf-8"))
    with zipfile.ZipFile(threemf) as z:
        return json.loads(z.read(SETTINGS))


def placed(model: Path) -> bool:
    """Whether every build item in the model carries a transform (a plate placed by ``shop plate``)."""
    with zipfile.ZipFile(model) as z:
        items = ITEM.findall(z.read("3D/3dmodel.model").decode())
    return bool(items) and all("transform=" in i for i in items)


def objects(model: Path) -> int:
    with zipfile.ZipFile(model) as z:
        return len(ITEM.findall(z.read("3D/3dmodel.model").decode()))


def graft(settings: dict, model: Path, dest: Path) -> None:
    """``model`` with ``settings`` as its project settings, written to ``dest``."""
    with zipfile.ZipFile(model) as zin, zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as zout:
        for i in zin.infolist():
            if i.filename != SETTINGS:
                zout.writestr(i, zin.read(i))
        zout.writestr(SETTINGS, json.dumps(settings, indent=1))


def error(tmp: Path, r: subprocess.CompletedProcess) -> str:
    res = tmp / "result.json"
    if res.exists():
        j = json.loads(res.read_text())
        return f"orca-slicer return {j.get('return_code')}: {j.get('error_string', '').strip()}"
    return f"orca-slicer exit {r.returncode}, no result.json\n{(r.stdout + r.stderr)[-800:]}"


def slice_model(settings_3mf: Path, model: Path, outdir: Path, bed: str | None = None,
                arrange: str = "auto", exe: str = "orca-slicer") -> tuple[Path, Path]:
    """Graft, slice and keep; returns the kept 3MF and the g-code. Raises RuntimeError on a failed slice, or a part fan over the cap."""
    if arrange == "auto" and not placed(model) and objects(model) > 1:
        raise RuntimeError(f"{model.name}: {objects(model)} objects with no placement; arranging moves each on its own, "
                           "a modelled brim or fin off its part. Place them: a plate line `<stl> at X Y` (shop plate), "
                           "then slice the plate; or --arrange 1 where the objects are free to move apart.")
    settings = read_settings(settings_3mf)
    for c in cap_fan(settings):
        print(f"  part fan capped for {'/'.join(FAN_CAPPED)}: {c}")
    if bed:
        settings["curr_bed_type"] = bed
    arr = arrange if arrange != "auto" else ("0" if placed(model) else "1")
    outdir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="orca-slice-") as t:
        tmp = Path(t)
        project = tmp / "grafted.3mf"
        graft(settings, model, project)
        cmd = [exe, "--datadir", str(tmp / "dd"), "--arrange", arr, "--orient", "0", "--slice", "0",
               "--outputdir", str(tmp), "--export-3mf", "sliced.3mf", str(project)]
        r = subprocess.run(cmd, cwd=tmp, capture_output=True, text=True)
        res = tmp / "result.json"
        ok = json.loads(res.read_text()).get("return_code") == 0 if res.exists() else r.returncode == 0  # the Mac build writes none on success
        gcodes = sorted(tmp.glob("plate_*.gcode"))
        if r.returncode or not ok or not gcodes or not (tmp / "sliced.3mf").exists():
            raise RuntimeError(error(tmp, r))
        if over := fan_over(gcodes[0]):
            raise RuntimeError(f"refused: the g-code's part fan is over the {FAN_CAP}% cap for {'/'.join(FAN_CAPPED)}, "
                               f"or could not be read: {', '.join(over)}. Nothing was kept.")
        kept = outdir / model.name
        gcode = outdir / f"{model.stem}.gcode"
        graft(settings, tmp / "sliced.3mf", tmp / "kept.3mf")  # the export truncates inherits_group
        shutil.copyfile(tmp / "kept.3mf", kept)
        shutil.copyfile(gcodes[0], gcode)
    return kept, gcode


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="shop slice", description=__doc__.splitlines()[0])
    ap.add_argument("settings", help="a shared profile: " + "; ".join(f"{n} ({h})" for n, h in PROFILE_HELP.items())
                    + "; or a 3MF saved from OrcaSlicer, carrying the settings")
    ap.add_argument("model", type=Path, help="the model 3MF, e.g. projects/<slug>/out/<slug>_scad.3mf")
    ap.add_argument("outdir", type=Path, help="where the kept 3MF and g-code go, e.g. projects/<slug>/out")
    ap.add_argument("--bed", help="override curr_bed_type, e.g. 'Textured PEI Plate'")
    ap.add_argument("--arrange", choices=("auto", "0", "1"), default="auto",
                    help="auto: arrange one unplaced object, keep a plate, refuse several unplaced (default)")
    ap.add_argument("--tip-ok", metavar="WORDS",
                    help="the user's own words, with a date, letting a part over the tip ratio print without a full brim")
    a = ap.parse_args(argv)
    if a.tip_ok is not None and not a.tip_ok.strip():
        ap.error("--tip-ok needs the user's words, not an empty string")
    try:
        source = settings_source(a.settings)
    except ValueError as e:
        ap.error(str(e))
    if a.settings in PROFILE_HELP:
        print(f"  profile {a.settings}: {PROFILE_HELP[a.settings]}")
    exe = shutil.which("orca-slicer")
    if exe is None:
        print("no orca-slicer on PATH: scripts/install-orcaslicer-linux or -mac", file=sys.stderr)
        return 2
    try:
        kept, gcode = slice_model(source, a.model, a.outdir.resolve(), a.bed, a.arrange, exe)
    except RuntimeError as e:
        print(e, file=sys.stderr)
        return 1
    print(kept)
    print(gcode)
    for line in gcode.open():
        if line.startswith("; ") and any(line[2:].startswith(k) for k in CHECK):
            print("  " + line.strip())
    with gcode.open(errors="replace") as f:
        quote = ledger.format_quote(ledger.gcode_quote(f))
    if quote:
        print("  " + quote)
    for b in bridges.listing(gcode):
        print("  " + b)
    tipped = tip_guard(kept, gcode, a.tip_ok)
    if tipped:
        return 1
    warns = orcacheck.warnings(kept)
    for w in warns:
        print(f"  warning: {w}")
    return 1 if any(w.startswith("Orca: Orca could not slice it") for w in warns) else 0


def tip_guard(kept: Path, gcode: Path, tip_ok: str | None) -> bool:
    """Refuse a part over the tip ratio without a full brim (AGENTS.md: a part stands on its foot).

    Refused, the g-code is deleted so nothing uploads it; only the user's words in ``--tip-ok`` let it through.
    """
    refused = footing.refusals(kept)
    if not refused:
        return False
    for r in refused:
        print(f"  tips: {r}", file=sys.stderr)
    if tip_ok:
        print(f"  tip check overridden by the user: {tip_ok}")
        return False
    gcode.unlink(missing_ok=True)
    print(f"refused: a part over the tip ratio {footing.RATIO} has no full brim gripping its whole outline. "
          f"Give it an Orca outer brim >= {footing.BRIM_WIDTH:g} mm, or a modelled brim hugging its first-layer "
          f"outline; or, on the user's word only, --tip-ok \"<their words, date>\". {gcode.name} deleted.",
          file=sys.stderr)
    return True
