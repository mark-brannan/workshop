#!/usr/bin/env python3
"""Stop guard: a turn that worked on a model ends with a link the user can click to its fresh 3D view.

Reads this turn of the session transcript (everything after the user's last prompt). A project counts as
worked on when the turn edited a model source in it (a ``.scad`` or ``.py`` under ``projects/<slug>/``,
outside ``out/``) or ran ``shop build`` on it. For each such project, in any worktree:

  1. its views (``out/<slug>_3d.html``, ``out/<slug>_<name>_3d.html``) all older than its newest model source,
     or none built: block, and say to run
     ``shop build projects/<slug>``;
  2. otherwise the turn's own words must carry the view's ``http://localhost`` link (``shop.serve``,
     started here if down) for one of them: block once, naming the exact links to give.

A second stop in a row (``stop_hook_active``) is let through rather than looping, but the user is
still shown the link (or that the view is stale) as a system message, so the link is never missing.
Standard library only; a hook must not depend on the project's venv. Anything it cannot read lets
the turn end: it guards a convenience, not safety.
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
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


def this_turn(transcript: Path) -> list[dict]:
    entries = []
    for line in transcript.read_text(errors="replace").splitlines():
        try:
            entries.append(json.loads(line))
        except ValueError:
            continue
    last = max((i for i, e in enumerate(entries) if _is_prompt(e)), default=-1)
    return [e for e in entries[last + 1:] if e.get("type") == "assistant" and not e.get("isSidechain")]


def _blocks(turn: list[dict]):
    for e in turn:
        for b in e.get("message", {}).get("content") or []:
            if isinstance(b, dict):
                yield b


def projects(turn: list[dict], cwd: Path) -> list[Path]:
    """Project folders this turn edited a model source in, or ran ``shop build`` on, in first-seen order."""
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
                if parts[i] == "projects" and parts[i + 2] != "out" and f.suffix in (".scad", ".py"):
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
        turn = this_turn(Path(ev["transcript_path"]))
        cwd = Path(ev.get("cwd") or ".")
        found = projects(turn, cwd)
    except (OSError, KeyError, ValueError, TypeError):
        return 0
    if not found:
        return 0
    text = said(turn)
    problems, links = [], []
    serve = _serve()
    for proj in found:
        pages = views(proj)
        if stale(proj, pages):
            problems.append(f"the 3D view of {proj.name} is older than its model: run `shop build projects/{proj.name}`, "
                            f"then end your reply with the link `shop view projects/{proj.name}` prints")
            continue
        try:
            serve.ensure()
        except (RuntimeError, OSError) as e:
            problems.append(f"no link to {proj.name}'s 3D view: {e}")
            continue
        urls = [serve.url(p) for p in pages]
        links.append(f"{proj.name}: " + " ".join(urls))
        if not any(u in text for u in urls):
            problems.append(f"end your reply with the link to {proj.name}'s 3D view, as given: " + " or ".join(urls))
    if not problems:
        return 0
    if ev.get("stop_hook_active"):
        shown = links or problems
        print(json.dumps({"systemMessage": "3D view " + " · ".join(shown)}))
        return 0
    print(json.dumps({"decision": "block", "reason": "This turn worked on a model. " + "; ".join(problems) + "."}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
