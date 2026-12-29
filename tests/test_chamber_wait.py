"""The chamber-wait logger against the 2026-12-01 side-fan recordings; no printer call."""

import importlib.util
from pathlib import Path

HERE = Path(__file__).parents[1] / "projects/k2-plus-mods"
spec = importlib.util.spec_from_file_location("record_chamber_wait", HERE / "record_chamber_wait.py")
logger = importlib.util.module_from_spec(spec)
spec.loader.exec_module(logger)

S1 = HERE / "out/2026-12-01-side-fan-off-then-min.csv"
STEPS = HERE / "out/2026-12-01-side-fan-steps.csv"


def failed(rows):
    return {name for name, passed, _ in logger.check(rows) if not passed}


def between(path, a, b):
    return [r for r in logger.load(path) if a <= r["t_s"] <= b]


def test_the_recorded_s1_wait_fails_only_for_not_being_cold():
    assert failed(logger.load(S1)) == {"cold start"}


def test_the_recorded_full_fan_stretch_pins_the_bed():
    assert failed(between(STEPS, 121, 425)) >= {"fan2 0.39 through the wait", "bed heater not pinned"}


def test_a_wait_cut_short_does_not_pass():
    assert "chamber reached 48 C" in failed(between(S1, 0, 960))


def status(r):
    return {
        "heater_bed": {"temperature": r["bed"], "target": r["bed_target"], "power": r["bed_pwr"]},
        "heater_generic chamber_heater": {"target": r["chamber_target"], "power": r["chamber_pwr"]},
        "temperature_sensor chamber_temp": {"temperature": r["chamber"]},
        "output_pin fan2": {"value": r["fan2"]},
        "extruder": {"temperature": r["nozzle"]},
        "webhooks": {"state": r["klippy"]},
        "print_stats": {"state": r["job"]},
    }


def test_record_replays_a_recording_and_stops_after_the_fan_goes_off(tmp_path):
    rows = between(S1, 890, 9999)
    after = [{**rows[-1], "t_s": rows[-1]["t_s"] + 5 * i} for i in range(1, 6)]
    feed, now = iter(rows + after), [0.0]
    out = tmp_path / "wait.csv"
    logger.record(out, fetch=lambda _: status(next(feed)), clock=lambda: now[0],
                  sleep=lambda s: now.__setitem__(0, now[0] + s))
    got = logger.load(out)
    assert [r["fan2"] for r in got[-logger.OFF_SAMPLES:]] == [0.0] * logger.OFF_SAMPLES
    assert got[-logger.OFF_SAMPLES - 1]["fan2"] > 0
    assert failed(got) == {"cold start"}


def test_record_that_goes_blind_stops_and_does_not_pass_klipper(tmp_path):
    feed, now = iter(between(S1, 890, 920)), [0.0]

    def fetch(_):
        r = next(feed, None)
        if r is None:
            raise OSError("klippy gone")
        return status(r)

    out = tmp_path / "wait.csv"
    logger.record(out, fetch=fetch, clock=lambda: now[0], sleep=lambda s: now.__setitem__(0, now[0] + s))
    got = logger.load(out)
    assert got[-1]["klippy"] == "unreadable"
    assert "klipper stayed ready" in failed(got)
    assert now[0] < 7200
