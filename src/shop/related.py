"""Links from workshop projects to related repos: symphony, home-automation, or one named only by a code word.

A project that plugs into another repo carries one ``Related:`` line in its README. Each entry is either a
markdown link to a path on a GitHub repo's ``main``, or a bare code word for a repo this public one must not
name. A project with nothing related has no line.

Checkouts are found at ``$<REPO>_DIR`` (``SYMPHONY_DIR`` for symphony), else ``~/<repo>``; a link into a repo
with no checkout here is not checked. Code words resolve through a private map kept outside this repo, at
``$RELATED_MAP``, else ``~/.config/shop/related.json``: ``{"<word>": "<owner>/<repo>"}``. With no map, code
words are not checked (CI has none).
"""

from __future__ import annotations

import json
import os
import re
import subprocess
from pathlib import Path

from . import build

LINK = re.compile(r"https://github\.com/([\w.-]+)/([\w.-]+)/(?:tree|blob)/main/([^)\s#]*)")
MD_LINK = re.compile(r"\[[^\]]*\]\([^)]*\)")
WORD = re.compile(r"^[a-z][a-z0-9-]*$")
TAG = re.compile(r"^Related:\s*(.*)$", re.MULTILINE)


def checkout(repo: str) -> Path | None:
    p = Path(os.environ.get(f"{repo.upper().replace('-', '_')}_DIR", Path.home() / repo))
    return p if (p / ".git").exists() else None


def code_words() -> dict[str, str] | None:
    p = Path(os.environ.get("RELATED_MAP", Path.home() / ".config/shop/related.json"))
    return json.loads(p.read_text()) if p.exists() else None


def tracked_paths(repo: Path) -> set[str]:
    """Files and directories on a checkout's main (origin/main where it exists)."""
    for ref in ("origin/main", "HEAD"):
        r = subprocess.run(["git", "-C", str(repo), "ls-tree", "-r", "--name-only", ref], capture_output=True, text=True)
        if r.returncode == 0:
            files = set(r.stdout.split())
            dirs = {str(Path(f).parents[i]) for f in files for i in range(len(Path(f).parents) - 1)}
            return files | dirs
    raise RuntimeError(f"{repo}: no origin/main or HEAD")


def links() -> list[tuple[Path, str, str]]:
    """(markdown file, repo, path) for every link to a GitHub repo's main from any workshop markdown file."""
    out = []
    for md in sorted(build.ROOT.rglob("*.md")):
        if any(part.startswith(".") for part in md.relative_to(build.ROOT).parts):
            continue
        out += [(md, m.group(2), m.group(3).rstrip("/")) for m in LINK.finditer(md.read_text(encoding="utf-8"))]
    return out


def index() -> list[tuple[str, list[str], list[str]]]:
    """(project, its linked repo/paths, its other entries) for every project with a Related: line."""
    rows = []
    for readme in sorted((build.ROOT / "projects").glob("*/README.md")):
        m = TAG.search(readme.read_text(encoding="utf-8"))
        if m:
            line = m.group(1)
            linked = [f"{r}/{p}" for _, r, p in LINK.findall(line)]
            rest = [e.strip() for e in MD_LINK.sub("", line).split(",") if e.strip()]
            rows.append((readme.parent.name, linked, rest))
    return rows


def main() -> int:
    for slug, linked, rest in index():
        print(f"{slug:28s} {', '.join(linked + rest)}")
    return 0
