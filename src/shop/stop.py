"""The cord: stop the K2 Plus now (``shop stop``).

    shop stop      emergency stop, then say whether the printer reports shutdown

No arguments, no questions, no preflight. Heaters and motors go off and Z is unhomed afterwards;
nothing moves again until a firmware restart. Exit 0 only when the printer confirms shutdown.
Anyone may pull it: a person, an agent, a watcher. Pulling it twice does no harm.
"""

from __future__ import annotations

import sys
import time

from .printer import api, fetch

POWER_OFF = "not confirmed: switch the printer off at the back"


def shutdown() -> bool:
    return fetch(["webhooks"])["webhooks"]["state"] == "shutdown"


def main(argv: list[str]) -> int:
    if argv:
        print(__doc__)
        return 2
    try:
        api("/printer/emergency_stop", {}, timeout=10)
    except Exception as e:  # noqa: BLE001  the check below decides, whatever the request did
        print(f"stop  request failed ({type(e).__name__}: {e}); checking the printer")
    for _ in range(5):
        try:
            if shutdown():
                print("stop  printer is shut down: heaters and motors off, Z unhomed")
                return 0
        except Exception:  # noqa: BLE001
            pass
        time.sleep(1)
    print(f"stop  {POWER_OFF}")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
