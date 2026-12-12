"""A filament ledger for the K2 Plus, read-only on the printer (``shop ledger``).

    shop ledger [show] [--last N] [--no-pull] [--price PER_KG] [--file PATH]
    shop ledger pull [--file PATH]

``pull`` reads the printer's whole job history over Moonraker and upserts it into a JSONL file
outside the repo, ``$XDG_DATA_HOME/shop/ledger.jsonl`` (``~/.local/share/shop/ledger.jsonl``), one
job per line. A job the printer has since forgotten stays in the file: the printer's history does
not outlive a factory reset. ``show`` pulls, then prints the last jobs and a summary of the file.

Grams are the sliced weight scaled by the length actually extruded. A job that carries no sliced
weight gets grams estimated from its length and a density by material, marked ``~``.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import statistics
import sys
import time
from pathlib import Path

from . import printer

PAGE = 200
CM3_PER_M = 2.405  # 1.75 mm filament
# g/cm3, for jobs with no sliced weight. PLA, PETG, ABS, ASA: usual generic values. The filled
# ones: Bambu Lab technical data sheets (ISO 1183); PA6-CF from a retailer's copy of that table.
DENSITY = {"PLA": 1.24, "PETG": 1.27, "ABS": 1.04, "ASA": 1.07,
           "ASA-CF": 1.02, "PETG-CF": 1.25, "PLA-CF": 1.22, "PA6-CF": 1.09, "PA-CF": 1.09}
UNKNOWN_DENSITY = 1.2
DEFAULT_PRICE = 30.0  # per kg: the ``filament_cost`` of the Orca filament profiles in use
RAW = ("job_id", "filename", "status", "filament_used", "print_duration", "total_duration", "start_time", "end_time")
META = ("filament_type", "filament_name", "filament_total", "filament_weight_total", "estimated_time", "slicer")
PULL_ERRORS = (OSError, RuntimeError, ValueError, KeyError)


def default_path() -> Path:
    base = os.environ.get("XDG_DATA_HOME") or str(Path.home() / ".local/share")
    return Path(base) / "shop" / "ledger.jsonl"


def price_per_kg(price: float | None = None) -> tuple[float, str]:
    """The price per kg that cost is figured at, and where it came from.

    The one place to ask a spool inventory for the loaded spool's real price.
    """
    return (DEFAULT_PRICE, "profile default") if price is None else (price, "--price")


def material(rec: dict) -> str:
    first = re.split(r"[;,]", str((rec.get("metadata") or {}).get("filament_type") or ""))[0]
    return first.strip().strip('"').upper() or "?"


def _num(v) -> float | None:
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def grams(job: dict) -> tuple[float, bool]:
    """Grams the job extruded, and whether that is an estimate from length and density."""
    used = _num(job.get("filament_used")) or 0.0
    meta = job.get("metadata") or {}
    weight, total = _num(meta.get("filament_weight_total")), _num(meta.get("filament_total"))
    if used <= 0:
        return 0.0, False
    if weight and total:
        return weight * used / total, False
    return used / 1000 * CM3_PER_M * DENSITY.get(material(job), UNKNOWN_DENSITY), True


def record(job: dict, now: float) -> dict:
    g, estimated = grams(job)
    meta = job.get("metadata") or {}
    return {
        **{k: job.get(k) for k in RAW},
        "metadata": {k: meta[k] for k in META if k in meta},
        "grams": round(g, 2),
        "grams_estimated": estimated,
        "pulled": now,
    }


def key(rec: dict) -> tuple:
    # A factory reset starts the printer's job ids again; the start time tells the old job from the new.
    return rec.get("job_id"), rec.get("start_time")


def fetch_history(api=None, page: int = PAGE) -> list[dict]:
    """Every job in the printer's history. Pages until a short page: the reply's ``count`` is unreliable."""
    api = api or printer.api
    jobs: list[dict] = []
    while True:
        got = api(f"/server/history/list?limit={page}&start={len(jobs)}&order=asc")["jobs"]
        jobs += got
        if len(got) < page:
            return jobs


def _oldest_first(recs) -> list[dict]:
    return sorted(recs, key=lambda r: (r.get("start_time") or 0, str(r.get("job_id"))))


def load(path: Path) -> list[dict]:
    """The ledger's jobs, oldest first."""
    if not path.exists():
        return []
    return _oldest_first(json.loads(line) for line in path.read_text().splitlines() if line.strip())


def pull(path: Path, jobs: list[dict], now: float | None = None) -> dict:
    """Upsert the printer's ``jobs`` into the ledger at ``path``; returns counts. Removes nothing."""
    now = int(time.time()) if now is None else now
    held = {key(r): r for r in load(path)}
    before = dict(held)
    new = changed = 0
    for job in jobs:
        rec = record(job, now)
        old = held.get(key(rec))
        if old is None:
            new += 1
        elif {**old, "pulled": now} == rec:
            continue
        else:
            changed += 1
        held[key(rec)] = rec
    if held != before:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(path.name + ".tmp")
        tmp.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in _oldest_first(held.values())))
        os.replace(tmp, path)
    seen = {key(record(j, now)) for j in jobs}
    return {"printer": len(jobs), "new": new, "changed": changed, "kept": sum(k not in seen for k in held)}


def percentile(sorted_values: list[float], p: float) -> float:
    """Linear interpolation between the closest ranks."""
    at = (len(sorted_values) - 1) * p / 100
    lo = int(at)
    hi = min(lo + 1, len(sorted_values) - 1)
    return sorted_values[lo] + (sorted_values[hi] - sorted_values[lo]) * (at - lo)


def _tally(groups: dict, name: str, rec: dict) -> None:
    g = groups.setdefault(name, {"jobs": 0, "grams": 0.0, "estimated": False})
    g["jobs"] += 1
    g["grams"] += rec["grams"]
    g["estimated"] |= rec["grams_estimated"]


def summarize(recs: list[dict]) -> dict:
    groups: dict = {"all": {}, "status": {}, "material": {}}
    for r in recs:
        _tally(groups["all"], "all", r)
        _tally(groups["status"], r.get("status") or "?", r)
        _tally(groups["material"], material(r), r)
    done = sorted(r["grams"] for r in recs if r.get("status") == "completed")
    return {
        **groups["all"].get("all", {"jobs": 0, "grams": 0.0, "estimated": False}),
        "seconds": sum(r.get("print_duration") or 0 for r in recs),
        "by_status": groups["status"],
        "by_material": groups["material"],
        "completed": {"min": done[0], "median": statistics.median(done), "p90": percentile(done, 90), "max": done[-1]} if done else None,
    }


def _g(value: float, estimated: bool) -> str:
    return f"{'~' if estimated else ''}{value:.1f} g"


def _hm(seconds: float) -> str:
    m = int((seconds or 0) // 60)
    return f"{m // 60}:{m % 60:02d}"


def format_job(r: dict, price: float) -> str:
    when = time.strftime("%Y-%m-%d %H:%M", time.localtime(r["start_time"])) if r.get("start_time") else "-" * 16
    return (f"{when}  {r.get('status') or '?':17s} {_g(r['grams'], r['grams_estimated']):>9s} {r['grams'] * price / 1000:6.2f}"
            f" {_hm(r.get('print_duration')):>6s}  {material(r):8s} {r.get('filename') or '-'}")


def format_summary(s: dict, price: float, source: str) -> str:
    def rows(label: str, groups: dict) -> list[str]:
        order = sorted(groups.items(), key=lambda kv: -kv[1]["grams"])
        return [f"{label if i == 0 else '':9s}{name:17s} {_g(g['grams'], g['estimated']):>10s}  {g['jobs']:4d} jobs" for i, (name, g) in enumerate(order)]

    lines = [
        f"total    {s['jobs']} jobs  {_g(s['grams'], s['estimated'])}  cost {s['grams'] * price / 1000:.2f}  {_hm(s['seconds'])} printing",
        f"price    {price:g} per kg, {source}: not what any spool cost",
        *rows("status", s["by_status"]),
        *rows("material", s["by_material"]),
    ]
    if s["completed"]:
        c = s["completed"]
        lines.append(f"completed jobs, grams: min {c['min']:.1f}  median {c['median']:.1f}  90th percentile {c['p90']:.1f}  max {c['max']:.1f}")
    return "\n".join(lines)


QUOTE = {
    "grams": re.compile(r"; (?:total )?filament used \[g\] = (.+)"),
    "cost": re.compile(r"; (?:total )?filament cost = (.+)"),
    "price": re.compile(r"; filament_cost = (.+)"),
    "time": re.compile(r"; estimated printing time \([^)]*\) = (.+)"),
}


def gcode_quote(lines) -> dict:
    """Grams, cost, price per kg and estimated time from OrcaSlicer's own comment lines; absent ones left out.

    A ``total`` line wins over the per-filament one, whose values are summed. Prices that differ
    between filaments are left out.
    """
    found: dict = {}
    for line in lines:
        if not line.startswith("; "):
            continue
        for name, pattern in QUOTE.items():
            m = pattern.match(line)
            if m and (name not in found or "total" in line):
                found[name] = m.group(1).strip()
    quote: dict = {}
    for name in ("grams", "cost"):
        values = [_num(v) for v in found.get(name, "").split(",")]
        if all(v is not None for v in values):
            quote[name] = sum(values)
    prices = {_num(v) for v in found.get("price", "").split(",")}
    if len(prices) == 1 and None not in prices:
        quote["price"] = prices.pop()
    if "time" in found:
        quote["time"] = found["time"]
    return quote


def format_quote(q: dict) -> str:
    """One line for ``shop slice``; empty when the g-code carried none of it."""
    parts = []
    if "grams" in q:
        parts.append(f"{q['grams']:.2f} g")
    if "cost" in q:
        parts.append(f"cost {q['cost']:.2f}" + (f" at {q['price']:g} per kg (profile price)" if "price" in q else ""))
    if "time" in q:
        parts.append(q["time"])
    return "quote: " + "  ".join(parts) if parts else ""


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="shop ledger", description=__doc__.splitlines()[0])
    ap.add_argument("cmd", nargs="?", choices=("show", "pull"), default="show",
                    help="show: pull, then print jobs and a summary (default). pull: only update the file")
    ap.add_argument("--file", type=Path, help="the ledger file (default $XDG_DATA_HOME/shop/ledger.jsonl)")
    ap.add_argument("--last", type=int, default=20, help="how many jobs to list, newest last (default 20)")
    ap.add_argument("--no-pull", action="store_true", help="print from the file without asking the printer")
    ap.add_argument("--price", type=float, help=f"price per kg to figure cost at (default {DEFAULT_PRICE:g})")
    a = ap.parse_args(argv)
    path = a.file or default_path()
    if a.cmd == "pull" or not a.no_pull:
        try:
            n = pull(path, fetch_history())
        except PULL_ERRORS as e:
            print(f"pull failed, printing the file as it was: {e}", file=sys.stderr)
            if a.cmd == "pull":
                return 1
        else:
            if a.cmd == "pull":
                print(f"{n['printer']} jobs on the printer: {n['new']} new, {n['changed']} changed; "
                      f"{n['kept']} more kept that it has forgotten  {path}")
                return 0
    recs = load(path)
    if not recs:
        print(f"no jobs in {path}")
        return 0
    price, source = price_per_kg(a.price)
    for r in recs[-a.last:] if a.last > 0 else []:
        print(format_job(r, price))
    print()
    print(format_summary(summarize(recs), price, source))
    print(f"file     {path}")
    return 0
