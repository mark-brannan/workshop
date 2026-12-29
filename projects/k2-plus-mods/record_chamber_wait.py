"""Log the K2 Plus chamber wait from cold, and say whether it did what was expected.

    uv run python projects/k2-plus-mods/record_chamber_wait.py record out.csv [seconds]
    uv run python projects/k2-plus-mods/record_chamber_wait.py check out.csv [from_s to_s]

``record`` only reads Moonraker; it sends no gcode, so heating the bed and sending the wait's
three lines are separate acts. Start it first; it ends when the side fan has gone off again,
on a shutdown, after about a minute of failed reads, after ``seconds``, or on Ctrl-C, then prints
the check. A run whose last read failed gets a final ``unreadable`` row, which fails the check.
``check`` reads any CSV with these column names; the wait is the stretch from the first to the last
row with fan2 on.
"""

import csv
import sys
import time

from shop import printer

COLS = ["t_s", "bed", "bed_target", "bed_pwr", "chamber", "chamber_target", "chamber_pwr",
        "fan2", "nozzle", "klippy", "job"]
OBJECTS = ["webhooks", "print_stats", "extruder", "heater_bed", "temperature_sensor chamber_temp",
           "heater_generic chamber_heater", "output_pin fan2"]

COLD_C = 30.0  # a chamber above this at the start is not a cold run (the key565 fault was at 25)
FAN_DUTY = 0.39  # what `M106 P2 S1` reads on output_pin fan2
BED_MIN_C = 84.0
PINNED_PWR, PINNED_S = 0.999, 60  # full power for this long is pinned; a single reading is not
CHAMBER_DONE_C = 48.0  # M191 S50 let go at 48.6 on 2026-12-01
OFF_SAMPLES = 3
BLIND_SAMPLES = 12  # failed reads in a row that end the run; fewer is a network blip


def row(status, t):
    bed, ch = status["heater_bed"], status["heater_generic chamber_heater"]
    return dict(zip(COLS, [
        round(t), bed["temperature"], bed["target"], bed["power"],
        status["temperature_sensor chamber_temp"]["temperature"], ch["target"], ch["power"],
        status["output_pin fan2"]["value"], status["extruder"]["temperature"],
        status["webhooks"]["state"], status["print_stats"]["state"],
    ]))


def record(path, seconds=7200.0, every=5.0, fetch=printer.fetch, clock=time.monotonic, sleep=time.sleep):
    """Poll into ``path``, which must not exist: an earlier run is never overwritten."""
    start, fan_seen, off, misses = clock(), False, 0, 0
    with open(path, "x", newline="") as f:
        out = csv.DictWriter(f, COLS, lineterminator="\n")
        out.writeheader()
        try:
            while clock() - start < seconds:
                try:
                    r = row(fetch(OBJECTS), clock() - start)
                except (OSError, ValueError, KeyError) as e:
                    print(f"no reading: {e}", file=sys.stderr)
                    misses += 1
                    if misses >= BLIND_SAMPLES:
                        break
                else:
                    misses = 0
                    out.writerow(r)
                    f.flush()
                    fan_seen = fan_seen or r["fan2"] > 0
                    off = off + 1 if fan_seen and r["fan2"] == 0 else 0
                    if off >= OFF_SAMPLES or r["klippy"] != "ready":
                        return
                sleep(every)
        except KeyboardInterrupt:
            pass
        if misses:  # a shutdown can stop the reads before any row says so
            out.writerow(dict.fromkeys(COLS, "nan")
                         | {"t_s": round(clock() - start), "klippy": "unreadable", "job": "unreadable"})


def load(path):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(line for line in f if not line.startswith("#")))
    return [{k: v if k in ("klippy", "job") else float(v) for k, v in r.items()} for r in rows]


def check(rows):
    """(name, passed, what was read) for each expectation."""
    on = [i for i, r in enumerate(rows) if r["fan2"] > 0]
    if not on:
        return [("a wait was logged", False, "fan2 never came on")]
    wait = rows[on[0]:on[-1] + 1]
    since, longest = None, 0.0
    for r in wait:
        since = (r["t_s"] if since is None else since) if r["bed_pwr"] >= PINNED_PWR else None
        longest = max(longest, r["t_s"] - since if since is not None else 0.0)
    fans = sorted({round(r["fan2"], 2) for r in wait})
    bed = min(r["bed"] for r in wait)
    power = max(r["bed_pwr"] for r in wait)
    end = max(r["chamber"] for r in wait)
    states = sorted({r["klippy"] for r in rows[on[0]:]})
    return [
        ("cold start", rows[0]["chamber"] <= COLD_C, f"chamber {rows[0]['chamber']:.1f} C at the first row, {wait[0]['chamber']:.1f} C at fan on"),
        (f"fan2 {FAN_DUTY} through the wait", fans == [FAN_DUTY], f"read {', '.join(map(str, fans))}"),
        (f"bed above {BED_MIN_C:.0f} C", bed > BED_MIN_C, f"lowest {bed:.1f} C"),
        ("bed heater not pinned", longest < PINNED_S, f"most {power:.0%}, at full for {longest:.0f} s"),
        (f"chamber reached {CHAMBER_DONE_C:.0f} C", end >= CHAMBER_DONE_C,
         f"{end:.1f} C after {wait[-1]['t_s'] - wait[0]['t_s']:.0f} s"),
        ("klipper stayed ready", states == ["ready"], ", ".join(states)),
    ]


def report(path, span=None):
    rows = load(path)
    if span:
        rows = [r for r in rows if span[0] <= r["t_s"] <= span[1]]
    results = check(rows)
    for name, passed, read in results:
        print(f"{'pass' if passed else 'FAIL'}  {name:30s} {read}")
    return 0 if all(passed for _, passed, _ in results) else 1


def main(args):
    if args[:1] == ["record"] and len(args) in (2, 3):
        record(args[1], *map(float, args[2:]))
        return report(args[1])
    if args[:1] == ["check"] and len(args) in (2, 4):
        return report(args[1], tuple(map(float, args[2:])) or None)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
