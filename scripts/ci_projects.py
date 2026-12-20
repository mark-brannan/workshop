"""Which projects and plates a CI run builds and tests.

    python scripts/ci_projects.py --base <commit>   # what changed since <commit>
    python scripts/ci_projects.py --shared          # as if shared code had changed
    python scripts/ci_projects.py --all

Prints ``projects=`` and ``plates=`` lines, space-separated and repo-relative, for $GITHUB_OUTPUT.

A changed file selects its project and every project whose .scad or .py names that project. Prose (``*.md``) and print
records (``prints/``, ``out/printed/``) select nothing. A change to shared code selects REPRESENTATIVE, every project
with no OpenSCAD in it, and every plate: the weekly run covers the rest.
"""

from __future__ import annotations

import argparse
import re
import subprocess
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
SHARED = ("src/", "scripts/", "pyproject.toml", "uv.lock", ".python-version", ".github/workflows/build.yml")
REPRESENTATIVE = (
    "projects/esp32-freenove-mount",  # assembly.py and a gauge part
    "projects/imu-tray",  # a 2D part, so a DXF
    "projects/k2-chain-cover",  # an imported STL
    "projects/k2-clip-in-filament-buffer-side-mount",  # BOSL2, breakaway fins, on plates
    "projects/k2-plus-y",  # BOSL2
    "projects/rudder-sensor-pedestal",  # reads another project's model
)


def all_projects(root: Path = ROOT) -> list[str]:
    """Every folder under projects/, at any depth, that holds a model or a test."""
    found = {f.parent for pat in ("model.py", "model.scad", "test_*.py") for f in (root / "projects").rglob(pat)}
    return sorted(d.relative_to(root).as_posix() for d in found)


def all_plates(root: Path = ROOT) -> list[str]:
    return sorted(p.relative_to(root).as_posix() for p in (root / "plates").glob("*.plate"))


def has_scad(project: str, root: Path = ROOT) -> bool:
    return any((root / project).glob("*.scad"))


def representative(root: Path = ROOT) -> set[str]:
    return set(REPRESENTATIVE) | {p for p in all_projects(root) if not has_scad(p, root)}


def selects_nothing(path: str) -> bool:
    parts = PurePosixPath(path).parts
    return path.endswith(".md") or "prints" in parts or "printed" in parts


def owners(path: str, projects: list[str]) -> set[str]:
    """The project a file is in (the innermost), or, for a file in a folder of projects, all of those."""
    inside = [p for p in projects if path.startswith(p + "/")]
    if inside:
        return {max(inside, key=len)}
    folder = PurePosixPath(path).parent.as_posix()
    return set() if folder in ("projects", ".") else {p for p in projects if p.startswith(folder + "/")}


def with_dependents(chosen: set[str], projects: list[str], root: Path = ROOT) -> set[str]:
    """``chosen`` plus each project whose sources name one of them, until no more are added."""
    sources = {p: "\n".join(f.read_text(errors="replace") for f in sorted((root / p).iterdir()) if f.suffix in (".scad", ".py")) for p in projects}
    chosen, todo = set(chosen), list(chosen)
    while todo:
        names = re.compile(rf"""["'/<]{re.escape(PurePosixPath(todo.pop()).name)}["'/]""")
        new = {p for p in projects if p not in chosen and names.search(sources[p])}
        chosen |= new
        todo += new
    return chosen


def select(changed: list[str], root: Path = ROOT) -> tuple[list[str], list[str]]:
    projects, plates = all_projects(root), all_plates(root)
    changed = [c for c in changed if not selects_nothing(c)]
    chosen = with_dependents({p for c in changed for p in owners(c, projects)}, projects, root)
    if any(c.startswith(SHARED) for c in changed):
        return sorted(chosen | representative(root)), plates
    return sorted(chosen), [p for p in plates if p in changed]


def changed_since(base: str, root: Path = ROOT) -> list[str]:
    r = subprocess.run(["git", "diff", "--name-only", "--no-renames", "-z", base, "HEAD"], cwd=root, check=True, capture_output=True, text=True)
    return [f for f in r.stdout.split("\0") if f]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    which = ap.add_mutually_exclusive_group(required=True)
    which.add_argument("--base")
    which.add_argument("--shared", action="store_true")
    which.add_argument("--all", action="store_true")
    a = ap.parse_args()
    if a.all:
        projects, plates = all_projects(), all_plates()
    else:
        projects, plates = select(["src/"] if a.shared else changed_since(a.base))
    print("projects=" + " ".join(projects))
    print("plates=" + " ".join(plates))


if __name__ == "__main__":
    main()
