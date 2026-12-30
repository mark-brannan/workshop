"""heater-fan-mount: does an M3 strip its thread, or bring the board's boss off the floor? ``uv run pytest -s`` prints both estimates.

Tried here because this project has an answer to compare with: driving an M3 broke a boss off the first print's floor
(owner, 2026-11-29; an ASA-CF print, best-practices.md, "Printed holes and screws"). That boss is drawn in the model as
it stood before commit 706dfacd: 6 across, 3 tall, its 2.5 pilot stopping at the floor. The load that broke it was not
measured. On a straight pull the check leans to the thread going first and only just lets the boss in (608 N against
612), so pull alone does not explain the break: driving a screw also twists the boss, which this does not count.

It reads sizes, not meshes, so it lives here: a file in the project would have CI rebuild its models, 83 s, each time.
"""

import re
from pathlib import Path

import pytest

from shop.pullout import check_pull, text

P = {k: float(v) for k, v in re.findall(r"^(\w+)\s*=\s*([-\d.]+)\s*;", (Path(__file__).parents[1] / "projects/heater-fan-mount/model.scad").read_text(), re.M)}
TALL = 3   # the standoff's height, in box(): only thread above the foot pulls on the foot


def pull(name, boss, pilot):
    r = check_pull(f"{name}, heater-fan-mount", 3, TALL, "ASA-CF", hole=pilot, boss=boss)
    print("\n" + text(r))
    return r


@pytest.fixture(scope="module")
def printed():
    return pull("board boss as first printed", 6, 2.5)


@pytest.fixture(scope="module")
def today():
    return pull("board boss as drawn today", P["boss_d"], P["board_pilot"])


def test_the_boss_that_broke_is_not_called_safe(printed):
    assert printed.first == "either" and printed.boss.low < printed.grip[1] < printed.boss.value


def test_todays_boss_outlasts_its_thread(today, printed):
    assert today.first == "thread" and today.boss.low > printed.boss.high
