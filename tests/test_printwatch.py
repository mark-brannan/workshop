from pathlib import Path

import pytest

from shop.printwatch import MACROS, PATCHES, Job, Soak, job_checks

ASA = Job("box.gcode", "ASA-CF", 90.0, 102.4)
GOOD_PATCHES = {name: 1 for name in PATCHES}


def state(z=20.0, homed="xyz", box=0, job="complete", web="ready", bed=(21.0, 0.0), chamber=(13.0, 0.0)):
    return {
        "webhooks": {"state": web, "state_message": "Heater heater_bed not heating at expected rate"},
        "print_stats": {"state": job},
        "toolhead": {"position": [225.0, 345.0, z, 0.0], "homed_axes": homed},
        "heater_bed": {"temperature": bed[0], "target": bed[1]},
        "heater_generic chamber_heater": {"target": chamber[1]},
        "temperature_sensor chamber_temp": {"temperature": chamber[0]},
        "box": {"enable": box},
    }


def failed(st, job=ASA, plate="frosted", vents="closed", cfs=False, macros=set(MACROS), patches=GOOD_PATCHES):
    return [c for c in job_checks(st, job, plate, vents, cfs, macros, patches) if c.level == "FAIL"]


def test_clean_spool_asa_job_passes():
    assert failed(state()) == []


def test_low_homed_z_fails_with_a_lift_fix():
    # 2026-11-22: a job started at Z -1.67 homed XY with the nozzle in the plate.
    (f,) = failed(state(z=-1.67))
    assert "G1 Z10" in f.fix


def test_unhomed_z_warns_but_does_not_fail():
    assert failed(state(z=-1.67, homed="")) == []


def test_asa_on_the_80c_pattern_plate_fails():
    assert len(failed(state(), plate="pattern")) == 1


def test_asa_on_the_epoxy_plate_passes_without_a_warning():
    assert all(c.level == "ok" for c in job_checks(state(), ASA, "epoxy", "closed", False, set(MACROS), GOOD_PATCHES))


def test_petg_on_pattern_plate_with_open_vents_passes():
    assert failed(state(), job=Job("p.gcode", "PETG", 70.0, 10.0), plate="pattern", vents="open") == []


def test_open_vents_fail_a_high_temp_job():
    assert len(failed(state(), vents="open")) == 1


def test_spool_job_with_cfs_on_fails_with_cfs_off_fix():
    (f,) = failed(state(box=1))
    assert "BOX_ENABLE_CFS_PRINT ENABLE=0" in f.fix


def test_spool_job_with_a_tool_change_in_the_file_fails():
    job = Job("box.gcode", "ASA-CF", 90.0, 102.4, ["line 40 T0"])
    assert len(failed(state(), job=job)) == 1


def test_busy_printer_fails():
    assert len(failed(state(job="printing"))) == 1


def test_firmware_update_casualties_fail():
    lost = {**GOOD_PATCHES, next(iter(PATCHES)): 0}
    assert len(failed(state(), macros={"BED_VIEW"}, patches=lost)) == 2


def test_unreadable_patches_warn_only():
    assert failed(state(), patches=None) == []


def soaking(bed_t, ch_t=40.0):
    return state(bed=(bed_t, 90.0), chamber=(ch_t, 45.0))


def test_soak_passes_once_the_chamber_reaches_its_target_and_the_bed_has_held_15_minutes():
    s = Soak(bed=90, chamber=45, deadline_s=110 * 60)
    assert s.update(0, soaking(60, ch_t=20)) == ""
    assert s.update(30 * 60, soaking(90, ch_t=40)) == ""
    assert s.update(44 * 60, soaking(90, ch_t=44.5)) == ""  # bed at target 14 min
    assert s.update(45 * 60, soaking(90, ch_t=44.5)) == "PASS"


def test_soak_waits_out_the_bed_hold_when_the_chamber_is_already_warm():
    s = Soak(bed=90, chamber=45, deadline_s=110 * 60)
    s.update(0, soaking(90, ch_t=48))
    assert s.update(14 * 60, soaking(90, ch_t=48)) == ""
    assert s.update(15 * 60, soaking(90, ch_t=48)) == "PASS"


def test_soak_credits_the_time_a_bed_already_held_target_before_it_began():
    s = Soak(bed=90, chamber=45, deadline_s=110 * 60)
    s.seed([60.0, 90.0] + [90.0] * 600, [90.0] * 602)  # the dip at the start is not credited
    assert s.update(0, soaking(90, ch_t=48)) == ""  # 10 min credited, 5 to go
    assert s.update(5 * 60, soaking(90, ch_t=48)) == "PASS"


def test_soak_seed_ignores_history_where_the_bed_target_was_off():
    s = Soak(bed=90, chamber=45, deadline_s=110 * 60)
    s.seed([90.0] * 100, [0.0] * 100)
    assert s.held_min(0) == 0


def test_soak_clock_restarts_when_the_bed_drops_out_of_band():
    s = Soak(bed=90, chamber=45, deadline_s=200 * 60)
    s.update(0, soaking(90))
    s.update(40 * 60, soaking(80))
    assert s.update(60 * 60, soaking(90)) == ""
    assert s.held_min(60 * 60) == 0


def test_soak_waits_on_a_cold_chamber():
    s = Soak(bed=90, chamber=45, deadline_s=200 * 60)
    s.update(0, soaking(90, ch_t=25))
    assert s.update(50 * 60, soaking(90, ch_t=25)) == ""


def test_soak_fails_when_the_hold_ends():
    s = Soak(bed=90, chamber=45, deadline_s=110 * 60)
    assert s.update(60, state(bed=(90, 0.0), chamber=(40, 0.0))).startswith("FAIL")


def test_soak_fails_on_a_heater_fault():
    s = Soak(bed=90, chamber=45, deadline_s=110 * 60)
    assert "not heating" in s.update(60, {**soaking(50), "webhooks": {"state": "shutdown", "state_message": "Heater heater_bed not heating at expected rate"}})


def test_soak_fails_at_the_deadline():
    s = Soak(bed=90, chamber=45, deadline_s=110 * 60)
    assert s.update(110 * 60, soaking(70)).startswith("FAIL: not soaked")


def look(state):
    from shop import bedclear, camera

    v = bedclear.Verdict(state)
    return bedclear.Look(camera.CAMERAS[0], Path("bed.jpg"), "z1.0-lighton", v, v)


def run_start(monkeypatch, preflight_rc=0, box_after=0, cfs=False):
    import argparse

    from shop import printwatch as pw

    sent = []
    monkeypatch.setattr(pw, "preflight", lambda a, fix=None: preflight_rc)
    monkeypatch.setattr(pw.bedclear, "live", lambda: (pw.bedclear.Verdict("CLEAR"), [look("CLEAR")]))
    monkeypatch.setattr(pw.bedclear, "remember", lambda f: None)
    monkeypatch.setattr(pw, "gcode", lambda s: sent.append(s))
    monkeypatch.setattr(pw.time, "sleep", lambda s: None)
    monkeypatch.setattr(pw, "api", lambda path, body=None, timeout=5: sent.append(path) or {})
    monkeypatch.setattr(pw, "fetch", lambda objs: {"box": {"enable": box_after}, "print_stats": {"state": "printing", "filename": "box.gcode"}})
    a = argparse.Namespace(file="box.gcode", plate="frosted", vents="closed", cfs=cfs, fix=False, bed_confirmed=True)
    return pw.start(a), sent


def test_start_resends_cfs_off_then_starts_the_file(monkeypatch):
    rc, sent = run_start(monkeypatch)
    assert rc == 0
    assert sent[0].startswith("BOX_ENABLE_CFS_PRINT ENABLE=0")
    assert sent[1] == "/printer/print/start?filename=box.gcode"


def test_start_refuses_on_a_failed_preflight(monkeypatch):
    rc, sent = run_start(monkeypatch, preflight_rc=1)
    assert rc == 1 and sent == []


def test_start_refuses_when_the_screen_holds_cfs_on(monkeypatch):
    rc, sent = run_start(monkeypatch, box_after=1)
    assert rc == 1 and not any("print/start" in s for s in sent)


def test_soak_refuses_a_bed_over_the_plate_rating(monkeypatch):
    import argparse

    from shop import printwatch as pw

    sent = []
    monkeypatch.setattr(pw, "fetch", lambda objs: state())
    monkeypatch.setattr(pw, "gcode", lambda s: sent.append(s))
    a = argparse.Namespace(file="box.gcode", bed=90.0, chamber=45.0, plate="pattern", over_rating=False)
    assert pw.soak(a) == 1 and sent == []



def test_soak_heats_nothing_for_a_petg_job(monkeypatch):
    import argparse

    from shop import printwatch as pw

    sent = []
    monkeypatch.setattr(pw, "fetch", lambda objs: state())
    monkeypatch.setattr(pw, "gcode", lambda s: sent.append(s))
    monkeypatch.setattr(pw, "read_job", lambda name: Job(name, "PETG", 80.0, 20.0))
    a = argparse.Namespace(file="lid.gcode", bed=None, chamber=None, plate="pattern", over_rating=False)
    assert pw.soak(a) == 0 and sent == []


from shop.printwatch import checkpoint_due, fault_keys, recoverable, taper_pct  # noqa: E402


def test_first_checkpoint_waits_for_layer_2s_frame():
    assert checkpoint_due(2, set()) is None
    assert checkpoint_due(3, set()) == 2


def run_job(layers: int, minutes: float, start: int = 1) -> list[tuple[int, float]]:
    """Checkpoints (layer, print minutes) over a job of even layers, as successive ``next`` calls see it."""
    per, seen, at, got = minutes * 60 / layers, set(), 0.0, []
    for layer in range(start, layers + 1):
        dur = layer * per
        c = checkpoint_due(layer, seen, dur - at)
        if c is not None:
            seen.add(c)
            at = dur
            got.append((c, dur / 60))
    return got


def test_after_layers_2_and_10_no_frame_is_more_than_15_print_minutes_after_the_last():
    from shop.printwatch import EVERY_MIN
    got = run_job(100, 138)  # the 2 h 18 job whose part let go between layers 42 and 50
    assert [c for c, _ in got[:2]] == [2, 10]
    gaps = [b - a for (_, a), (_, b) in zip(got, got[1:])]
    assert max(gaps) <= EVERY_MIN + 138 / 100 + 1e-9  # one layer late at most
    assert any(42 <= c <= 50 for c, _ in got)


def test_a_long_gap_in_layers_is_bounded_in_time():
    # 500 layers over 10 h: the old rule left 100 layers, over 1 h 40, between frames
    got = run_job(500, 600)
    layers = [c for c, _ in got]
    assert layers[:2] == [2, 10]
    assert max(b - a for a, b in zip(layers, layers[1:])) <= 15 * 500 / 600 + 1


def test_slow_layers_get_a_frame_every_layer_once_15_minutes_pass():
    assert checkpoint_due(40, {10}, elapsed=15 * 60) == 39
    assert checkpoint_due(40, {10}, elapsed=15 * 60 - 1) is None
    assert checkpoint_due(40, {39}, elapsed=20 * 60) is None  # that layer's frame is already taken


def test_a_late_start_takes_the_newest_layer():
    assert checkpoint_due(237, set(), elapsed=3 * 3600) == 236
    assert checkpoint_due(237, {236}, elapsed=60) is None
    assert checkpoint_due(5, set(), elapsed=0) == 2


def test_a_short_job_gets_checkpoints_after_layer_10():
    # 2026-12-08 03:33 UTC, k2-wiper-bare: 35 layers in about 25 minutes framed 2 and 10, then
    # went to DONE; the 15 print minute rule fired once, at layer 31, and not at all in a faster run
    def replay(minutes):
        per, seen, at, got = minutes * 60 / 35, set(), 0.0, []
        for layer in range(1, 36):
            dur = layer * per
            c = checkpoint_due(layer, seen, dur - at, 35)
            if c is not None:
                seen.add(c)
                at = dur
                got.append(c)
        return got

    for minutes in (20, 25, 30):
        got = replay(minutes)
        assert got[:2] == [2, 10]
        assert got[2:] and got[-1] >= 30 and all(12 <= c <= 34 for c in got[2:])
        assert max(b - a for a, b in zip(got[1:], got[2:])) <= 5
    assert checkpoint_due(8, set(), count=35) == 2  # before 2 and 10 are framed, layers 2 and 10 come first


def test_next_on_the_stored_frames_of_a_short_job_frames_layer_15(monkeypatch, tmp_path, capsys):
    pw = fake_printer(monkeypatch, tmp_path, "printing", "k2-wiper-bare.gcode")
    st = pw.fetch(["x"])
    st["print_stats"]["info"]["current_layer"] = 16
    st["virtual_sdcard"]["layer_count"] = 35
    st["print_stats"]["print_duration"] = 420.0
    monkeypatch.setattr(pw, "api", lambda path, body=None, timeout=5: {"gcode_store": [], "jobs": [{"job_id": "00022E"}]})
    monkeypatch.setattr(pw, "frame", lambda a: 0)
    frames = tmp_path / ".local/state/print-watch/k2-wiper-bare"
    frames.mkdir(parents=True)
    for name in ("layer-0002.jpg", "layer-0010.jpg"):
        (frames / name).write_bytes(b"")
    (frames / "last-duration").write_text("164.4")  # as the folder stood after layer 10
    (frames / "job").write_text("00022E")
    assert pw.next_(watch_args()) == 0
    assert "CHECKPOINT layer 15 of 35" in capsys.readouterr().out


def test_taper_is_flat_below_60_and_70_percent_at_the_top():
    assert taper_pct(40, 102.4) == 100
    assert taper_pct(60, 102.4) == 100
    assert taper_pct(102.4, 102.4) == 70
    assert taper_pct(81.2, 102.4) == 85


def test_no_taper_on_a_short_part():
    assert taper_pct(5, 5.6) == 100


def test_fault_keys_read_messages_and_only_new_console_lines():
    st = {"webhooks": {"state_message": "Printer is ready"}, "print_stats": {"message": ""}}
    store = [{"message": '!! {"code":"key22","msg":"No trigger on y"}', "time": 100.0}, {"message": "key852 retrude_err", "time": 200.0}]
    assert fault_keys(st, store, 150.0) == ["key852"]


def test_recovery_only_known_faults_before_layer_1_and_at_most_twice():
    assert recoverable(["key22"], 0, 0)
    assert not recoverable(["key22"], 1, 0)  # never mid-print
    assert not recoverable(["key836"], 0, 0)  # unknown fault: the user's call
    assert not recoverable(["key22"], 0, 2)
    assert not recoverable([], 0, 0)


def watch_args(**kw):
    import argparse

    base = dict(file=None, plate=None, vents=None, cfs=False, frames=None, taper=False, taper_from=60, taper_to=70, poll=0, stall_min=20)
    return argparse.Namespace(**{**base, **kw})


def fake_printer(monkeypatch, tmp_path, state, filename):
    from shop import printwatch as pw

    st = {"webhooks": {"state": "ready"}, "print_stats": {"state": state, "filename": filename, "info": {"current_layer": 3}},
          "virtual_sdcard": {"file_position": 1}, "gcode_move": {}}
    monkeypatch.setattr(pw, "fetch", lambda objs: st)
    monkeypatch.setattr(pw, "api", lambda path, body=None, timeout=5: {"gcode_store": []})
    monkeypatch.setattr(pw, "read_job", lambda name: Job(name, "ASA", 90, 50, []))
    monkeypatch.setattr(pw.Path, "home", lambda: tmp_path)
    return pw


def test_next_watches_the_printing_job(monkeypatch, tmp_path, capsys):
    pw = fake_printer(monkeypatch, tmp_path, "printing", "lid.gcode")
    monkeypatch.setattr(pw, "frame", lambda a: 0)
    a = watch_args()
    assert pw.next_(a) == 0
    assert a.file == "lid.gcode"
    assert "CHECKPOINT" in capsys.readouterr().out


def test_next_reprint_of_the_same_file_gets_its_own_checkpoints(monkeypatch, tmp_path, capsys):
    pw = fake_printer(monkeypatch, tmp_path, "printing", "lid.gcode")
    monkeypatch.setattr(pw, "api", lambda path, body=None, timeout=5: {"gcode_store": [], "jobs": [{"job_id": "0002"}]})
    monkeypatch.setattr(pw, "frame", lambda a: 0)
    frames = tmp_path / ".local/state/print-watch/lid"
    frames.mkdir(parents=True)
    for name in ("layer-0002.jpg", "layer-0010.jpg"):
        (frames / name).write_bytes(b"")
    (frames / "last-duration").write_text("245.0")
    (frames / "job").write_text("0001")
    assert pw.next_(watch_args()) == 0
    assert "CHECKPOINT layer 2 " in capsys.readouterr().out
    assert (frames / "job").read_text() == "0002"


def test_fresh_frames_keeps_the_same_jobs_checkpoints(tmp_path):
    from shop.printwatch import fresh_frames

    (tmp_path / "layer-0002.jpg").write_bytes(b"")
    (tmp_path / "job").write_text("7")
    fresh_frames(tmp_path, "7")
    fresh_frames(tmp_path, "")  # the printer could not say: keep what is there
    assert (tmp_path / "layer-0002.jpg").exists()


def test_next_with_no_job_printing_refuses(monkeypatch, tmp_path, capsys):
    pw = fake_printer(monkeypatch, tmp_path, "standby", "")
    assert pw.next_(watch_args()) == 1
    assert "no job is printing" in capsys.readouterr().out


def test_next_takes_no_file_argument():
    import pytest

    from shop import printwatch as pw

    with pytest.raises(SystemExit):
        pw.main(["next", "lid.gcode"])


def test_start_carries_on_when_the_start_request_times_out(monkeypatch):
    # 2026-11-23: Moonraker held the start reply past 5 s while the job's start mesh ran.
    from shop import printwatch as pw

    def slow(path, body=None, timeout=5):
        raise TimeoutError

    rc, sent = run_start(monkeypatch)
    monkeypatch.setattr(pw, "api", slow)
    a = __import__("argparse").Namespace(file="box.gcode", plate="frosted", vents="closed", cfs=False, fix=False, bed_confirmed=True)
    assert pw.start(a) == 0


def test_a_spool_upload_drops_only_tool_change_lines():
    from shop.printwatch import spool_gcode

    src = b"START_PRINT EXTRUDER_TEMP=250\nT0\nM109 S250\n;T0 in a comment\nTIMELAPSE_TAKE_FRAME\nT12\n"
    assert spool_gcode(src) == b"START_PRINT EXTRUDER_TEMP=250\nM109 S250\n;T0 in a comment\nTIMELAPSE_TAKE_FRAME\n"


SLICES = [{"path": "box_PETG_36m32s.gcode", "modified": 1}, {"path": "box_PETG_42m43s.gcode", "modified": 3},
          {"path": "box_PETG_41m59s.gcode", "modified": 2}, {"path": "boxer.gcode", "modified": 9}]


def test_a_3mf_name_resolves_to_its_newest_slice():
    # 2026-11-25: `shop watch run box.3mf` hit a raw 404 traceback; the printer holds box_PETG_<time>.gcode.
    from shop.printwatch import pick_gcode
    assert pick_gcode("box.3mf", SLICES, None) == "box_PETG_42m43s.gcode"


def test_the_printing_slice_wins_over_the_newest():
    from shop.printwatch import pick_gcode
    assert pick_gcode("box", SLICES, "box_PETG_36m32s.gcode") == "box_PETG_36m32s.gcode"


def test_an_exact_name_is_kept_and_a_missing_one_refused_in_words():
    import pytest
    from shop.printwatch import Refused, pick_gcode
    assert pick_gcode("boxer.gcode", SLICES, None) == "boxer.gcode"
    with pytest.raises(Refused, match="not on the printer"):
        pick_gcode("lid.3mf", SLICES, None)


def test_a_timeout_is_reported_as_a_timeout_not_as_unreachable(monkeypatch, capsys):
    from shop import printwatch as pw

    def slow(a):
        raise TimeoutError("timed out")
    monkeypatch.setattr(pw, "upload", slow)
    assert pw.main(["upload", "x.gcode"]) == 1
    out = capsys.readouterr().out
    assert "timed out" in out and "cannot reach" not in out


def test_api_default_timeout_outlasts_a_slow_moonraker_answer():
    """Moonraker answered a plain status query in 5.6 s on 2026-12-01; the default must not give up there."""
    import inspect

    from shop import printer

    assert inspect.signature(printer.api).parameters["timeout"].default >= 10


def test_exact_gcode_name_resolves_without_listing_the_folder(monkeypatch):
    import shop.printwatch as pw

    calls = []
    monkeypatch.setattr(pw, "api", lambda path, body=None, timeout=5: calls.append(path) or {})
    assert pw.resolve("box_PETG_42m43s.gcode") == "box_PETG_42m43s.gcode"
    assert len(calls) == 1 and "metadata" in calls[0] and "files/list" not in calls[0]


def test_defaults_assume_the_printer_is_set_up_for_asa():
    import argparse

    import shop.printwatch as pw

    a = argparse.Namespace(plate=None, vents=None)
    pw.defaults(a, ASA)
    assert (a.plate, a.vents) == ("epoxy", "closed")


def test_spool_job_keeps_runout_sensor_on():
    from shop.printwatch import feed_gcode
    spool = feed_gcode(False)
    assert "SET_FILAMENT_SENSOR SENSOR=filament_sensor ENABLE=1" in spool
    assert "filament_sensor ENABLE=0" not in spool


def stub_asks(monkeypatch, out="", rc=0, missing=False, hang=False):
    import subprocess

    import shop.printwatch as pw

    seen = []

    def run(cmd, **kw):
        seen.append((cmd, kw))
        if missing:
            raise FileNotFoundError(cmd[0])
        if hang:
            raise subprocess.TimeoutExpired(cmd, kw["timeout"])
        return subprocess.CompletedProcess(cmd, rc, out, "")

    monkeypatch.setattr(pw.subprocess, "run", run)
    return pw.asks_checks(), seen


NOT_AVAILABLE = [("WARN", "asks not available on this host; unseen asks not checked")]


def levels(checks):
    return [(c.level, c.text) for c in checks]


def test_two_unseen_asks_each_warn(monkeypatch):
    out = "mark-brannan/workshop#41\t11\tthe finished part is in camera view\nmark-brannan/workshop#52\t3\tbed lifts clear\n"
    checks, seen = stub_asks(monkeypatch, out)
    assert levels(checks) == [("WARN", "ask unseen 11 days: the finished part is in camera view"), ("WARN", "ask unseen 3 days: bed lifts clear")]
    assert seen[0][0][1:] == ["--repo", "mark-brannan/workshop", "--unseen"] and seen[0][1]["timeout"] <= 10


def test_no_unseen_asks_prints_nothing(monkeypatch):
    assert stub_asks(monkeypatch, "")[0] == []


def test_asks_exit_2_warns_not_available(monkeypatch):
    assert levels(stub_asks(monkeypatch, rc=2)[0]) == NOT_AVAILABLE


def test_asks_missing_warns_not_available(monkeypatch):
    assert levels(stub_asks(monkeypatch, missing=True)[0]) == NOT_AVAILABLE


def test_asks_timeout_warns_not_available(monkeypatch):
    assert levels(stub_asks(monkeypatch, hang=True)[0]) == NOT_AVAILABLE


def test_a_pulled_andon_cord_refuses_start_and_soak(tmp_path, monkeypatch, capsys):
    """After `andon pull`, nothing starts, heats or restarts the printer until the user resets the cord."""
    import argparse

    from shop import printwatch

    def never(*a, **k):
        raise AssertionError("touched the printer with the cord pulled")

    monkeypatch.setattr(printwatch, "ANDON", tmp_path / "pulled")
    monkeypatch.setattr(printwatch, "fetch", never)
    monkeypatch.setattr(printwatch, "preflight", never)
    (tmp_path / "pulled").write_text("2026-12-04T10:05:36-0800 /somewhere\n")
    a = argparse.Namespace(file="x.gcode", cfs=False, bed=None, chamber=None)
    assert printwatch.start(a) == 1
    assert printwatch.soak(a) == 1
    assert "andon cord pulled 2026-12-04T10:05:36-0800" in capsys.readouterr().out


@pytest.mark.parametrize(("state", "confirmed", "unattended", "passes"), [
    ("NOT CLEAR", True, False, True),  # the user saw the frame and said clear: their word starts it
    ("NOT CLEAR", False, False, False),  # evidence against: ask first
    ("NOT CLEAR", False, True, False),
    ("CLEAR", False, False, True),  # assumed set up: no question (owner, 2026-12-05)
    ("CLEAR", True, False, True),
    ("UNSURE", True, False, True),
    ("UNSURE", False, False, True),  # unsure is not evidence against
    ("CLEAR", False, True, True),  # a restart before layer 1
    ("UNSURE", False, True, True),
])
def test_the_bed_gate(monkeypatch, capsys, state, confirmed, unattended, passes):
    from shop import printwatch as pw

    monkeypatch.setattr(pw.bedclear, "live", lambda: (pw.bedclear.Verdict(state, "x" if state != "CLEAR" else ""), [look(state)]))
    remembered = []
    monkeypatch.setattr(pw.bedclear, "remember", lambda f: remembered.append(f))
    assert pw.bed_ok(confirmed, unattended) is passes
    out = capsys.readouterr().out
    assert "bed.jpg" in out and pw.bedclear.CAMERA in out  # every outcome names the frame and the live view
    assert bool(remembered) == (passes and confirmed and not unattended)  # only a bed the user called clear becomes the reference


def test_start_on_a_full_bed_touches_nothing(monkeypatch):
    rc, sent = run_start(monkeypatch)
    from shop import printwatch as pw

    def never(*a, **k):
        raise AssertionError("touched the printer with the bed not clear")

    monkeypatch.setattr(pw.bedclear, "live", lambda: (pw.bedclear.Verdict("NOT CLEAR", "parts mid-plate"), [look("NOT CLEAR")]))
    monkeypatch.setattr(pw, "preflight", never)
    monkeypatch.setattr(pw, "api", never)
    monkeypatch.setattr(pw, "gcode", never)
    a = __import__("argparse").Namespace(file="box.gcode", plate="epoxy", vents="open", cfs=False, fix=False, bed_confirmed=False)
    assert pw.start(a) == 1


def test_a_shortened_flag_is_not_the_confirmation():
    from shop import printwatch as pw

    with pytest.raises(SystemExit):
        pw.main(["start", "box.gcode", "--bed"])
