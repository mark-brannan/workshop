from shop.printer import events, format_events, format_status, stamped_lines

# Built from the readings card 179634681556665489 holds for 2026-12-03 (printer-local times):
# Z 22.48 at END_PRINT_Z_SAFE, 172.72 three seconds later, key559 shutdown 5.5 min on.
# The line wording around the numbers is a guess; no live log was read.
KLIPPY = """\
2026-12-03 04:57:20 Job Started k2-nozzle-wiper_gauge-spring.gcode
2026-12-03 04:57:21 END_PRINT_Z_SAFE act_z 22.48
2026-12-03 04:57:24 bed_mesh Current Z 172.72
2026-12-03 04:57:25 HEAT_HOLD bed 90 chamber 50
2026-12-03 05:02:51 Transition to shutdown state: key559 chamber_heater not heating at expected rate
2026-12-03 14:48:28 Start printer at Thu Dec  3 14:48:28 2026
not a stamped line, act_z 999
"""


def test_events_list_bed_drop_and_shutdown():
    evs = events(KLIPPY)
    by_kind = {k: (t, d) for t, k, d in evs}
    assert by_kind["bed drop"] == ("2026-12-03 04:57:24", "Z 22.48 to 172.72")
    assert by_kind["shutdown"][0] == "2026-12-03 05:02:51" and "key559" in by_kind["shutdown"][1]
    assert [k for _, k, _ in evs] == ["job start", "bed drop", "shutdown", "restart"]


def test_small_z_moves_are_not_bed_drops():
    assert not [e for e in events("04:57:21 act_z 22.48\n04:57:24 act_z 24.48\n") if e[1] == "bed drop"]


def test_slow_z_rise_across_a_job_is_not_a_bed_drop():
    log = "04:00:00 act_z 0.3\n05:30:00 act_z 60.3\n"
    assert not events(log)


def test_restart_forgets_the_last_z():
    log = "04:57:21 act_z 22.48\n04:57:22 Start printer at x\n04:57:23 act_z 172.7\n"
    assert [k for _, k, _ in events(log)] == ["restart"]


def test_format_events_empty():
    assert format_events([], 5) == "no events"


def test_unreadable_stamps_are_said_aloud():
    log = "Start printer at Thu Dec  3\nStats 123.4: gcodein=0\n"
    assert stamped_lines(log) == 0
    assert "no line carried" in format_events(events(log), stamped_lines(log))

STATUS = {
    "webhooks": {"state": "ready"},
    "print_stats": {"filename": "part.gcode", "state": "printing", "print_duration": 1800.0},
    "virtual_sdcard": {
        "progress": 0.5,
        "layer": 47,
        "layer_count": 94,
        "cur_print_data": {"metadata": {"estimated_time": 3860, "filament_type": "PETG", "layer_height": 0.24}},
    },
    "extruder": {"temperature": 139.77, "target": 140.0, "nozzle_diameter": 0.4},
    "heater_bed": {"temperature": 30.25, "target": 50.0},
    "temperature_sensor chamber_temp": {"temperature": 16.61},
    "heater_generic chamber_heater": {"target": 0.0, "power": 0.0},
    "toolhead": {"position": [175.0, 175.0, 4.988, 0.0], "homed_axes": "xyz"},
    "filament_switch_sensor filament_sensor": {"filament_detected": True},
    "output_pin fan0": {"value": 0.5},
    "output_pin fan1": {"value": 0.0},
    "output_pin fan2": {"value": 1.0},
    "fan_feedback": {"fan0_speed": 0, "fan1_speed": 12000, "fan2_speed": 4000},
    "heater_fan hotend_fan": {"speed": 1.0},
}


def test_status_reports_job_progress_and_temperatures():
    out = format_status(STATUS)
    assert "printing  part.gcode" in out
    assert "50%  layer 47/94  0h30m of ~1h04m" in out
    assert "139.8 / 140 C" in out and "30.2 / 50 C" in out
    assert "chamber  16.6 C" in out
    assert "part 50% (4000 tach)  chamber 0%  aux 100%  hotend 100% (12000 tach)" in out


def test_idle_printer_skips_job_lines():
    idle = {**STATUS, "print_stats": {"filename": "", "state": "standby", "print_duration": 0}}
    out = format_status(idle)
    assert "standby  -" in out and "progress" not in out


def test_missing_optional_objects_are_tolerated():
    bare = {k: v for k, v in STATUS.items() if k not in ("temperature_sensor chamber_temp", "filament_switch_sensor filament_sensor")}
    out = format_status(bare)
    assert "chamber  " not in out and "filament " not in out


# shop printer gcode: a mocked Moonraker. No test reaches the printer.
import json
import urllib.error
from io import BytesIO
from pathlib import Path

import pytest

from shop import cli, printer, stop


@pytest.fixture
def moonraker(monkeypatch):
    """Record every call; the printer is idle unless a test sets ``state``."""
    m = {"state": "standby", "fetched": [], "sent": []}
    monkeypatch.setattr(printer, "fetch", lambda objects=printer.OBJECTS: m["fetched"].append(objects) or {"print_stats": {"state": m["state"]}})
    monkeypatch.setattr(printer, "api", lambda path, body=None, timeout=10: m["sent"].append((path, body, timeout)) or "ok")
    return m


def test_gcode_sends_a_listed_macro_bare(moonraker, capsys):
    assert cli.main(["printer", "gcode", "BOX_NOZZLE_CLEAN"]) == 0
    assert moonraker["sent"] == [("/printer/gcode/script", {"script": "BOX_NOZZLE_CLEAN"}, printer.GCODE_TIMEOUT)]
    assert "BOX_NOZZLE_CLEAN: done" in capsys.readouterr().out


@pytest.mark.parametrize("name", ["G28", "box_nozzle_clean", "BOX_NOZZLE_CLEAN SPEED=200", "BOX_NOZZLE_CLEAN\nG28", "FIRMWARE_RESTART"])
def test_gcode_refuses_anything_off_the_list_before_any_call(moonraker, name, capsys):
    assert printer.main(["gcode", name]) == 2
    assert moonraker["fetched"] == [] and moonraker["sent"] == []
    assert "not on the list" in capsys.readouterr().out


@pytest.mark.parametrize("args", [[], ["BOX_NOZZLE_CLEAN", "SPEED=200"]])
def test_gcode_takes_exactly_one_name(moonraker, args):
    assert printer.main(["gcode", *args]) == 2
    assert moonraker["sent"] == []


@pytest.mark.parametrize("state", ["printing", "paused"])
def test_gcode_refuses_during_a_job(moonraker, state, capsys):
    moonraker["state"] = state
    assert printer.main(["gcode", "BOX_NOZZLE_CLEAN"]) == 2
    assert moonraker["sent"] == []
    assert f"a job is {state}" in capsys.readouterr().out


def test_gcode_refuses_while_the_cord_is_pulled(moonraker, capsys):
    stop.MARK.parent.mkdir(parents=True)
    stop.MARK.write_text("2026-12-10T10:00:00 shop\n")
    assert printer.main(["gcode", "BOX_NOZZLE_CLEAN"]) == 2
    assert moonraker["fetched"] == [] and moonraker["sent"] == []
    assert "cord is pulled" in capsys.readouterr().out


def test_gcode_reports_the_printer_refusing(moonraker, monkeypatch, capsys):
    def no(path, body=None, timeout=10):
        raise urllib.error.HTTPError(path, 400, "Bad Request", {}, BytesIO(b'{"error": {"message": "Unknown command"}}'))

    monkeypatch.setattr(printer, "api", no)
    assert printer.main(["gcode", "BOX_NOZZLE_CLEAN"]) == 1
    assert "the printer said 400" in capsys.readouterr().out


@pytest.mark.parametrize("err", [urllib.error.URLError("No route to host"), TimeoutError("timed out")])
def test_gcode_reports_no_answer_without_a_traceback(moonraker, monkeypatch, capsys, err):
    def silent(path, body=None, timeout=10):
        raise err

    monkeypatch.setattr(printer, "api", silent)
    assert printer.main(["gcode", "BOX_NOZZLE_CLEAN"]) == 1
    assert "no answer from the printer" in capsys.readouterr().out


SETTINGS = json.loads((Path(__file__).resolve().parents[1] / ".claude/settings.json").read_text())["permissions"]


def test_settings_allow_each_listed_macro_exactly():
    for name in printer.GCODE_MACROS:
        assert f"Bash(uv run shop printer gcode {name})" in SETTINGS["allow"]
    assert not [r for r in SETTINGS["allow"] if "gcode" in r and "*" in r]


def test_settings_ssh_probes_are_exact_and_kills_and_restarts_are_denied():
    ssh_allowed = [r for r in SETTINGS["allow"] if r.startswith("Bash(ssh ")]
    assert ssh_allowed and not [r for r in ssh_allowed if "*" in r]
    denied = " ".join(SETTINGS["deny"])
    for word in ("kill", "killall", "pkill", "reboot", "init.d"):
        assert word in denied
