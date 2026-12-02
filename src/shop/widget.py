"""``shop widget projects/<slug> [file.stl]``: an inline 3D view for the chat, as HTML for the widget tool.

The desktop app's inline widget runs three.js but may not read local files or raw GitHub; it may
fetch from jsDelivr. So the view loads the project's STL as committed on ``origin/main``, pinned to
that commit (``@main`` is cached for hours). An STL not yet pushed is refused: push, then ask again.
The agent passes stdout to the widget tool whole; it costs about 1.5k tokens a view.
"""

from __future__ import annotations

import re
import subprocess
import sys
import urllib.request
from pathlib import Path

from . import build

TEMPLATE = Path(__file__).with_name("widget.html")


def github_repo(remote: str) -> str:
    """``owner/name`` from an ssh or https GitHub remote."""
    m = re.search(r"github\.com[:/]([^/]+/[^/]+?)(?:\.git)?/?$", remote.strip())
    if not m:
        raise ValueError(f"not a GitHub remote: {remote}")
    return m.group(1)


def jsdelivr_url(repo: str, sha: str, path: str) -> str:
    return f"https://cdn.jsdelivr.net/gh/{repo}@{sha}/{path}"


def widget_html(url: str, title: str, sha: str) -> str:
    return TEMPLATE.read_text().replace("__URL__", url).replace("__TITLE__", title).replace("__SHORT__", sha[:7])


def _git(*args: str) -> str:
    return subprocess.run(["git", "-C", str(build.ROOT), *args], check=True, capture_output=True, text=True).stdout.strip()


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    proj = (build.ROOT / argv[0]).resolve()
    stls = [proj / "out" / argv[1]] if len(argv) > 1 else sorted((proj / "out").glob("*.stl"))
    if len(stls) != 1 or not stls[0].exists():
        print(f"name one STL under {proj / 'out'}: {[p.name for p in stls] or 'none found'}", file=sys.stderr)
        return 2
    stl = stls[0]
    rel = stl.relative_to(build.ROOT).as_posix()
    _git("fetch", "-q", "origin", "main")
    sha = _git("rev-parse", "origin/main")
    pushed = _git("ls-tree", "origin/main", rel).split()
    if not pushed or pushed[2] != _git("hash-object", str(stl)):
        print(f"{rel} differs from origin/main: push it first", file=sys.stderr)
        return 1
    url = jsdelivr_url(github_repo(_git("remote", "get-url", "origin")), sha, rel)
    try:  # jsDelivr's first answer for a file it has never cached can be wrong; ask once to warm it
        urllib.request.urlopen(url, timeout=30).read()
    except OSError as e:
        print(f"warning: jsDelivr did not serve {url}: {e}", file=sys.stderr)
    print(widget_html(url, proj.name, sha))
    return 0
