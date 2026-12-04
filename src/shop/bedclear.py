"""Is the bed clear? One cheap model's look at one camera frame (``shop bed-clear``).

    shop bed-clear <frame.jpg>     CLEAR, NOT CLEAR: what and where, or UNSURE: why; then the look's cost

Exit 0 only on CLEAR; 1 on NOT CLEAR; 2 on UNSURE or no answer. Anything the model says that is
not a plain CLEAR counts as not clear, so a caller that gates a move on exit 0 fails closed.

The parts stand alone so a caller composes them: ``look`` asks a model one question about one
image, ``verdict`` reads its line, ``check`` is the two together for a bed. Where the frame comes
from is the caller's business: ``shop watch frame``, a phone photo, a live view.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

MODEL = "haiku"
CLEAR, NOT_CLEAR, UNSURE = "CLEAR", "NOT CLEAR", "UNSURE"
EXIT = {CLEAR: 0, NOT_CLEAR: 1, UNSURE: 2}
ASK = ("a camera frame of a 3D printer's build plate, taken before the bed or nozzle moves. "
       "Is there anything on the plate that a nozzle could hit: a printed part, loose filament, spaghetti, a tool? "
       "Ignore the plate's own markings and scratches. Reply with one line only: CLEAR, or NOT CLEAR: what and where, "
       "or UNSURE: why.")


@dataclass(frozen=True)
class Verdict:
    state: str  # CLEAR, NOT CLEAR or UNSURE
    reason: str = ""
    cost: float = 0.0  # dollars the look cost

    @property
    def clear(self) -> bool:
        return self.state == CLEAR

    def line(self) -> str:
        return self.state + (f": {self.reason}" if self.reason else "")


def look(path: str | Path, ask: str, model: str = MODEL, timeout: float = 180) -> tuple[str, float]:
    """A cheap model's one-line answer about one image, and what the call cost in dollars. ("", 0.0) when it gave none."""
    p = Path(path).resolve()
    try:
        # Run from an empty folder: the image's own folder could hold project settings, and those can run commands.
        with tempfile.TemporaryDirectory(prefix="shop-look-") as empty:
            r = subprocess.run(["claude", "-p", "--model", model, "--tools", "Read", "--allowedTools", "Read", "--setting-sources", "project",
                                "--strict-mcp-config", "--output-format", "json", f"Read the image {p}: {ask}"],
                               capture_output=True, text=True, timeout=timeout, cwd=empty)
        j = json.loads(r.stdout)
        return str(j["result"]).strip().splitlines()[0], float(j.get("total_cost_usd", 0))
    except (OSError, subprocess.TimeoutExpired, ValueError, KeyError, IndexError, TypeError):
        return "", 0.0


def verdict(line: str, cost: float = 0.0) -> Verdict:
    """Read the model's line. Only a line that is CLEAR and nothing more is clear."""
    s = line.strip().strip("*`. ").strip()
    up = s.upper()
    if up == CLEAR:
        return Verdict(CLEAR, "", cost)
    if up.startswith(NOT_CLEAR):
        return Verdict(NOT_CLEAR, s[len(NOT_CLEAR):].lstrip(": ").strip(), cost)
    if up.startswith(UNSURE):
        return Verdict(UNSURE, s[len(UNSURE):].lstrip(": ").strip(), cost)
    return Verdict(UNSURE, f"the model's answer was not a verdict ({s[:80]})" if s else "the model gave no answer", cost)


def check(frame: str | Path, model: str = MODEL) -> Verdict:
    """One look at one frame of the bed."""
    if not Path(frame).is_file():
        return Verdict(UNSURE, f"no frame at {frame}")
    return verdict(*look(frame, ASK, model))


def main(argv: list[str]) -> int:
    if len(argv) != 1 or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 2
    v = check(argv[0])
    print(f"bed {v.line()}  (look ${v.cost:.4f})")
    return EXIT[v.state]


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
