#!/usr/bin/env python3
"""Stop guard: a turn that touched a project ends with a link the user can click to its fresh 3D view.

A project counts as touched when, this turn (everything after the user's last prompt), an edit landed on
any file under ``projects/<slug>/``, ``shop build`` ran on it, or any file under it changed on disk since
the prompt (so a script's writes count too; caches and hidden folders such as ``__pycache__`` do
not, nor do files git reports unchanged from HEAD, which is how a merge or pull's files look). For each touched project, in any worktree:

  1. its views (``out/<slug>_3d.html``, ``out/<slug>_<name>_3d.html``) all older than its newest model
     source, or none built: block, and say to run ``shop build projects/<slug>``;
  2. otherwise the turn's own words must carry one view's ``http://localhost`` link (``shop.serve``, through the Claude layer's ``view-server``),
     and that server must be answering: block, naming the exact links to give, or ``shop view --ensure``.
     The hook only reads; it never starts the server.

Whenever the turn does end, the hook itself shows the user the links as a system message, so the link
reaches the user whatever the agent wrote. A second stop in a row (``stop_hook_active``) is let through
rather than looping, with that message (or, for a stale view, that it is stale).
Standard library only; a hook must not depend on the project's venv. Anything it cannot read lets the
turn end: it guards a convenience, not safety.
"""
from __future__ import annotations

import importlib.util
import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

SERVE = Path(__file__).resolve().parents[2] / "src" / "shop" / "serve.py"
BUILD = re.compile(r"\bshop\s+build\s+((?:[^\s;&|]+\s*)+)")
EDIT_TOOLS = ("Edit", "Write", "MultiEdit", "NotebookEdit")


def _serve():
    spec = importlib.util.spec_from_file_location("shop_serve", SERVE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _is_prompt(entry: dict) -> bool:
    if entry.get("type") != "user" or entry.get("isSidechain") or entry.get("isMeta"):
        return False
    content = entry.get("message", {}).get("content")
    if isinstance(content, str):
        return True
    return isinstance(content, list) and not any(isinstance(b, dict) and b.get("type") == "tool_result" for b in content)


def this_turn(transcript: Path) -> tuple[list[dict], float | None]:
    """This turn's assistant entries, and when its prompt was sent (epoch seconds; None when unknown)."""
    entries = []
    for line in transcript.read_text(errors="replace").splitlines():
        try:
            entries.append(json.loads(line))
        except ValueError:
            continue
    last = max((i for i, e in enumerate(entries) if _is_prompt(e)), default=-1)
    since = None
    if last >= 0:
        try:
            since = datetime.fromisoformat(str(entries[last].get("timestamp")).replace("Z", "+00:00")).timestamp()
        except ValueError:
            pass
    return [e for e in entries[last + 1:] if e.get("type") == "assistant" and not e.get("isSidechain")], since


def differs_from_head(cwd: Path) -> set[Path] | None:
    """Files under ``projects/`` git reports changed from HEAD or untracked; None where git cannot say.

    A merge or pull rewrites files on disk and commits them: clean against HEAD, so not this session's work."""
    def git(*args: str) -> list[str]:
        p = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, timeout=10, check=True)
        return [n for n in p.stdout.split("\0") if n]
    try:
        names = git("diff", "--relative", "--name-only", "-z", "HEAD", "--", "projects")
        names += git("ls-files", "-o", "--exclude-standard", "-z", "--", "projects")
    except (OSError, subprocess.SubprocessError):
        return None
    return {cwd / n for n in names}


def changed_on_disk(cwd: Path, since: float | None) -> list[Path]:
    """Projects under cwd with any file modified after since, leaving out what git says is unchanged from HEAD."""
    root = cwd / "projects"
    if since is None or not root.is_dir():
        return []
    dirty = differs_from_head(cwd)
    out = []
    for proj in sorted(d for d in root.iterdir() if d.is_dir()):
        try:
            if any(f.stat().st_mtime > since for f in proj.rglob("*")
                   if f.is_file() and not _cache(f.relative_to(proj)) and (dirty is None or f in dirty)):
                out.append(proj)
        except OSError:
            continue
    return out


def _cache(rel: Path) -> bool:
    """True for a path inside a hidden or cache folder (``__pycache__``, ``.pytest_cache``): a test run, not work."""
    return any(part.startswith((".", "__pycache__")) for part in rel.parts[:-1]) or rel.name.startswith(".")


def _blocks(turn: list[dict]):
    for e in turn:
        for b in e.get("message", {}).get("content") or []:
            if isinstance(b, dict):
                yield b


def projects(turn: list[dict], cwd: Path) -> list[Path]:
    """Project folders this turn edited a file in, or ran ``shop build`` on, in first-seen order."""
    found: dict[Path, None] = {}
    for b in _blocks(turn):
        if b.get("type") != "tool_use":
            continue
        inp = b.get("input") or {}
        if b.get("name") in EDIT_TOOLS:
            f = Path(str(inp.get("file_path") or inp.get("notebook_path") or ""))
            f = f if f.is_absolute() else cwd / f
            parts = f.parts
            for i in range(len(parts) - 2):
                if parts[i] == "projects":
                    if not parts[i - 1].startswith("."):   # ~/.claude/projects is the harness's own store, not the shop's
                        found.setdefault(Path(*parts[:i + 2]), None)
                    break
        elif b.get("name") == "Bash":
            for m in BUILD.finditer(str(inp.get("command") or "")):
                for arg in m.group(1).split():
                    p = (Path(arg) if Path(arg).is_absolute() else cwd / arg).resolve()
                    if p.parent.name == "projects":
                        found.setdefault(p, None)
    return [p for p in found if p.is_dir()]


def views(proj: Path) -> list[Path]:
    """The project's 3D views: ``out/<slug>_3d.html`` and any named ``out/<slug>_<name>_3d.html``."""
    return sorted((proj / "out").glob(f"{proj.name}*_3d.html"))


def drawn(proj: Path) -> bool:
    """True where the project has something a view is drawn from; notes, configs and plotting scripts alone have none."""
    return any(proj.glob("*.scad")) or any((proj / n).is_file() for n in ("model.py", "assembly.py"))


def stale(proj: Path, pages: list[Path]) -> bool:
    if not pages:
        return True
    newest = max((f.stat().st_mtime for f in proj.iterdir() if f.is_file() and f.suffix in (".scad", ".py")), default=0)
    return newest > max(p.stat().st_mtime for p in pages)


def said(turn: list[dict]) -> str:
    return "\n".join(str(b.get("text") or "") for b in _blocks(turn) if b.get("type") == "text")


def main() -> int:
    try:
        ev = json.loads(sys.stdin.read() or "{}")
        turn, since = this_turn(Path(ev["transcript_path"]))
        cwd = Path(ev.get("cwd") or ".")
        found = list(dict.fromkeys(projects(turn, cwd) + changed_on_disk(cwd.resolve(), since)))
    except (OSError, KeyError, ValueError, TypeError):
        return 0
    found = [p for p in found if drawn(p) or views(p)]
    if not found:
        return 0
    text = said(turn)
    problems, links = [], []
    try:
        serve = _serve()
        serve.layer()
    except (RuntimeError, OSError):  # no Claude-layer view server on this box: nothing to link to
        return 0
    up = None
    for proj in found:
        pages = views(proj)
        if stale(proj, pages):
            problems.append(f"the 3D view of {proj.name} is older than its model: run `shop build projects/{proj.name}`, "
                            f"then end your reply with the link `shop view projects/{proj.name}` prints")
            continue
        urls = [serve.url(p) for p in pages]
        links.append(f"{proj.name}: " + " ".join(urls))
        if up is None:
            up = serve.running() is True
        if not up:
            problems.append(f"the view server is down, so {proj.name}'s link will not open: run `shop view --ensure`")
        if not any(u in text for u in urls):
            problems.append(f"end your reply with the link to {proj.name}'s 3D view, as given: " + " or ".join(urls))
    shown = "3D view " + " · ".join(links or problems)
    if problems and not ev.get("stop_hook_active"):
        print(json.dumps({"decision": "block", "reason": "This turn worked on a project. " + "; ".join(problems) + "."}))
    else:  # the turn ends here: the user gets the link from the hook itself, whatever the reply said
        print(json.dumps({"systemMessage": shown}))
    return 0

if __name__ == "__main__":
    sys.exit(main())
