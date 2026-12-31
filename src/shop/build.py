"""Build every model in a project dir, Python or OpenSCAD, the same way.

    uv run python -m shop.build                      # all projects/*
    uv run python -m shop.build projects/esp32-freenove-universal-mount  # one project
    uv run python -m shop.build -j 4 projects/a projects/b plates/c.plate  # four at once

Plates are built after every named project, each plate once: those that list a part of a project that built, and any
``.plate`` named. ``-j N`` builds N projects at once, each in its own process, its output printed whole.

``model.py`` runs as a script (it exports itself). ``model.scad`` builds via
``shop.scad.build_scad`` into ``out/<slug>_scad.*`` (STL, 3MF, PNGs); a model with
``mode = "2d"`` at top level is a 2D model and also gets a DXF.
A model with breakaway fins declares ``breakaway_fins = "on"; // [on, off, only]`` at top level and draws its
fins when ``breakaway_fins != "off"``, the rest when ``breakaway_fins != "only"``: the build then keeps the fins as separate
bodies that only touch the part, each named on the ``// parts:`` line, and ``shop plate`` moves the
model's bodies as one. Each ``part-<name>.scad`` beside it is a further printed part, built to
``out/<slug>_<name>.*``. Without
OpenSCAD the .scad models are skipped, not failed. An ``assembly.py`` beside them runs
last, so its views are redrawn from the meshes just built; then `out/<slug>_3d.html`, a rotatable view
(``shop.viewer``), unless `assembly.py` wrote its own; a named view (`out/<slug>_<name>_3d.html`) that the build did
not redraw is deleted. Each fresh STL is read by the mesh checks (open mesh,
footing, flat overhangs, hanging features, thin walls, revision debris, slivers where cuts nearly meet) and their
warnings printed. Each fresh 3MF that carries saved Orca
settings is then sliced headless and Orca's warnings printed, with any floating island or long bridge in the
g-code (``shop.orcacheck``); never a failure. A project whose
tests seat one part on another but never check that it is held gets a one-line note.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
import time
import traceback
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import debris, footing, hanging, orcacheck, overhang, slivers, solid, thinwall, viewer
from .scad import build_scad, find_openscad, has_mode_variable

ROOT = Path(__file__).resolve().parents[2]


def build_project(proj: Path) -> int:
    rc = 0
    started = time.time()
    name = proj.name.removeprefix("demo-")
    py = proj / "model.py"
    if py.exists():
        print(f"== {py}")
        rc |= subprocess.run([sys.executable, str(py)], cwd=proj).returncode
    for scad in [proj / "model.scad", *sorted(proj.glob("part-*.scad"))]:
        if not scad.exists():
            continue
        print(f"== {scad}")
        if find_openscad() is None:
            print("   skipped: openscad not found on this box")
        else:
            stem = "scad" if scad.name == "model.scad" else scad.stem.removeprefix("part-")
            prev = proj / "out" / f"{name}_{stem}.stl"
            before = prev.read_bytes() if prev.exists() else None     # a repeatable build writes the same bytes
            paths = build_scad(scad, proj / "out", f"{name}_{stem}", two_d=has_mode_variable(scad), threemf=True)
            times = paths.pop("times")
            print(f"   {paths.pop('version')}; " + ", ".join(f"{k} {v:.2f}s" for k, v in times.items()))
            for k, v in paths.items():
                print(f"   {k:12s} {v}")
            rc |= 1 if "render_error" in paths else 0
            stl = paths.get("stl")
            if before is not None and stl is not None and Path(stl).read_bytes() != before and not _scad_edited(proj):
                print(f"   WARNING {Path(stl).name}: mesh changed with no .scad edited since the last commit: the build may not repeat"
                      " (or OpenSCAD or a library changed)")
    asm = proj / "assembly.py"   # the project's assembly views, redrawn from the fresh meshes so they never go stale
    if asm.exists() and find_openscad() is not None and rc == 0:
        print(f"== {asm}")
        rc |= subprocess.run([sys.executable, str(asm)], cwd=proj).returncode
    _default_viewer(proj, name, started)
    _drop_orphan_views(proj, name, started)
    for stl in sorted((proj / "out").glob("*.stl")):
        if stl.stat().st_mtime >= started - 1:
            for w in _mesh_warnings(stl):
                print(f"   WARNING {stl.name}: {w}")
    for tmf in sorted((proj / "out").glob("*.3mf")):   # the slicer's own verdict, where the 3MF carries its settings
        if tmf.stat().st_mtime >= started - 1:
            for w in orcacheck.warnings(tmf):
                print(f"   WARNING {tmf.name}: {w}")
    _note_unheld(proj)
    return rc


def _mesh_warnings(stl: Path) -> list[str]:
    """Every mesh check's lines for one STL, each a list of lines, never a failure: a check that raises on an odd mesh
    (not a closed solid, a degenerate face) costs one "<check> check skipped" line, as slivers does for itself."""
    out: list[str] = []
    for c in (solid, footing, overhang, hanging, thinwall, debris, slivers):
        try:
            out += c.warnings(stl)
        except Exception as e:  # noqa: BLE001 -- a check never fails the build
            out.append(f"{c.__name__.rpartition('.')[2]} check skipped: {type(e).__name__}: {e}")
    return out


def _note_unheld(proj: Path) -> None:
    """One line where the project's tests call ``seated_overlap`` and none calls ``check_held`` (``shop.held``).
    Read as text; a test file that cannot be read is passed over."""
    text = ""
    for f in proj.glob("test_*.py"):
        try:
            text += f.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            pass
    if "seated_overlap(" in text and "check_held(" not in text:
        print("   note: tests seat mating parts (seated_overlap) but never call check_held; copy projects/k2-nozzle-wiper/test_held.py")


def _default_viewer(proj: Path, name: str, started: float) -> None:
    """out/<slug>_3d.html from the fresh model mesh, unless assembly.py wrote its own this build."""
    html = proj / "out" / f"{name}_3d.html"
    if html.exists() and html.stat().st_mtime >= started - 1:
        print(f"   open in a browser: {viewer.browser_url(html)}")
        return
    scad = proj / "model.scad"
    if scad.exists() and has_mode_variable(scad):
        return
    stl = proj / "out" / f"{name}_scad.stl"
    fresh = [stl] if stl.exists() else sorted((proj / "out").glob("*.stl"))
    fresh = [s for s in fresh if s.stat().st_mtime >= started - 1]
    if fresh:
        print(f"   open in a browser: {viewer.browser_url(viewer.plate_viewer(fresh[0], scad if scad.exists() else None, html, name))}")


def _drop_orphan_views(proj: Path, name: str, started: float) -> None:
    """Delete a named view, out/<slug>_<name>_3d.html, that this build did not write, when it did write the main one:
    a page nothing draws any more shows an old design for ever, and the index lists it beside the fresh one.
    The pages are generated and never committed, so nothing is lost."""
    main = proj / "out" / f"{name}_3d.html"
    if not main.exists() or main.stat().st_mtime < started - 1:
        return
    for page in sorted((proj / "out").glob(f"{name}_*_3d.html")):
        if page.stat().st_mtime < started - 1:
            page.unlink()
            print(f"   removed {page.name}: no build draws it any more")


def _scad_edited(proj: Path) -> bool:
    """Any .scad in the project differs from git HEAD or is untracked. No git: assume edited, so no warning."""
    r = subprocess.run(["git", "status", "--porcelain", "--", "."], cwd=proj, capture_output=True, text=True)
    return r.returncode != 0 or any(line.rstrip().endswith(".scad") for line in r.stdout.splitlines())


def plates_listing(projs: list[Path]) -> list[Path]:
    """The plates/*.plate files that list a part of any of these projects, each once."""
    from . import plate

    outs = {p / "out" for p in projs}
    return [f for f in sorted((ROOT / "plates").glob("*.plate")) if any(stl.parent in outs for stl, _ in plate.read_plate(f))]


def rebuild_plates(projs: list[Path], named: list[Path] = ()) -> int:
    """Rebuild every plate that lists a part of one of these projects, so no plate keeps yesterday's part, and every
    ``named`` one; each once."""
    from . import plate

    rc = 0
    for f in sorted({*plates_listing(projs), *named}):
        print(f"== {f}")
        try:
            plate.build(f)
        except SystemExit as e:
            print(f"   WARNING {f.name} not rebuilt: {e}")
            rc = 1
    return rc


def _build_apart(proj: Path) -> tuple[int, str]:
    """``build_project`` in its own process: its exit code and output. A file, not a pipe, takes the output, so a server
    the build leaves running cannot hold this open."""
    with tempfile.TemporaryFile("w+") as out:
        rc = subprocess.run([sys.executable, "-u", "-m", "shop.build", "--no-plates", str(proj)], stdout=out, stderr=out).returncode
        out.seek(0)
        return rc, out.read()


def build_projects(projs: list[Path], jobs: int = 1) -> tuple[int, list[Path]]:
    """Build each project, a failure never stopping the rest: the exit code, and the projects that built."""
    codes = []
    if jobs > 1 and len(projs) > 1:
        with ThreadPoolExecutor(jobs) as pool:
            for code, out in pool.map(_build_apart, projs):
                print(out, end="", flush=True)
                codes.append(code)
    else:
        for p in projs:
            started = time.monotonic()
            try:
                codes.append(build_project(p))
            except Exception:  # noqa: BLE001 -- one broken model must not stop the other projects or the plates
                traceback.print_exc(file=sys.stdout)
                codes.append(1)
            print(f"-- {p.name}: {time.monotonic() - started:.0f} s", flush=True)
    built = [p for p, code in zip(projs, codes) if not code]
    for p in projs:
        if p not in built:
            print(f"   WARNING {p.name} failed: its parts do not get their plates rebuilt")
    return int(len(built) < len(projs)), built


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="shop build")
    ap.add_argument("targets", nargs="*", help="projects and .plate files; none builds every project")
    ap.add_argument("-j", "--jobs", type=int, default=1, help="projects to build at once")
    ap.add_argument("--no-plates", action="store_true", help="leave plates as they are")
    a = ap.parse_args(argv[1:])
    plate_files = [Path(t).resolve() for t in a.targets if t.endswith(".plate")]
    names = [t for t in a.targets if not t.endswith(".plate")]
    named = [_project_dir(n) for n in names]
    for n, p in zip(names, named):
        if p is None:
            print(f"shop build: no model.scad or model.py at {n} (nor at projects/{n})", file=sys.stderr)
    if None in named:
        return 2
    for f in plate_files:
        if not f.is_file():
            print(f"shop build: no plate at {f}", file=sys.stderr)
            return 2
    projs = named if a.targets else sorted(p for p in (ROOT / "projects").iterdir() if p.is_dir())
    projs = [p for p in dict.fromkeys(projs) if _has_model(p)]  # each once: two builds of one would share its out/
    rc, built = build_projects(projs, a.jobs)
    if not a.no_plates:
        rc |= rebuild_plates(built, plate_files)
    return rc


def _has_model(p: Path) -> bool:
    return (p / "model.py").exists() or (p / "model.scad").exists()


def _project_dir(arg: str) -> Path | None:
    """A named project: the path as given, else a bare slug under projects/ of the checkout
    the shell is in (a worktree), else of the one `shop` was installed from; None when none holds a model."""
    for p in (Path(arg).resolve(), Path.cwd() / "projects" / arg, ROOT / "projects" / arg):
        if _has_model(p):
            return p
    return None


if __name__ == "__main__":
    sys.exit(main(sys.argv))
