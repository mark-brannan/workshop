#!/usr/bin/env python3
"""The shop's cords: stop the whole shop, or only its printers.

    shop stop                 everything in the shop: every ``shop watch`` on this box, then every printer
    shop printer stop         every printer (and the watchers, which only ever drive a printer)
    shop printer stop k2      one printer, by name
    shop stop status          one line per printer: its own word on its state
    shop stop reset           the user's: clear the pulled mark so jobs may start again
    shop stop pause           pause a running print, resumable; exit 0 only once the printer says paused.
                              Gives up after 10 s in all (``status`` 3 s), so a hard stop that follows starts within about 14 s.
                              Once the printer says paused, ends every ``shop watch`` on this box (a watcher reads paused as a fault): start it again after the resume.
                              On any other exit the watchers keep running

No questions, no preflight. A pull always stops something: a name no printer has stops every printer.
Pulling twice does no harm. The watchers end first, so no fault recovery restarts a job. A stopped
printer has heaters and motors off and Z unhomed; nothing moves again until a firmware restart.
A pull leaves a mark that ``shop watch`` start, soak and fault restart refuse on until ``reset``.

Exit 0 only when every printer asked for says shutdown; 2 when a stop was sent but not confirmed;
1 when no path reached a printer. The last line printed is the whole result. One printer takes 40 s at most.

Standard library only, and runnable as a plain file (``python3 src/shop/stop.py``), so a pull
needs no virtualenv. ``scripts/workshop-andon`` is the one door in from outside the shop. A new printer is one more entry in ``PRINTERS``. The printer's address is fixed
here and redirects are refused, so this command can never be pointed, or led, somewhere else with the key.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from collections.abc import Callable, Iterator
from pathlib import Path

DOWN, UNCONFIRMED, UNREACHED = "down", "unconfirmed", "unreached"
POWER_OFF = "Power switch on the back."
WATCHERS = r"shop watch( |$)"  # what a running watcher's command line holds
MARK = Path.home() / ".local/state/shop/stopped"
TIMEOUT = 3
PAUSE_BUDGET = 10  # seconds for the whole pause verb; andon runs it, then status, before a hard stop, so these two are the delay
STATUS_BUDGET = 3  # seconds for a status answer, which andon asks for right after the pause
PAUSE_TIMEOUT = 2  # seconds for one request of either; the paths alternate, so a hung direct route costs one wait
GRACE = 0.25  # seconds a request may run past its timeout before it is abandoned, for a reply that trickles in
BUDGET = 40  # seconds for one printer, sends and confirmation; whatever pulls the cord for everything gives it 45

K2_HOST = "192.168.0.190"
K2_DIRECT = f"http://{K2_HOST}:7125"  # Moonraker; drops a call now and then, so every path is tried twice
K2_PROXY = f"http://{K2_HOST}:4408"  # the web proxy, which wants the key
K2_SSH = f"root@{K2_HOST}"
K2_KEYFILE = Path.home() / ".config/secrets/k2plus_api_key.env"
SSH_STOP = ("import urllib.request as u;"
            "u.urlopen(u.Request('http://127.0.0.1:7125/printer/emergency_stop',data=b'',method='POST'),timeout=5);"
            "print('ok')")


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None  # a redirect would carry the key to wherever it points


OPENER = urllib.request.build_opener(NoRedirect)


def k2_key() -> str | None:
    try:
        for line in K2_KEYFILE.read_text().splitlines():
            if line.startswith("K2PLUS_API_KEY="):
                return line.split("=", 1)[1].strip()
    except OSError:
        pass
    return os.environ.get("K2PLUS_API_KEY")


def http(base: str, path: str, post: bool = False, key: str | None = None, timeout: float | None = None):
    req = urllib.request.Request(base + path, data=b"" if post else None, headers={"X-Api-Key": key} if key else {},
                                 method="POST" if post else "GET")
    with OPENER.open(req, timeout=timeout or TIMEOUT) as r:
        return json.load(r)["result"]


def ssh_stop() -> None:
    cmd = ["ssh", "-o", "BatchMode=yes", "-o", f"ConnectTimeout={TIMEOUT}", "-o", "LogLevel=ERROR", "--", K2_SSH, "python3", "-c", SSH_STOP]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=TIMEOUT * 3)
    if r.returncode:
        raise RuntimeError(r.stderr.strip() or f"ssh exit {r.returncode}")


def k2_paths() -> Iterator[tuple[str, Callable[[], object]]]:
    """Every way to reach the K2's emergency stop, most direct first."""
    key = k2_key()
    yield "moonraker direct", lambda: http(K2_DIRECT, "/printer/emergency_stop", post=True)
    if key:
        yield "web proxy", lambda: http(K2_PROXY, "/printer/emergency_stop", post=True, key=key)
    yield "ssh", ssh_stop


class Routes:
    """The ways to the K2's Moonraker, direct then the proxy when there is a key. Under a deadline the route
    that last answered goes first, so a hung direct route costs one wait, not one per call."""

    def __init__(self) -> None:
        key = k2_key()
        self.paths: list[tuple[str, str | None]] = [(K2_DIRECT, None)] + ([(K2_PROXY, key)] if key else [])
        self.good: tuple[str, str | None] | None = None

    def order(self) -> list[tuple[str, str | None]]:
        return ([self.good] if self.good in self.paths else []) + [p for p in self.paths if p != self.good]


def http_within(base: str, path: str, post: bool = False, key: str | None = None, timeout: float = TIMEOUT):
    """``http`` that also bounds the whole request: a socket timeout bounds each wait, so a reply that trickles in
    could run on. Gives up ``GRACE`` s after ``timeout`` with TimeoutError; the abandoned request may still land."""
    box: list = []

    def run() -> None:
        try:
            box.append((True, http(base, path, post=post, key=key, timeout=timeout)))
        except BaseException as e:  # noqa: BLE001
            box.append((False, e))

    t = threading.Thread(target=run, daemon=True)
    t.start()
    t.join(timeout + GRACE)
    if not box:
        raise TimeoutError(f"no complete reply in {timeout:.1f} s")
    ok, value = box[0]
    if ok:
        return value
    raise value


def k2_query(what: str, field: str, until: float | None = None, per: float | None = None, routes: Routes | None = None) -> str | None:
    """One field of one Moonraker object, by any path that answers; None when none does.
    Without ``until``: direct then proxy, each tried twice, one socket timeout a try (``stop``'s way).
    With ``until`` (a ``time.monotonic()`` deadline): the paths alternate, the one that answered last first, no try
    starts after it, and each request is cut to what is left, plus ``GRACE`` s for the last."""
    path = f"/printer/objects/query?{what}"
    if until is None:
        key = k2_key()
        for base, k in ((K2_DIRECT, None), (K2_PROXY, key)):
            if base == K2_PROXY and not key:
                continue
            for _ in range(2):
                try:
                    return http(base, path, key=k)["status"][what].get(field)
                except Exception:  # noqa: BLE001
                    time.sleep(0.5)
        return None
    routes = routes or Routes()
    for i in range(2):
        if i:
            time.sleep(max(0, min(0.5, until - time.monotonic())))  # a refused or dropped call fails at once: give it a moment
        for route in routes.order():
            left = until - time.monotonic()
            if left <= 0:
                return None
            try:
                value = http_within(route[0], path, key=route[1], timeout=min(per or TIMEOUT, left))["status"][what].get(field)
            except Exception:  # noqa: BLE001
                continue
            routes.good = route
            return value
    return None


def k2_state(budget: float | None = None) -> str | None:
    """Klipper's state in the printer's own word, by any path that answers; None when none does."""
    return k2_query("webhooks", "state", None if budget is None else time.monotonic() + budget, PAUSE_TIMEOUT)


def k2_print_state(until: float | None = None, routes: Routes | None = None) -> str | None:
    """The print job's state in Moonraker's word (printing, paused, standby, ...); None when no path answers."""
    return k2_query("print_stats", "state", until, PAUSE_TIMEOUT, routes)


def pause_k2() -> int:
    """Pause the K2's print and confirm it by the printer's word. 0 only when it says paused (or already did).

    The whole verb has one deadline, ``PAUSE_BUDGET`` seconds, so it says its own result before ``andon`` gives up on a
    cord (45 s) and the hard stop does not wait long on it: no request starts after it, each is cut to what is left, and
    the last may run ``GRACE`` s over. So the verb ends within ``PAUSE_BUDGET`` + ``GRACE`` s (10.25 s), ``status`` within 3.25 s.
    """
    until = time.monotonic() + PAUSE_BUDGET
    routes = Routes()
    state = k2_print_state(until, routes)
    if state == "paused":
        print("pause k2 already paused")
        return 0
    if state is None:
        print("pause k2 NOT PAUSED: the printer does not answer, so nothing was sent")
        return 1
    if state != "printing":
        print(f"pause k2 NOT PAUSED: nothing printing (printer says {state})")
        return 1
    maybe, error = False, None
    for base, k in routes.order():
        left = until - time.monotonic()
        if left <= 0:
            error = "out of time"
            break
        try:
            http_within(base, "/printer/print/pause", post=True, key=k, timeout=min(PAUSE_TIMEOUT, left))
            maybe, error = True, None
        except urllib.error.HTTPError as e:  # the printer answered and said no
            error = f"{type(e).__name__}: {e}"
        except Exception as e:  # noqa: BLE001
            error = f"{type(e).__name__}: {e}"
            # Moonraker answers only after the pause macro ends, and drops replies now and then. urllib wraps an error
            # in connecting or sending in URLError: nothing reached the printer, so the next path may try. Any other
            # (a read timeout, a dropped connection) may have taken the pause, so it is never sent again.
            maybe = not isinstance(e, urllib.error.URLError)
        if error:
            print(f"pause k2: {base} failed: {error}", file=sys.stderr)
        if maybe:
            break
    while True:
        state = k2_print_state(until, routes)
        if state == "paused":
            ended = end_watchers()  # only now: a watcher reads paused as a fault and ends itself, so end them with the print
            print("pause k2 paused" + ("; shop watch ended, start it again after resuming" if ended else ""))  # the last line is the whole result
            return 0
        if not maybe or until - time.monotonic() <= 1:
            break
        time.sleep(1)
    if not maybe:
        print(f"pause k2 NOT PAUSED: the printer refused or did not take the pause ({error})")
        return 1
    took = "took the pause" if error is None else "may have taken the pause"
    if state is None:
        print(f"pause k2 NOT CONFIRMED: the printer {took}, then stopped answering; it may or may not be paused. A shop watch may still be running")
    else:
        print(f"pause k2 NOT PAUSED: the printer {took} but still says {state} after {PAUSE_BUDGET:.0f} s. A shop watch may still be running and will end itself if the pause takes")
    return 1


def stop_k2() -> str:
    """Emergency-stop the K2 Plus by the first path that takes it, then ask the printer whether it is down."""
    taken, began = None, time.monotonic()
    for name, call in k2_paths():
        for attempt in (1, 2):
            if time.monotonic() - began > BUDGET * 0.7:
                break
            try:
                call()
                taken = name
                break
            except Exception as e:  # noqa: BLE001
                print(f"stop  k2: {name} try {attempt} failed: {type(e).__name__}: {e}", file=sys.stderr)
        if taken:
            break
    state = None
    for i in range(5):
        if i and time.monotonic() - began > BUDGET:
            break
        state = k2_state()
        if state == "shutdown":
            print(f"stop  k2 is shut down (e-stop by {taken or 'none; it was down already'}): heaters and motors off, Z unhomed")
            return DOWN
        time.sleep(1)
    if taken:
        print(f"stop  k2 e-stop sent by {taken}, NOT CONFIRMED: printer says {state or 'nothing'}. {POWER_OFF}")
        return UNCONFIRMED
    print(f"stop  k2 NOT STOPPED: no path reached it. {POWER_OFF}")
    return UNREACHED


PRINTERS: dict[str, Callable[[], str]] = {"k2": stop_k2}
STATES: dict[str, Callable[[], str | None]] = {"k2": lambda: k2_state(budget=STATUS_BUDGET)}


def end_watchers() -> bool:
    """End every ``shop watch`` on this box. They are not per printer yet, so a pull on one printer ends them all."""
    try:
        return subprocess.run(["pkill", "-f", WATCHERS], capture_output=True, timeout=10).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def mark(what: str) -> None:
    try:
        MARK.parent.mkdir(parents=True, exist_ok=True)
        MARK.write_text(f"{time.strftime('%Y-%m-%dT%H:%M:%S%z')} {what}\n")
    except OSError as e:
        print(f"stop  could not leave the pulled mark ({e})", file=sys.stderr)


def pulled() -> str | None:
    """When the cord was pulled and on what, while the mark stands; None once the user has reset it."""
    try:
        return MARK.read_text().strip() or "at an unknown time"
    except OSError:
        return None


def pull(names: list[str] | tuple[str, ...] = (), what: str = "shop") -> int:
    unknown = [n for n in names if n not in PRINTERS]
    chosen = [n for n in names if n in PRINTERS]
    if unknown or not chosen:
        if unknown:
            print(f"stop  no printer named {', '.join(unknown)} (have: {', '.join(PRINTERS)}); stopping every printer")
        chosen = list(PRINTERS)
    mark(what if what == "shop" else "printer " + " ".join(chosen))
    if end_watchers():
        print("stop  shop watch ended on this box")
    results = {name: PRINTERS[name]() for name in chosen}
    said = ", ".join(f"{n} {r}" for n, r in results.items())
    if set(results.values()) == {DOWN}:
        print(f"stop  STOPPED, all confirmed: {said}")  # the last line is the whole result, for whatever called
        return 0
    print(f"stop  NOT ALL STOPPED: {said}. {POWER_OFF}")
    return 1 if UNREACHED in results.values() else 2


def printer_main(argv: list[str]) -> int:
    """``shop printer stop [name ...]``"""
    return pull(argv, what="printer")


def main(argv: list[str]) -> int:
    """``shop stop [status|reset]``"""
    verb = argv[0] if argv else ""
    if verb in ("-h", "--help"):
        print(__doc__)
        return 64
    if verb == "status":
        for name, state in STATES.items():
            print(f"{name}  {state() or 'no answer'}")
        print(f"cord  {'pulled ' + pulled() if pulled() else 'not pulled'}")
        return 0
    if verb == "pause":
        return pause_k2()
    if verb == "reset":
        was = pulled()
        MARK.unlink(missing_ok=True)
        print(f"stop  mark cleared (was: {was})" if was else "stop  no mark to clear")
        return 0
    return pull()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
