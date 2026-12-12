"""Workshop's pages on the Claude layer's local view server: which files it may send, and the front page.

The server itself (localhost only, the health path, ``/cards``, the supervisor that restarts it) is the
Claude layer's ``view-server`` (``~/.claude/lib/view_server.py``). This file is its plugin: ``ensure``
registers it, and the server reloads it whenever it changes. It defines

    allows(path)   a path inside a checkout (a folder holding ``projects/`` and ``src/shop/``), dot files
                   apart, or inside any ``projects/<slug>/out/`` folder
    page(path)     a checkout's front page: each project's print state, last 3MF and 3D views; its worktrees
    home()         the main checkout, which ``/`` opens on

``url``, ``running`` and ``ensure`` pass through to the layer, found at ``$CLAUDE_VIEW_SERVER`` or
``~/.claude/lib/view_server.py``; a box without it gets a RuntimeError naming the path.
Standard library only, so the Stop hook and the server can load it without the project's venv.
"""

from __future__ import annotations

import html
import importlib.util
import inspect
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import quote

LAYER = Path(os.environ.get("CLAUDE_VIEW_SERVER") or Path.home() / ".claude/lib/view_server.py")
PLUGIN = "workshop"
CARDS = "/cards"  # the layer's live board page
REPO = "mark-brannan/workshop"
_layer = None


def servable(path: Path) -> bool:
    """True for a path inside a ``projects/<slug>/out/`` folder (or that folder itself)."""
    parts = Path(path).resolve().parts
    return any(parts[i] == "projects" and parts[i + 2] == "out" for i in range(len(parts) - 2))


def is_checkout(path: Path) -> bool:
    return (path / "projects").is_dir() and (path / "src/shop").is_dir()


def browsable(path: Path) -> bool:
    """True inside a checkout, with nothing hidden on the way down but ``.claude/worktrees``."""
    path = Path(path).resolve()
    for root in (path, *path.parents):
        if is_checkout(root):
            below = path.relative_to(root).parts
            if below[:2] == (".claude", "worktrees"):
                below = below[2:]
            return not any(p.startswith(".") for p in below)
    return False


def main_checkout() -> Path:
    here = Path(__file__).resolve().parents[2]
    if here.parent.name == "worktrees" and here.parent.parent.name == ".claude":
        return here.parents[2]
    return here


def _git(root: Path, *args: str) -> str:
    try:
        return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True,
                              timeout=10, check=True).stdout
    except (OSError, subprocess.SubprocessError):
        return ""


def _is_model(name: str) -> bool:
    return name in ("model.scad", "model.py") or (name.startswith("part-") and name.endswith(".scad"))


def committed_times(root: Path) -> tuple[dict[str, int], dict[str, int]]:
    """Per project folder (relative to ``projects/``): when its last 3MF and its model were last committed.

    Git history, not file times: in a checkout every file's mtime is the time git wrote it.
    """
    out: dict[str, int] = {}
    src: dict[str, int] = {}
    t = 0
    for line in _git(root, "log", "-n", "4000", "--format=@%ct", "--name-only", "--", "projects").splitlines():
        if line.startswith("@"):
            t = int(line[1:])
            continue
        parts = line.split("/")
        if len(parts) < 3 or parts[0] != "projects":
            continue
        if "out" in parts[2:-1] and line.endswith(".3mf"):
            out.setdefault("/".join(parts[1:parts.index("out", 2)]), t)
        elif _is_model(parts[-1]):
            src.setdefault("/".join(parts[1:-1]), t)
    return out, src


def print_status(root: Path) -> tuple[dict[str, dict], list[str]]:
    """``print-status.md``: each project's row keyed by its folder under ``projects/``, and the deferred names."""
    rows: dict[str, dict] = {}
    deferred: list[str] = []
    try:
        text = (root / "print-status.md").read_text()
    except OSError:
        return rows, deferred
    in_deferred = False
    plain = lambda cell: re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", cell).strip()
    for line in text.splitlines():
        if line.startswith("## "):
            in_deferred = "deferred" in line.lower()
        elif in_deferred and line.startswith("- "):
            deferred.append(line[2:].strip())
        elif line.startswith("| [") and not in_deferred:
            cells = line.strip().strip("|").split("|")
            m = re.search(r"\]\(projects/([^)]+?)/?\)", cells[0])
            if m and len(cells) >= 5:
                rows[m.group(1)] = {"state": plain(cells[1]), "last": plain(cells[2]),
                                    "problems": plain(cells[3]), "notes": plain(cells[4])}
    return rows, deferred


def worktrees(root: Path) -> list[dict]:
    """The checkout's worktrees under ``.claude/worktrees``: branch, created, last touched, merged into main.

    Created is when git wrote the worktree's admin folder. Last touched is the latest commit or checkout
    there, or a file made, renamed or deleted in the checkout's own, project or source folders (a folder's
    time moves then); a ``git status`` does not count, and neither does an edit in place to an old file.
    """
    merged = {b.strip("*+ ") for b in _git(root, "branch", "--merged", "main").splitlines()}
    found, cur = [], {}
    for line in _git(root, "worktree", "list", "--porcelain").splitlines() + [""]:
        if line.startswith("worktree "):
            cur = {"path": Path(line[9:])}
        elif line.startswith("branch refs/heads/"):
            cur["branch"] = line[18:]
        elif not line and cur:
            if cur["path"].parent == root / ".claude/worktrees":
                found.append(cur)
            cur = {}

    trees = []
    for tree, touched in zip(found, _touched_all([str(t["path"]) for t in found])):
        path, admin = tree["path"], root / ".git/worktrees" / tree["path"].name
        if is_checkout(path):
            trees.append({**tree, "created": _mtime(admin / "commondir"),
                          "touched": max(_mtime(admin / "HEAD"), _mtime(admin / "logs/HEAD"), touched),
                          "merged": tree.get("branch") in merged})
    return sorted(trees, key=lambda t: -t["touched"])


def _mtime(path) -> float:
    try:
        return os.stat(path).st_mtime
    except OSError:
        return 0


def _touched(path: str) -> float:
    """The latest time on a checkout's own folder, its ``src/shop``, each ``projects/*`` and each ``projects/*/out``.

    One folder read and one stat per entry, about 90 stats a worktree. It runs for every worktree on every
    front page, so it reads no project's folder; a glob read each one, 45 folder reads a worktree.
    """
    stamps = [_mtime(path), _mtime(os.path.join(path, "src/shop"))]
    try:
        with os.scandir(os.path.join(path, "projects")) as entries:
            for entry in entries:
                stamps.append(_mtime(entry.path))
                if entry.is_dir():
                    stamps.append(_mtime(os.path.join(entry.path, "out")))
    except OSError:
        pass
    return max(stamps)


WALKERS = 8
_WALKER = ("import os, sys\n" + inspect.getsource(_mtime) + inspect.getsource(_touched)
           + "for path in sys.argv[1:]:\n    print(_touched(path))\n")


def _touched_all(paths: list[str]) -> list[float]:
    """``_touched`` of each path, dealt out to a few helper processes that read the disk at the same time.

    Where memory is short the kernel drops the cached folders of a hundred checkouts within a minute or two,
    and reading them back one after another is what took the front page past 5 s at 100 worktrees. Processes,
    not threads: threads queue for the interpreter at every stat, 0.57 s for 105 worktrees that take 0.04 s in
    turn. A helper that fails has its paths read here.
    """
    hands = [paths[i::WALKERS] for i in range(min(WALKERS, len(paths)))]
    helpers = []
    for hand in hands:
        try:
            helpers.append(subprocess.Popen([sys.executable, "-S", "-E", "-c", _WALKER, *hand],
                                            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True))
        except OSError:
            helpers.append(None)
    out: list[float] = [0.0] * len(paths)
    for i, (hand, helper) in enumerate(zip(hands, helpers)):
        stamps = []
        if helper:
            try:
                stamps = [float(line) for line in helper.communicate(timeout=10)[0].split()]
            except (ValueError, subprocess.SubprocessError):
                helper.kill()
                helper.wait()
        out[i::WALKERS] = stamps if len(stamps) == len(hand) else [_touched(p) for p in hand]
    return out


def ago(t: float, now: float | None = None) -> str:
    if not t:
        return ""
    s = max(0, (now or time.time()) - t)
    for unit, size in (("w", 604800), ("d", 86400), ("h", 3600), ("m", 60)):
        if s >= size:
            return f"{int(s // size)} {unit}"
    return "now"


def _projects(root: Path) -> list[str]:
    """Project folders under ``projects/``, a folder of projects (gas-sensors) opened into its own."""
    found = []
    for p in sorted((root / "projects").iterdir()):
        if not p.is_dir():
            continue
        kids = [k for k in sorted(p.iterdir()) if k.is_dir() and (k / "out").is_dir()]
        if not (p / "out").is_dir() and kids:
            found += [f"{p.name}/{k.name}" for k in kids]
        else:
            found.append(p.name)
    return found


STYLE = ("body{background:#14161a;color:#ddd;font:15px/1.7 system-ui;margin:2rem;max-width:72rem}"
         "a{color:#7cb7ff;text-decoration:none;margin-right:.8rem}"
         "table{border-collapse:collapse}td,th{padding:0 1.5rem 0 0;vertical-align:top;text-align:left}"
         "th{font-weight:normal;color:#888;font-size:13px}"
         "h2{font-weight:500;color:#aaa;margin-top:2.2rem}"
         ".dim{color:#888}.small{font-size:13px}.warn{color:#e0a050}.ok{color:#7c7}"
         "tr.done td{color:#888}tr.done a{color:#5a87bb}"
         "[title]{cursor:help}")


def index(root: Path) -> bytes:
    """A checkout's front page: each project's print state, its last 3MF and its 3D views; then its worktrees."""
    def link(path: Path, text: str) -> str:
        slash = "/" if path.is_dir() else ""
        return f'<a href="{quote(path.as_posix())}{slash}">{html.escape(text)}</a>'

    def when(t: float, cls: str = "") -> str:
        if not t:
            return ""
        stamp = time.strftime("%Y-%m-%d %H:%M", time.localtime(t))
        return f'<span class="{cls}" title="{stamp}">{ago(t)}</span>'

    status, deferred = print_status(root)
    out3mf, model = committed_times(root)
    deferred_set = set(deferred)
    active, done, untracked = [], [], []
    for rel in _projects(root):
        name = rel.rsplit("/", 1)[-1]
        if name in deferred_set:
            continue
        project = root / "projects" / rel
        row = status.get(rel, {})
        views = sorted((project / "out").glob("*_3d.html"))
        links = " ".join(link(v, "3D" if v.name == f"{name}_3d.html" else v.name.removesuffix("_3d.html"))
                         for v in views)
        files = link(project / "out", "files") if (project / "out").is_dir() else ""
        made = out3mf.get(rel, 0)
        stale = made and model.get(rel, 0) > made
        three = when(made) + (' <span class="warn" title="model committed after its last 3MF">stale</span>'
                              if stale else "")
        tip = " · ".join(x for x in (row.get("problems"), row.get("notes")) if x)
        state = (f'<span title="{html.escape(tip)}">{html.escape(row["state"])}</span>' if tip
                 else html.escape(row.get("state", "")))
        last = html.escape(row.get("last", ""))
        is_done = row.get("state", "").startswith("done")
        tr = (f'<tr{" class=done" if is_done else ""}><td>{link(project, name)}<td>{state}'
              f'<td class="small">{last}<td class="small">{three}<td>{links} {files}')
        key = (-max(made, model.get(rel, 0)), name)
        (done if is_done else active if row else untracked).append((key, tr))

    head = "<tr><th>project<th>state<th>last print<th>last 3MF<th>"
    table = lambda rows: f"<table>{head}{''.join(r for _, r in sorted(rows))}</table>"
    parts = [f"<h1>{html.escape(root.name)}</h1>",
             f'<details open><summary class="dim">Your cards here <a href="{CARDS}">all your cards</a></summary>'
             f'<iframe src="{CARDS}?repo={quote(REPO)}&amp;embed=1" title="your cards" '
             'style="width:100%;height:16rem;border:0;color-scheme:dark"></iframe></details>',
             table(active)]
    if untracked:
        parts += ['<h2>Not on the print list</h2>', table(untracked)]
    if done:
        parts += ["<h2>Done</h2>", table(done)]
    if deferred:
        parts += [f'<h2>Deferred</h2><p class="dim small">{html.escape(", ".join(deferred))}</p>']

    trees = worktrees(root)
    if trees:
        rows = "".join(
            f'<tr><td>{link(t["path"], t["path"].name)}<td class="small">'
            + ('<span class="ok" title="its branch is in main; uncommitted edits not checked">merged</span>'
               if t["merged"] else '<span class="dim">open</span>')
            + f'<td class="small">{when(t["created"], "dim")}<td class="small">{when(t["touched"])}'
            for t in trees)
        parts += [f'<h2>Worktrees <span class="dim small">{len(trees)}</span></h2>'
                  '<table><tr><th>worktree<th>branch<th>created<th>last touched'
                  f"{rows}</table>"]
    return (f"<!doctype html><meta charset=utf-8><title>{html.escape(root.name)}</title>"
            f"<style>{STYLE}</style>" + "".join(parts)).encode()


def allows(path: Path) -> bool:
    return browsable(path) or servable(path)


def page(path: Path) -> bytes | None:
    return index(Path(path).resolve()) if is_checkout(Path(path)) else None


def home() -> Path:
    return main_checkout()


def layer():
    """The Claude layer's ``view_server`` module. Raises RuntimeError on a box without it."""
    global _layer
    if _layer is None:
        if not LAYER.is_file():
            raise RuntimeError(f"no Claude-layer view server at {LAYER} (set CLAUDE_VIEW_SERVER)")
        spec = importlib.util.spec_from_file_location("view_server", LAYER)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _layer = mod
    return _layer


def url(path: Path, port: int | None = None) -> str:
    return layer().url(path, port or layer().PORT)


def running(port: int | None = None) -> bool | None:
    return layer().running(port or layer().PORT)


def plugin_file() -> Path:
    """The main checkout's copy of this file, which outlives any worktree; this copy while main's lacks ``allows``."""
    main = main_checkout() / "src/shop/serve.py"
    try:
        if "\ndef allows(" in main.read_text():
            return main
    except OSError:
        pass
    return Path(__file__).resolve()


def ensure(port: int | None = None) -> None:
    """Workshop registered as a plugin (``plugin_file``), and the server answering."""
    vs = layer()
    vs.register(PLUGIN, plugin_file())
    vs.ensure(port or vs.PORT)
