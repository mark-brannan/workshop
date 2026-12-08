#!/usr/bin/env python3
"""SessionStart note: projects whose model source was committed after their last committed 3MF.

Reads git history only (file mtimes are checkout time in a fresh worktree). No builds, no network.
Prints one line, or nothing when every project is current.
"""
import subprocess
import sys

def is_model(name: str) -> bool:
    return name in ("model.scad", "model.py") or (name.startswith("part-") and name.endswith(".scad"))


def main() -> int:
    try:
        log = subprocess.run(
            ["git", "log", "-n", "4000", "--format=@%ct", "--name-only", "--", "projects"],
            capture_output=True, text=True, timeout=10, check=True).stdout
    except (OSError, subprocess.SubprocessError):
        return 0
    src: dict[str, int] = {}
    out: dict[str, int] = {}
    t = 0
    for line in log.splitlines():
        if line.startswith("@"):
            t = int(line[1:])
            continue
        parts = line.split("/")
        if len(parts) < 3 or parts[0] != "projects":
            continue
        slug, rest = parts[1], parts[2:]
        if rest[0] == "out" and line.endswith(".3mf"):
            out.setdefault(slug, t)
        elif len(rest) == 1 and is_model(rest[0]):
            src.setdefault(slug, t)
    stale = sorted(s for s, t in src.items() if s in out and t > out[s])
    if stale:
        print(f"stale 3MF (model newer than its last built 3MF): {', '.join(stale)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
