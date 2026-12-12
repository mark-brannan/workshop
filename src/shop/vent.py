"""The workshop's outside exhaust fan, switched through Home Assistant (``shop vent``).

    shop vent                  the fan's state, as Home Assistant sees it
    shop vent on | off         switch it now
    shop vent purge [--min N]  on now; Home Assistant switches it off after N minutes (default PURGE_MIN)
    shop vent plan <material>  what a job of that material does with the fan, at start and at the end

The fan pulls the chamber's air out through the duct (``projects/k2-plus-mods/rear-exhaust.md``).
It is off while the chamber is held hot and on for the purge (owner, 2026-11-30). The purge's
off-timer runs in Home Assistant (``script.workshop_vent_purge``), so a box that sleeps or a
watcher that dies never leaves the fan running. ``shop watch`` calls ``at_start`` and ``at_end``;
a vent call that fails prints a ``vent WARN`` line and never fails the print.

The fan is an Enbrighten WiFi plug (Tuya inside, through Home Assistant's Tuya integration); its config lives in
``~/home-automation`` (``docs/workshop-vent-fan.md``). The address is fixed and redirects are
refused, so the token is sent nowhere else.
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

HA_URL = os.environ.get("HOME_ASSISTANT_URL", "http://192.168.0.142")
TOKEN_FILE = Path.home() / ".config/secrets/home_assistant_token.env"
ENTITY = os.environ.get("WORKSHOP_VENT_ENTITY", "switch.workshop_exhaust_fan")
PURGE_SCRIPT = "script.workshop_vent_purge"
PURGE_MIN = 5  # 4.6 chamber volumes clear 99%, under 3 min even at 10 m3/h (rear-exhaust.md); 5 for margin
HIGH_TEMP = ("ASA", "ABS")
TIMEOUT = 10


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None  # a redirect would carry the token to wherever it points


OPENER = urllib.request.build_opener(NoRedirect)


def _token() -> str:
    if os.environ.get("HOME_ASSISTANT_TOKEN"):
        return os.environ["HOME_ASSISTANT_TOKEN"]
    for line in TOKEN_FILE.read_text().splitlines():
        if line.startswith("HOME_ASSISTANT_TOKEN="):
            return line.split("=", 1)[1].strip()
    raise RuntimeError(f"HOME_ASSISTANT_TOKEN not in the environment or {TOKEN_FILE}")


def ha(path: str, body: dict | None = None) -> object:
    """GET (or POST with ``body``) a Home Assistant REST endpoint; return its JSON."""
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(f"{HA_URL}/api/{path}", data=data, headers={
        "Authorization": f"Bearer {_token()}", "Content-Type": "application/json"})
    with OPENER.open(req, timeout=TIMEOUT) as r:
        return json.load(r)


def state() -> str:
    return ha(f"states/{ENTITY}")["state"]  # "on", "off" or "unavailable"


def switch(on: bool) -> None:
    ha(f"services/switch/turn_{'on' if on else 'off'}", {"entity_id": ENTITY})


def purge(minutes: float = PURGE_MIN) -> None:
    ha(f"services/script/{PURGE_SCRIPT.split('.', 1)[1]}", {"minutes": minutes})


def high_temp(material: str) -> bool:
    return material.upper()[:3] in HIGH_TEMP


def plan(material: str) -> tuple[str, str]:
    """(what the fan does while the job prints, what it does when the job ends)."""
    if high_temp(material):
        return "off", "purge after the heat hold"  # the chamber is held hot; the fan would pull the heat out
    return "on", "purge"


def _try(what: str, fn, *args) -> bool:
    try:
        fn(*args)
        return True
    except (OSError, RuntimeError, KeyError, ValueError) as e:  # URLError and HTTPError are OSErrors
        print(f"vent WARN: {what} failed ({getattr(e, 'reason', e)}); the print goes on, switch the fan by hand", flush=True)
        return False


def at_start(material: str | None) -> None:
    if not material:
        print("vent WARN: the job names no material; fan left as it is", flush=True)
        return
    during, _ = plan(material)
    if _try(f"fan {during}", switch, during == "on"):
        print(f"vent  {material}: fan {during} while printing", flush=True)


def at_end(material: str, hold: bool) -> None:
    """The job is done. ``hold``: the printer is holding the bed and chamber hot after it."""
    if high_temp(material) and hold:
        print(f"vent  {material}: heat hold on, fan stays off; purge when it ends: shop vent purge", flush=True)
        return
    if _try("purge", purge, PURGE_MIN):
        print(f"vent  {material}: purge {PURGE_MIN} min, then off (Home Assistant's timer)", flush=True)


def main(argv: list[str]) -> int:
    cmd = argv[0] if argv else "state"
    try:
        if cmd == "state":
            print(f"vent  {ENTITY}: {state()}")
        elif cmd in ("on", "off"):
            switch(cmd == "on")
            print(f"vent  {ENTITY}: {cmd} sent; the plug reports back through the cloud a second or two later")
        elif cmd == "purge":
            minutes = float(argv[argv.index("--min") + 1]) if "--min" in argv else PURGE_MIN
            purge(minutes)
            print(f"vent  purge {minutes:g} min, then off (Home Assistant's timer)")
        elif cmd == "plan" and len(argv) == 2:
            during, end = plan(argv[1])
            print(f"vent  {argv[1]}: fan {during} while printing; at the end: {end}")
        else:
            print(__doc__.strip())
            return 0 if cmd in ("help", "-h", "--help") else 2
    except urllib.error.HTTPError as e:
        print(f"vent {cmd}: Home Assistant said {e.code}: {e.reason}")
        return 1
    except (OSError, RuntimeError) as e:
        print(f"vent {cmd}: Home Assistant not reached at {HA_URL} ({getattr(e, 'reason', e)})")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
