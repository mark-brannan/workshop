"""
Fusion 360 script: export every design in the cloud hub to local files.

Walks every project, every folder, every design (.f3d) in the active hub,
opens each one hidden, and writes:

  <OUT>/<hub>/<project>/<folder path>/<design> v<N>.f3d    full fidelity
  <OUT>/<hub>/<project>/<folder path>/<design> v<N>.step   readable outside Fusion
  <OUT>/manifest.csv   one row per design: where it lives, version, date, result
  <OUT>/export.log     errors with tracebacks

Resumable: a design whose files for its current version already exist is
skipped, so a re-run after a crash or a cancel picks up where it stopped,
and a later re-run fetches only what changed. Cancel from the progress
dialog at any time.

Status: never run against a live Fusion before its first run; every API
call is from Autodesk's published reference (Data, Documents,
ExportManager, ProgressDialog). The first run is the validation.
"""

import csv
import datetime
import os
import re
import traceback

import adsk.core
import adsk.fusion

# ---------------------------------------------------------------------
# CONFIG
# ---------------------------------------------------------------------

# On Windows this is C:\Users\<you>\fusion-export, which WSL reads at
# /mnt/c/Users/<you>/fusion-export.
OUT = os.path.join(os.path.expanduser("~"), "fusion-export")

PROJECTS = []          # project names to export; empty = every project
FORMATS = ["f3d", "step"]   # any of: f3d, step, stl
ALL_VERSIONS = False   # True also exports every older version (slow)

# ---------------------------------------------------------------------

_BAD = re.compile(r'[<>:"/\\|?*\x00-\x1f]')


def _safe(name):
    return _BAD.sub("_", name).strip(" .") or "_"


def _walk(folder, path):
    """Yield (folder path, DataFile) for every design under folder."""
    for i in range(folder.dataFiles.count):
        f = folder.dataFiles.item(i)
        if f.fileExtension == "f3d":
            yield path, f
    for i in range(folder.dataFolders.count):
        sub = folder.dataFolders.item(i)
        yield from _walk(sub, path + [sub.name])


def _targets(base, ver):
    stem = f"{base} v{ver}"
    return {fmt: stem + "." + fmt for fmt in FORMATS}


def _export(app, data_file, targets):
    doc = app.documents.open(data_file, False)
    try:
        design = adsk.fusion.Design.cast(doc.products.itemByProductType("DesignProductType"))
        em = design.exportManager
        for fmt, path in targets.items():
            if fmt == "f3d":
                opts = em.createFusionArchiveExportOptions(path)
            elif fmt == "step":
                opts = em.createSTEPExportOptions(path)
            elif fmt == "stl":
                opts = em.createSTLExportOptions(design.rootComponent, path)
            else:
                raise ValueError(f"unknown format {fmt}")
            if not em.execute(opts):
                raise RuntimeError(f"{fmt} export returned False")
    finally:
        doc.close(False)


def run(context):
    app = adsk.core.Application.get()
    ui = app.userInterface
    os.makedirs(OUT, exist_ok=True)
    log = open(os.path.join(OUT, "export.log"), "a", encoding="utf-8")
    log.write(f"\n=== run {datetime.datetime.now().isoformat()} ===\n")
    try:
        hub = app.data.activeHub
        jobs = []  # (project, folder path, DataFile)
        progress = ui.createProgressDialog()
        progress.isCancelButtonShown = True
        progress.show("Fusion export", "Listing projects...", 0, 1, 0)
        for i in range(hub.dataProjects.count):
            proj = hub.dataProjects.item(i)
            if PROJECTS and proj.name not in PROJECTS:
                continue
            progress.message = f"Listing {proj.name}..."
            adsk.doEvents()
            for path, f in _walk(proj.rootFolder, []):
                jobs.append((proj.name, path, f))
            if progress.wasCancelled:
                return

        rows, done, skipped, failed = [], 0, 0, 0
        progress.hide()
        progress.show("Fusion export", "%v of %m", 0, len(jobs), 0)
        for n, (proj, path, f) in enumerate(jobs):
            if progress.wasCancelled:
                break
            progress.progressValue = n
            progress.message = f"%v of %m  {proj} / {f.name}"
            adsk.doEvents()
            folder = os.path.join(OUT, _safe(hub.name), _safe(proj), *[_safe(p) for p in path])
            os.makedirs(folder, exist_ok=True)
            versions = [f]
            if ALL_VERSIONS:
                versions = [f.versions.item(k) for k in range(f.versions.count)]
            for v in versions:
                targets = _targets(os.path.join(folder, _safe(f.name)), v.versionNumber)
                status = "skipped"
                if all(os.path.exists(p) for p in targets.values()):
                    skipped += 1
                else:
                    try:
                        _export(app, v, targets)
                        status = "exported"
                        done += 1
                    except Exception:
                        status = "failed"
                        failed += 1
                        log.write(f"{proj}/{'/'.join(path)}/{f.name} v{v.versionNumber}\n{traceback.format_exc()}\n")
                        log.flush()
                modified = datetime.datetime.utcfromtimestamp(v.dateModified).strftime("%Y-%m-%d %H:%M")
                rows.append([hub.name, proj, "/".join(path), f.name, v.versionNumber,
                             f.versionNumber, modified, v.id, status,
                             os.path.relpath(next(iter(targets.values())), OUT)])

        with open(os.path.join(OUT, "manifest.csv"), "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["hub", "project", "folder", "design", "version", "latest_version",
                        "modified_utc", "id", "status", "first_file"])
            w.writerows(rows)
        progress.hide()
        cancelled = " (cancelled; run again to resume)" if progress.wasCancelled else ""
        ui.messageBox(f"{done} exported, {skipped} already there, {failed} failed{cancelled}.\n\n{OUT}")
    except Exception:
        log.write(traceback.format_exc())
        ui.messageBox("Export stopped:\n" + traceback.format_exc())
    finally:
        log.close()
