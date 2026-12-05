"""Print print-status.md as a report: a summary line, the active short list, lint, then a one-line backlog.

Done and low-priority rows are counted, never listed; deferred projects never appear.

Read-only. Run from the repo root: uv run python .claude/skills/print-status/report.py
Exit 0 always; lint lines are notes for the agent to fix or raise, never a failure.
"""

from __future__ import annotations

import datetime as dt
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
STATUS = ROOT / "print-status.md"
LINK = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
STALE_PRINTING_DAYS = 2


def parse(text: str):
    rows, deferred, section = [], [], "table"
    for line in text.splitlines():
        if line.startswith("## Indefinitely deferred"):
            section = "deferred"
        elif section == "table" and line.startswith("| [") :
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            rows.append(cells)
        elif section == "deferred" and line.startswith("- "):
            deferred.append(line[2:].strip())
    return rows, deferred


def bucket(state: str) -> str:
    """active: on the short list. backlog: not printable yet. quiet: counted, not listed."""
    s = state.lower()
    if "done" in s or "low priority" in s:
        return "quiet"
    if re.search(r"\b(not|never) (yet )?printed\b|not ready|design|draft|prototype|\bdrawn|needs|needed", s):
        return "backlog"
    return "active"


def short(text: str, n: int = 110) -> str:
    text = LINK.sub(r"\1", text)
    return text if len(text) <= n else text[: n - 1].rstrip() + "…"


def slug_link(project: str) -> str:
    links = LINK.findall(project)
    return f"[{links[0][0]}]({links[0][1]})" if links else project


def model_changed(project_dir: str) -> str:
    """Date of the last commit to the project's own 3MFs (not out/printed/), or ''."""
    out = ROOT / project_dir / "out"
    files = [str(p.relative_to(ROOT)) for p in out.glob("*.3mf")] if out.is_dir() else []
    if not files:
        return ""
    got = subprocess.run(["git", "log", "-1", "--format=%cs", "--", *files],
                         cwd=ROOT, capture_output=True, text=True)
    return got.stdout.strip()


def lint(rows, deferred, today: dt.date) -> list[str]:
    out, listed = [], set()
    for cells in rows:
        if len(cells) != 5:
            out.append(f"row has {len(cells)} cells, want 5: {cells[0][:60]}")
            continue
        project, state, last, problems, _ = cells
        last = LINK.sub(r"\1", last)  # a date may link to its frame
        for name, target in LINK.findall(project):
            if not (ROOT / target).exists():
                out.append(f"{name}: link {target} does not exist")
        slug = LINK.findall(project)[0][1].rstrip("/").split("/")[-1] if LINK.findall(project) else project
        listed.add(slug)
        if slug in deferred:
            out.append(f"{slug}: in the table and on the deferred list")
        if last and not DATE.match(last):
            out.append(f"{slug}: last print '{last}' is not YYYY-MM-DD")
        if last and DATE.match(last):
            age = (today - dt.date.fromisoformat(last)).days
            if age < 0:
                out.append(f"{slug}: last print {last} is in the future")
            if "printing" in state.lower() and age > STALE_PRINTING_DAYS:
                out.append(f"{slug}: 'printing' since {last}, {age} days; ask how it went")
        if DATE.match(LINK.sub(r"\1", last)):
            changed = model_changed(LINK.findall(project)[0][1] if LINK.findall(project) else "")
            if changed and changed > LINK.sub(r"\1", last):
                out.append(f"{slug}: 3MF changed {changed}, after the last print; reprint still due?")
        if not last and re.search(r"(?<!not )(?<!never )\b(printed|printing)\b", state.lower()):
            out.append(f"{slug}: state says printed but no last-print date")
    projects = ROOT / "projects"
    on_disk = {m.parent.name for m in [*projects.glob("*/model.*"), *projects.glob("*/*/model.*")]}
    unlisted = sorted(on_disk - listed - set(deferred))
    if unlisted:
        out.append("not listed, add a row (or the user defers it): " + ", ".join(unlisted))
    return out


def main() -> int:
    text = STATUS.read_text()
    rows, deferred = parse(text)
    rows = [c for c in rows if len(c) == 5]
    today = dt.date.today()
    groups: dict[str, list] = {"active": [], "backlog": [], "quiet": []}
    for cells in rows:
        groups[bucket(cells[1])].append(cells)
    m = re.search(r"Updated (\d{4}-\d{2}-\d{2})", text)
    print(f"# Print status, {today}" + (f" (file updated {m.group(1)})" if m else ""))
    print()
    print(f"{len(groups['active'])} active · {len(groups['backlog'])} not printed yet"
          f" · {len(groups['quiet'])} done or low priority (not shown)")
    print()
    print("## Active")
    print()
    print("| Project | State | Last print | Next |")
    print("|---|---|---|---|")
    for project, state, last, problems, notes in groups["active"]:
        nxt = short(notes or problems)
        print(f"| {slug_link(project)} | {state} | {last} | {nxt} |")
    print()
    findings = lint(rows, deferred, today)
    print("## Lint" if findings else "## Lint: clean")
    for f in findings:
        print(f"- {f}")
    print()
    print("## Not printed yet")
    print()
    print(", ".join(f"{LINK.findall(p)[0][0] if LINK.findall(p) else p} ({st})"
                    for p, st, *_ in groups["backlog"]))
    low = [LINK.findall(p)[0][0] if LINK.findall(p) else p
           for p, st, *_ in groups["quiet"] if "low priority" in st.lower()]
    print()
    if low:
        print("Low priority: " + " · ".join(low) + "  ")
    if deferred:
        print("Deferred: " + " · ".join(deferred))
    return 0


if __name__ == "__main__":
    sys.exit(main())
