"""``shop widget projects/<slug>``: the project's 3D view inline in the chat, as HTML for the widget tool.

The desktop app's inline widget runs three.js but may fetch neither local files nor raw GitHub; it
may fetch jsDelivr. So the view data ``shop build`` wrote into ``out/<slug>_3d.html`` (assembled
where the project has an ``assembly.py``) is pushed as ``<slug>.json`` to a throwaway branch
``views/<this branch>``, never to main, and the widget loads it at that commit. Each run deletes
``views/*`` branches whose tip is over a day old; ``shop widget --drop`` deletes this branch's own.
The agent passes stdout to the widget tool whole; it costs about 2k tokens a view.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

from . import build

TEMPLATE = Path(__file__).with_name("widget.html")
PRUNE_AFTER = 24 * 3600


def github_repo(remote: str) -> str:
    """``owner/name`` from an ssh or https GitHub remote."""
    m = re.search(r"github\.com[:/]([^/]+/[^/]+?)(?:\.git)?/?$", remote.strip())
    if not m:
        raise ValueError(f"not a GitHub remote: {remote}")
    return m.group(1)


def jsdelivr_url(repo: str, sha: str, path: str) -> str:
    return f"https://cdn.jsdelivr.net/gh/{repo}@{sha}/{path}"


def view_data(page: str) -> dict:
    """The data a ``write_viewer`` page draws: its meshes and its scenes, one tab each."""
    return json.loads(re.search(r"const D = (\{.*?\});\n", page).group(1))


def views_branch(branch: str) -> str:
    return "views/" + branch.removeprefix("claude/").replace("/", "-")


def widget_html(url: str, title: str, sha: str) -> str:
    from .viewer import SCRIPT

    return TEMPLATE.read_text().replace("__VIEWER_JS__", SCRIPT.read_text()).replace("__URL__", url).replace("__TITLE__", title).replace("__SHORT__", sha[:7])


def _git(*args: str, cwd: Path = build.ROOT) -> str:
    return subprocess.run(["git", "-C", str(cwd), *args], check=True, capture_output=True, text=True).stdout.strip()


def _remote_views() -> list[str]:
    out = _git("ls-remote", "--heads", "origin", "views/*")
    return [line.split("\t")[1].removeprefix("refs/heads/") for line in out.splitlines() if "\t" in line]


def _prune(keep: str) -> None:
    for b in _remote_views():
        if b == keep:
            continue
        _git("fetch", "-q", "origin", f"refs/heads/{b}")
        if time.time() - int(_git("log", "-1", "--format=%ct", "FETCH_HEAD")) > PRUNE_AFTER:
            _git("push", "-q", "origin", "--delete", b)


def _publish(branch: str, name: str, data: dict) -> str:
    """Commit ``name`` to ``branch`` on top of its tip (earlier views stay reachable), push, return the sha."""
    with tempfile.TemporaryDirectory() as d:
        wt = Path(d) / "wt"
        if branch in _remote_views():
            _git("fetch", "-q", "origin", f"refs/heads/{branch}")
            _git("worktree", "add", "-q", "--detach", str(wt), "FETCH_HEAD")
        else:
            # `worktree add --orphan` needs git 2.42; macOS ships 2.39.
            _git("worktree", "add", "-q", "--detach", str(wt))
            _git("checkout", "-q", "--orphan", branch, cwd=wt)
            _git("rm", "-rfq", "--ignore-unmatch", ".", cwd=wt)
        try:
            (wt / name).write_text(json.dumps(data))
            _git("add", name, cwd=wt)
            if subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=wt).returncode:   # unchanged since the last run: reuse its commit
                _git("commit", "-q", "-m", f"view: {name}", cwd=wt)
            _git("push", "-q", "origin", f"HEAD:refs/heads/{branch}", cwd=wt)
            return _git("rev-parse", "HEAD", cwd=wt)
        finally:
            _git("worktree", "remove", "--force", str(wt))
            subprocess.run(["git", "-C", str(build.ROOT), "branch", "-q", "-D", branch], capture_output=True)


def main(argv: list[str]) -> int:
    branch = views_branch(_git("branch", "--show-current") or "detached")
    if argv == ["--drop"]:
        if branch in _remote_views():
            _git("push", "-q", "origin", "--delete", branch)
        return 0
    if len(argv) not in (1, 2):
        print(__doc__.strip(), file=sys.stderr)
        return 2
    proj = (build.ROOT / argv[0]).resolve()
    if proj.parent != (build.ROOT / "projects").resolve():
        print(f"not a project: {argv[0]} (want projects/<slug>)", file=sys.stderr)
        return 2
    stem = proj.name + (f"_{argv[1]}" if len(argv) == 2 else "")   # a second view a project's assembly.py writes
    page = proj / "out" / f"{stem}_3d.html"
    if not page.exists():
        print(f"no {page.relative_to(build.ROOT)}: run shop build {argv[0]} first", file=sys.stderr)
        return 1
    _prune(branch)
    name = f"{stem}.json"
    sha = _publish(branch, name, view_data(page.read_text()))
    url = jsdelivr_url(github_repo(_git("remote", "get-url", "origin")), sha, name)
    try:  # jsDelivr's first answer for a file it has never cached can be wrong; ask once to warm it
        urllib.request.urlopen(url, timeout=30).read()
    except OSError as e:
        print(f"warning: jsDelivr did not serve {url}: {e}", file=sys.stderr)
    print(widget_html(url, stem, sha))
    return 0
