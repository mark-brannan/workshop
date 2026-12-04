"""The shop's cords: stop the whole shop, or only its printers.

    shop stop                 everything in the shop: every printer, then every ``shop watch`` running on this box
    shop printer stop         every printer
    shop printer stop k2      one printer, by name

No questions, no preflight. A stopped printer has heaters and motors off and Z unhomed; nothing moves
again until a firmware restart. Exit 0 only when every printer asked for confirms shutdown.
A pull always stops something: a name no printer has stops every printer. Pulling twice does no harm.
A new printer is one more entry in ``PRINTERS``.
"""

from __future__ import annotations

import os
import signal
import subprocess
import sys
import time
from collections.abc import Callable

from .printer import api, fetch

POWER_OFF = "not confirmed: switch it off at the back"
WATCHERS = "shop watch"  # what a running watcher's command line holds


def stop_k2() -> bool:
    """Emergency-stop the K2 Plus; True once it reports shutdown."""
    try:
        api("/printer/emergency_stop", {}, timeout=10)
    except Exception as e:  # noqa: BLE001  the check below decides, whatever the request did
        print(f"stop  k2 request failed ({type(e).__name__}: {e}); checking the printer")
    for _ in range(5):
        try:
            if fetch(["webhooks"])["webhooks"]["state"] == "shutdown":
                return True
        except Exception:  # noqa: BLE001
            pass
        time.sleep(1)
    return False


PRINTERS: dict[str, Callable[[], bool]] = {"k2": stop_k2}


def stop_printers(names: list[str] | tuple[str, ...] = ()) -> bool:
    """Stop the named printers, or all of them; True when every one confirms shutdown."""
    unknown = [n for n in names if n not in PRINTERS]
    chosen = [n for n in names if n in PRINTERS]
    if unknown or not chosen:
        if unknown:
            print(f"stop  no printer named {', '.join(unknown)} (have: {', '.join(PRINTERS)}); stopping every printer")
        chosen = list(PRINTERS)
    ok = True
    for name in chosen:
        down = PRINTERS[name]()
        print(f"stop  {name} " + ("is shut down: heaters and motors off, Z unhomed" if down else POWER_OFF))
        ok = ok and down
    return ok


def stop_watchers() -> int:
    """End every ``shop watch`` running on this box, so none restarts a job; how many were told to end."""
    r = subprocess.run(["pgrep", "-f", WATCHERS], capture_output=True, text=True, timeout=10)
    told = 0
    for pid in (int(p) for p in r.stdout.split() if p.isdigit()):
        if pid == os.getpid():
            continue
        try:
            os.kill(pid, signal.SIGTERM)
            told += 1
        except OSError:
            pass
    return told


def printer_main(argv: list[str]) -> int:
    """``shop printer stop [name ...]``"""
    return 0 if stop_printers(argv) else 1


def main(argv: list[str]) -> int:
    """``shop stop``"""
    if argv and argv[0] in ("-h", "--help"):
        print(__doc__)
        return 2
    ok = stop_printers()
    try:
        print(f"stop  {stop_watchers()} shop watch process(es) on this box told to end")
    except Exception as e:  # noqa: BLE001
        print(f"stop  could not look for shop watch processes ({type(e).__name__}: {e})")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
