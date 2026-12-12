"""``shop view``: a link the user clicks to see what is being worked on.

    shop view projects/<slug> [name]   the project's 3D view, out/<slug>[_<name>]_3d.html
    shop view <file or out folder>     any file or folder inside a projects/<slug>/out/
    shop view --ensure                 start the local server if it is down; silent when it is up

Prints one ``http://localhost`` address (``shop.serve``), started on first need and reused after.
"""

from __future__ import annotations

import sys
from pathlib import Path

from . import build, serve


def target(args: list[str]) -> Path:
    first = Path(args[0])
    proj = (first if first.is_absolute() else build.ROOT / first).resolve()
    if proj.parent.name == "projects" and proj.is_dir():
        stem = proj.name + (f"_{args[1]}" if len(args) == 2 else "")
        return proj / "out" / f"{stem}_3d.html"
    return first.resolve()


def main(argv: list[str]) -> int:
    if argv == ["--ensure"]:
        try:
            serve.ensure()
        except (RuntimeError, OSError) as e:
            print(f"shop view: {e}", file=sys.stderr)
            return 1
        return 0
    if len(argv) not in (1, 2):
        print(__doc__.strip(), file=sys.stderr)
        return 2
    path = target(argv)
    if not path.exists():
        print(f"no {path}: run shop build first", file=sys.stderr)
        return 1
    if not serve.servable(path):
        print(f"not inside a projects/<slug>/out/ folder: {path}", file=sys.stderr)
        return 2
    try:
        serve.ensure()
    except (RuntimeError, OSError) as e:
        print(f"shop view: {e}", file=sys.stderr)
        return 1
    print(serve.url(path))
    return 0
