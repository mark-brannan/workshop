"""One local web server that makes every project's ``out/`` folder a link the user can click.

The desktop app's chat makes ``http://`` links clickable but not ``file://`` ones, and WSL2 hands
``localhost`` through to the Windows browser. So a build's outputs are served at
``http://localhost:<port>/<absolute path>`` by one long-lived server per box, started on first need
(``ensure``) and left running, detached, for every later session and worktree to reuse.

``/`` is an index of the main checkout's projects, and so is any checkout's own folder; ``/cards`` is the user's
board cards, live. It serves
what sits inside a checkout (a folder holding ``projects/`` and ``src/shop/``), dot files apart, or
inside any ``projects/<slug>/out/`` folder, and answers only requests addressed to ``localhost`` or
``127.0.0.1``, so a page on another site cannot reach it through a rebound DNS name.

    python3 src/shop/serve.py [port]    run the server in the foreground (``ensure`` starts it detached)

Standard library only, so the Stop hook can load it without the project's venv.
"""

from __future__ import annotations

import html
import http.server
import inspect
import io
import os
import re
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import parse_qs, quote, urlsplit

PORT = int(os.environ.get("SHOP_VIEW_PORT", "8740"))
HEALTH = "/__shop_view__"
SIGNATURE = b"shop view server\n"
STATE = Path(os.environ.get("SHOP_VIEW_STATE", Path.home() / ".local/state/shop-view"))
CARDS = "/cards"
REPO = "mark-brannan/workshop"
CARDS_TTL = 60  # seconds a board read is reused; one read costs about 6 s
_cards_cache: dict[tuple, tuple[float, bytes]] = {}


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


def cards_page(repo: str = "", embed: bool = False) -> bytes:
    """The user's board cards, live from the Claude layer's ``cards-page`` (it reads ``work-item list``).

    ``repo`` keeps one repo's cards; ``embed`` gives the bare block for the index's frame. A box
    without ``cards-page`` gets a line saying so, never an error page.
    """
    key = (repo, embed)
    hit = _cards_cache.get(key)
    if hit and time.time() - hit[0] < CARDS_TTL:
        return hit[1]
    tool = os.environ.get("SHOP_CARDS_PAGE") or str(Path.home() / ".claude/bin/cards-page")
    args = [sys.executable, tool] + (["--repo", repo] if repo else []) + (["--fragment"] if embed else ["--refresh", "300"])
    try:
        out = subprocess.run(args, capture_output=True, timeout=60).stdout
    except (OSError, subprocess.SubprocessError):
        out = b""
    if not out:
        out = f'<p class="dim small">No cards: {html.escape(tool)} did not answer on this box.</p>'.encode()
    if embed:
        out = (f'<!doctype html><meta charset=utf-8><base target="_top"><meta http-equiv="refresh" content="300">'
               f'<style>{STYLE}body{{margin:0}}</style>').encode() + out
    _cards_cache[key] = (time.time(), out)
    return out


def url(path: Path, port: int = PORT) -> str:
    return f"http://localhost:{port}{quote(Path(path).resolve().as_posix())}"


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory="/", **kw)

    def log_message(self, fmt, *args):  # a quiet server: the log holds only what went wrong
        pass

    def _host_ok(self) -> bool:
        host = (self.headers.get("Host") or "").rsplit(":", 1)[0]
        return host in ("localhost", "127.0.0.1")

    def send_head(self):
        if not self._host_ok():
            self.send_error(403, "localhost only")
            return None
        path = urlsplit(self.path).path
        if path == HEALTH:
            return self._page(SIGNATURE, "text/plain")
        if path == "/":
            return self._page(index(main_checkout()))
        if path == CARDS:
            q = parse_qs(urlsplit(self.path).query)
            repo = q.get("repo", [""])[0]
            if repo and not re.fullmatch(r"[\w.-]+/[\w.-]+", repo):
                self.send_error(400, "repo is owner/name")
                return None
            return self._page(cards_page(repo, "embed" in q))
        target = Path(self.translate_path(self.path))  # the file that would be sent, links followed
        if not (browsable(target) or servable(target)):
            self.send_error(404, "not in a workshop checkout; the index is at /")
            return None
        if path.endswith("/") and is_checkout(target):
            return self._page(index(target.resolve()))
        return super().send_head()

    def end_headers(self):
        # A rebuilt view keeps its URL; without this a clicked link can show the browser's cached old design.
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def _page(self, body: bytes, kind: str = "text/html; charset=utf-8"):
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        return io.BytesIO(body)


def make_server(port: int = PORT) -> http.server.ThreadingHTTPServer:
    return http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler)


def running(port: int = PORT) -> bool | None:
    """True: ours is answering. False: nothing is listening. None: something else holds the port."""
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}{HEALTH}", timeout=2) as r:
            return r.read() == SIGNATURE or None
    except urllib.error.HTTPError:
        return None
    except OSError:
        with socket.socket() as s:
            s.settimeout(1)
            return None if s.connect_ex(("127.0.0.1", port)) == 0 else False


def ensure(port: int = PORT) -> None:
    """Make sure our server is answering on port, starting it detached if not. Raises RuntimeError."""
    state = running(port)
    if state:
        return
    if state is None:
        raise RuntimeError(f"port {port} is held by something other than the shop view server (set SHOP_VIEW_PORT)")
    STATE.mkdir(parents=True, exist_ok=True)
    with open(STATE / "server.log", "ab") as log:  # run as a plain script: stdlib only, so any python3 will do
        p = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), str(port)], cwd="/",
                             stdin=subprocess.DEVNULL, stdout=log, stderr=log, start_new_session=True)
    (STATE / "server.pid").write_text(f"{p.pid}\n")
    for _ in range(50):  # up to 5 s
        if running(port):
            return
        if p.poll() is not None:
            break
        try:
            p.wait(timeout=0.1)
        except subprocess.TimeoutExpired:
            pass
    if not running(port):  # a racing session may have won the port with its own copy; that is ours too
        raise RuntimeError(f"the shop view server did not start on port {port}; see {STATE / 'server.log'}")


def main(argv: list[str]) -> int:
    port = int(argv[0]) if argv else PORT
    with make_server(port) as srv:
        srv.serve_forever()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
