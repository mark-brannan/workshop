"""Print print-status.md as a report: counts by state, the table, then lint findings.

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
    s = state.lower()
    for key in ("printing", "next", "printed", "done", "needed", "design", "low priority"):
        if key in s:
            return key
    return "other"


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
        if not last and re.search(r"(?<!not )(?<!never )\bprinted\b|\bprinting\b", state.lower()):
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
    today = dt.date.today()
    counts: dict[str, int] = {}
    for cells in rows:
        b = bucket(cells[1] if len(cells) > 1 else "")
        counts[b] = counts.get(b, 0) + 1
    m = re.search(r"Updated (\d{4}-\d{2}-\d{2})", text)
    print(f"# Print status, {today}" + (f" (file updated {m.group(1)})" if m else ""))
    print()
    print(" · ".join(f"{k} {v}" for k, v in sorted(counts.items(), key=lambda kv: -kv[1])))
    print()
    head = [l for l in text.splitlines() if l.startswith("| Project") or l.startswith("|---")]
    print("\n".join(head))
    order = ["printing", "next", "printed", "needed", "design", "other", "low priority", "done"]
    for cells in sorted(rows, key=lambda c: order.index(bucket(c[1])) if len(c) > 1 else 99):
        print("| " + " | ".join(cells) + " |")
    print()
    findings = lint(rows, deferred, today)
    print("## Lint" if findings else "## Lint: clean")
    for f in findings:
        print(f"- {f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
