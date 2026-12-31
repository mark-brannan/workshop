"""The tuning jobs do what the reading sheet says they do, stay on the bed, and leave the printer as it was."""

from __future__ import annotations

import math
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))

import flow_ratio  # noqa: E402
import tuning  # noqa: E402

from shop.floating import islands  # noqa: E402

BED = 350.0
FIL = math.pi * (1.75 / 2) ** 2
MOVE = re.compile(r"^G1 X([-\d.]+) Y([-\d.]+)(?: E([-\d.]+))? F(\d+)")
PRINTED = {
    "pressure_advance_ASA": (tuning.pressure_advance(tuning.PA()), 10),  # asa.json's max volumetric speed
    "pressure_advance_ASA-CF": (tuning.pressure_advance(tuning.PA(**tuning.ASA_CF)), 16),
    "first_layer_ASA": (tuning.first_layer(tuning.FirstLayer()), 10),
    "flow_ratio_ASA": (flow_ratio.build(flow_ratio.PRESETS["ASA"]), 10),
}


def body(gcode: str) -> str:
    return gcode.split(";LAYER_CHANGE", 1)[1]


@pytest.mark.parametrize("name", PRINTED)
def test_on_the_bed_inside_its_own_header_and_under_the_melt_limit(name):
    g, limit = PRINTED[name]
    x0, y0, x1, y1 = (float(re.search(rf"; {k} = ([\d.]+)", g)[1]) for k in ("MINX", "MINY", "MAXX", "MAXY"))
    assert 5 <= x0 < x1 <= BED - 5 and 5 <= y0 < y1 <= BED - 5
    at = None
    for ln in body(g).splitlines():
        if not (m := MOVE.match(ln)):
            continue
        to = float(m[1]), float(m[2])
        assert x0 <= to[0] <= x1 and y0 <= to[1] <= y1, ln
        if m[3] and at and math.dist(at, to) > 1:
            assert float(m[3]) * FIL / (math.dist(at, to) / (int(m[4]) / 60)) < limit, ln
        at = to


@pytest.mark.parametrize("name", PRINTED)
def test_soaks_the_chamber_and_starts_nothing_in_air(name):
    g, _ = PRINTED[name]
    assert re.search(r"^START_PRINT .*MATERIAL=ASA(-CF)? CHAMBER_TEMP=(50|45)$", g, re.M)
    marked = re.sub(r"^(;Z:.*)$", r"\1\n;HEIGHT:0.2", g, flags=re.M)  # the Orca mark islands() reads
    assert not islands(marked.splitlines())


def test_each_chevron_prints_at_the_value_on_its_label():
    p = tuning.PA()
    got: dict[float, set[float]] = {}
    now = None
    for ln in body(tuning.pressure_advance(p)).splitlines():
        if m := re.match(r"SET_PRESSURE_ADVANCE ADVANCE=([\d.]+)", ln):
            now = float(m[1])
        elif (m := MOVE.match(ln)) and m[3] and float(m[2]) > p.front[1] + p.strip + p.arm:
            got.setdefault(now, set()).add(float(m[1]))
    tips = [tuning.chevron(p, i, 0)[1][0] for i in range(len(p.values))]
    assert sorted(got) == p.values
    assert [max(got[a]) for a in p.values] == pytest.approx(tips, abs=0.01)


def test_pressure_advance_goes_back_to_the_printers_own():
    g = tuning.pressure_advance(tuning.PA())
    assert re.findall(r"SET_PRESSURE_ADVANCE ADVANCE=([\d.]+)", g)[-1] == str(tuning.PRINTER_PA)


def test_no_job_saves_a_setting():
    for name, g in tuning.jobs().items():
        code = "\n".join(ln.split(";")[0] for ln in g.splitlines())
        assert not re.search(r"SAVE_CONFIG|SHAPER_CALIBRATE|SET_INPUT_SHAPER|SET_GCODE_OFFSET", code), name


def test_the_shaper_job_undoes_the_printers_own_heat_up():
    """It has no END_PRINT to turn the heaters off or clear the flag that makes the next job skip its prep."""
    code = [ln for ln in tuning.input_shaper().splitlines() if not ln.startswith(";")]
    assert code[0] == "TURN_OFF_HEATERS" and code[-1] == "PRINT_PREPARE_CLEAR"


def test_committed_files_are_what_the_scripts_write():
    out = Path(tuning.OUT)
    for name, g in tuning.jobs().items():
        assert (out / f"{name}.gcode").read_text() == g, name
    for m, p in flow_ratio.PRESETS.items():
        assert (out / f"flow_ratio_{m}.gcode").read_text() == flow_ratio.build(p), m
