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


HOT, TEN_MIN = 90.0, 600  # seconds, one sample each: about what the printer keeps
BED_OFF_AT_300 = [HOT] * 300 + [80.0] * 30 + [HOT] * 270
CHAMBER_OPENED = [49.5] * 300 + [44.0] * 30 + [49.5] * 270


def soak_run(monkeypatch, beds, chambers, live=None, targets=(90.0, 50.0), job=None, bed_min=15.0, store=None):
    """Minutes `shop watch soak` waited, its exit code and the gcode it sent, on a stubbed printer that then stays hot."""
    import argparse

    from shop import printwatch as pw

    now, sent, on = [0.0], [], list(targets)

    def fetch(objs):
        b, c = (live or (lambda t: (HOT, 49.5)))(now[0])
        return {**state(bed=(b, on[0]), chamber=(c, on[1])), "gcode_macro _HEAT_HOLD_VARS": {"hold_min": 120}}

    def gcode(s):
        sent.append(s)
        on[:] = [float(w.split("=")[1]) for w in s.split()[1:]]

    def api(path, body=None, timeout=10):
        assert path == "/server/temperature_store"
        if store is not None:
            return store()
        return {"heater_bed": {"temperatures": beds, "targets": [targets[0]] * len(beds)},
                "heater_generic chamber_heater": {"temperatures": chambers, "targets": [targets[1]] * len(chambers)},
                "temperature_sensor chamber_temp": {"temperatures": chambers}}

    monkeypatch.setattr(pw, "andon_pulled", lambda verb: False)
    monkeypatch.setattr(pw, "fetch", fetch)
    monkeypatch.setattr(pw, "gcode", gcode)
    monkeypatch.setattr(pw, "api", api)
    monkeypatch.setattr(pw, "read_job", lambda name: job or Job(name, "ASA", 90.0, 20.0))
    monkeypatch.setattr(pw.time, "monotonic", lambda: now[0])
    monkeypatch.setattr(pw.time, "sleep", lambda s: now.__setitem__(0, now[0] + s))
    rc = pw.soak(argparse.Namespace(file="box.gcode", bed=None, chamber=None, plate="epoxy", over_rating=False, bed_min=bed_min, poll=30))
    return now[0] / 60, rc, sent


@pytest.mark.parametrize("kept", [540, TEN_MIN, 1200])
def test_a_printer_hot_for_long_enough_passes_at_the_first_look(monkeypatch, kept):
    assert soak_run(monkeypatch, [HOT] * kept, [49.5] * kept) == (0.5, 0, [])


def test_a_second_short_of_the_least_history_waits(monkeypatch):
    assert soak_run(monkeypatch, [HOT] * 539, [49.5] * 539)[0] >= 6


@pytest.mark.parametrize(("beds", "chambers", "least"), [
    ([60.0] * 590 + [HOT] * 10, [49.5] * TEN_MIN, 14),  # the bed hot only just now
    ([HOT] * TEN_MIN, [40.0] * 590 + [49.5] * 10, 5),  # the chamber hot only just now: the bed's 10 min are credited
    (BED_OFF_AT_300, [49.5] * TEN_MIN, 10),  # the bed cooled in between
    ([HOT] * TEN_MIN, CHAMBER_OPENED, 5),  # the chamber cooled in between
    ([], [], 15),  # no history
    ([HOT] * 400, [49.5] * 400, 8),  # too little of it: Moonraker restarted
    ([HOT] * TEN_MIN, [49.5] * 400, 5),
    ([60.0] * 480 + [HOT] * 720, [49.5] * 1200, 3),  # 20 min of history, hot for the last 12: the 15 min stand
    ([HOT] * 1200, [40.0] * 480 + [49.5] * 720, 0.5),  # the bed's own 15 min are proven, as today
])
def test_any_doubt_about_the_heat_waits_out_the_soak(monkeypatch, beds, chambers, least):
    waited, rc, sent = soak_run(monkeypatch, beds, chambers)
    assert waited >= least and rc == 0 and sent == []


def unreachable():
    raise TimeoutError("timed out")


@pytest.mark.parametrize("store", [unreachable, dict, lambda: {"heater_bed": {"temperatures": [None] * 600, "targets": [90.0] * 600}}])
def test_a_failed_history_read_is_the_full_soak(monkeypatch, capsys, store):
    assert soak_run(monkeypatch, [], [], store=store) == (15.5, 0, [])
    assert "no usable temperature history" in capsys.readouterr().out


def test_a_history_without_the_chamber_sensor_never_passes_at_once(monkeypatch):
    store = lambda: {"heater_bed": {"temperatures": [HOT] * TEN_MIN, "targets": [90.0] * TEN_MIN}}  # noqa: E731
    waited, rc, _ = soak_run(monkeypatch, [], [], store=store)
    assert waited >= 5 and rc == 0


def test_a_hotter_material_soaks_in_full_at_its_own_temperatures(monkeypatch):
    waited, rc, sent = soak_run(monkeypatch, [HOT] * TEN_MIN, [49.5] * TEN_MIN, job=Job("a.gcode", "ABS", 100.0, 20.0),
                                live=lambda t: (90.0 if t < 600 else 100.0, 49.5))
    assert waited >= 25 and rc == 0 and sent == ["HEAT_HOLD BED=100 CHAMBER=50"]


def test_a_bed_held_for_a_hotter_job_does_not_pass_at_once(monkeypatch):
    waited, _, sent = soak_run(monkeypatch, [100.0] * TEN_MIN, [49.5] * TEN_MIN, targets=(100.0, 50.0), live=lambda t: (100.0, 49.5))
    assert waited >= 5 and sent == []


def test_after_petg_an_asa_job_soaks_in_full(monkeypatch):
    waited, rc, sent = soak_run(monkeypatch, [70.0] * TEN_MIN, [33.0] * TEN_MIN, targets=(70.0, 0.0),
                                live=lambda t: (70.0 if t < 600 else 90.0, 33.0 if t < 2400 else 49.5))
    assert waited >= 40 and rc == 0 and sent == ["HEAT_HOLD BED=90 CHAMBER=50"]


def test_a_cold_start_soaks_in_full(monkeypatch):
    waited, rc, sent = soak_run(monkeypatch, [19.0] * TEN_MIN, [15.0] * TEN_MIN, targets=(0.0, 0.0),
                                live=lambda t: (19.0 if t < 1800 else 90.0, 15.0 if t < 4400 else 49.5))
    assert waited >= 4400 / 60 and rc == 0 and sent == ["HEAT_HOLD BED=90 CHAMBER=50"]


def test_a_restart_just_after_a_cancel_turns_the_heat_back_on_and_passes(monkeypatch):
    assert soak_run(monkeypatch, [HOT] * TEN_MIN, [49.5] * TEN_MIN, targets=(0.0, 0.0)) == (0.5, 0, ["HEAT_HOLD BED=90 CHAMBER=50"])


def test_a_bed_that_dips_at_the_first_look_soaks_in_full(monkeypatch):
    waited, rc, _ = soak_run(monkeypatch, [HOT] * TEN_MIN, [49.5] * TEN_MIN, live=lambda t: (85.0 if t < 60 else 90.0, 49.5))
    assert waited >= 15 and rc == 0


def test_a_longer_hold_asked_for_is_waited_out(monkeypatch):
    waited, rc, _ = soak_run(monkeypatch, [HOT] * TEN_MIN, [49.5] * TEN_MIN, bed_min=30.0)
    assert waited >= 20 and rc == 0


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


from shop.printwatch import checkpoint_due, fault_keys, recoverable, taper_due, taper_pct  # noqa: E402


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


def test_taper_sends_nothing_during_the_start_macro():
    assert taper_due(-10, 83.4, 0.5, 0, None) is None  # probing at Z -10, layer 0: the queue is the macro's
    assert taper_due(0.2, 83.4, 1.0, 1, None) is None
    assert taper_due(83.4, 83.4, 1.0, 400, None) == 70


def test_taper_stands_down_for_a_speed_the_user_set():
    assert taper_due(10, 83.4, 1.75, 50, None) is None
    assert taper_due(80, 83.4, 1.75, 400, 90) is None
    assert taper_due(80, 83.4, 0.9, 400, 90) == 74
    assert taper_due(83.4, 83.4, 1.0, 400, 70) is None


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

    base = dict(file=None, plate=None, vents=None, cfs=False, frames=None, taper=False, taper_from=60, taper_to=70, poll=0, stall_min=20, after_min=0)
    return argparse.Namespace(**{**base, **kw})


def fake_printer(monkeypatch, tmp_path, state, filename):
    from shop import printwatch as pw

    st = {"webhooks": {"state": "ready"}, "print_stats": {"state": state, "filename": filename, "info": {"current_layer": 3}},
          "virtual_sdcard": {"file_position": 1}, "gcode_move": {}}
    monkeypatch.setattr(pw, "fetch", lambda objs: st)
    monkeypatch.setattr(pw, "api", lambda path, body=None, timeout=5: {"gcode_store": []})
    monkeypatch.setattr(pw, "read_job", lambda name: Job(name, "ASA", 90, 50, []))
    monkeypatch.setattr(pw.Path, "home", lambda: tmp_path)
    monkeypatch.setattr(pw, "STATUS", tmp_path / "print-status.md")  # never the repo's own list
    monkeypatch.setattr(pw, "ROOT", tmp_path)  # nor the repo's own kept 3MFs

    def no_ssh(cmd, timeout=60):
        raise OSError("tests never reach the printer")

    monkeypatch.setattr(pw, "on_printer", no_ssh)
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


@pytest.mark.parametrize("jobs", [[], [{"job_id": "0001"}]], ids=["no id", "the last job's id"])
def test_next_reprint_is_told_by_its_print_clock_when_the_job_id_cannot(monkeypatch, tmp_path, capsys, jobs):
    pw = fake_printer(monkeypatch, tmp_path, "printing", "lid.gcode")
    st = pw.fetch(["x"])
    st["print_stats"]["info"]["current_layer"] = 13
    st["print_stats"]["print_duration"] = 300.0
    st["virtual_sdcard"]["layer_count"] = 35
    monkeypatch.setattr(pw, "api", lambda path, body=None, timeout=5: {"gcode_store": [], "jobs": jobs})
    monkeypatch.setattr(pw, "frame", lambda a: 0)
    frames = tmp_path / ".local/state/print-watch/lid"
    frames.mkdir(parents=True)
    for name in ("layer-0002.jpg", "layer-0030.jpg"):
        (frames / name).write_bytes(b"")
    (frames / "last-duration").write_text("1400.0")  # the last job's, at layer 30
    (frames / "job").write_text("0001")
    monkeypatch.setattr(pw.time, "sleep", lambda s: (_ for _ in ()).throw(AssertionError("no checkpoint framed")))
    assert pw.next_(watch_args()) == 0
    assert "CHECKPOINT layer 10 of 35" in capsys.readouterr().out
    st["print_stats"]["info"]["current_layer"] = 16  # still no right id: the frames stay
    st["print_stats"]["print_duration"] = 360.0
    (frames / "layer-0010.jpg").write_bytes(b"")  # the faked frame() writes none
    assert pw.next_(watch_args()) == 0
    assert "CHECKPOINT layer 15 of 35" in capsys.readouterr().out
    # the next call gets this job's id: its own frames stay
    monkeypatch.setattr(pw, "api", lambda path, body=None, timeout=5: {"gcode_store": [], "jobs": [{"job_id": "0002"}]})
    st["print_stats"]["info"]["current_layer"] = 21
    st["print_stats"]["print_duration"] = 420.0
    assert pw.next_(watch_args()) == 0
    assert "CHECKPOINT layer 20 of 35" in capsys.readouterr().out
    assert (frames / "layer-0010.jpg").exists()


def test_fresh_frames_forgets_frames_no_job_id_was_recorded_for(tmp_path):
    from shop.printwatch import fresh_frames

    (tmp_path / "layer-0002.jpg").write_bytes(b"")
    fresh_frames(tmp_path, "7")
    assert not (tmp_path / "layer-0002.jpg").exists()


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


# The end of a job: 2026-12-03, k2-nozzle-wiper_gauge-spring.gcode. History said "completed", 22 min, 1858 of
# 2055 mm; the bed sat at Z 172.81 and a key559 shutdown came 5.5 min after watch DONE (card 179634681556665489).
# The payloads below are shaped like Moonraker's answers; none was read from the printer.

SPRING = "k2-nozzle-wiper_gauge-spring.gcode"
STATUS_MD = """\
# Print status

| Project | State | Last print | Problems with the last print | Next, notes |
|---|---|---|---|---|
| [k2-nozzle-wiper](projects/k2-nozzle-wiper/) · [out](projects/k2-nozzle-wiper/out/) | printing | 2026-12-03 | | |

## Indefinitely deferred

Listed by name only.

- imu-tray
"""


def end_state(job, layer, web="ready", msg="", z=172.81, homed="xyz"):
    return {"webhooks": {"state": web, "state_message": msg},
            "print_stats": {"state": job, "filename": SPRING, "info": {"current_layer": layer}, "print_duration": 1300.0,
                            "filament_used": 1858.0, "message": ""},
            "virtual_sdcard": {"file_position": 5, "layer": layer, "layer_count": 120}, "gcode_move": {},
            "toolhead": {"position": [205.0, 355.5, z, 0.0], "homed_axes": homed},
            "exclude_object": {"excluded_objects": ["spring_b"]}}


def watch_a_job_end(monkeypatch, tmp_path, fault_at=None, after_min=10, judged=None, new_job_at=None, late=False):
    """``next`` over the last layer of the spring job, the printer's clock run by the watcher's own sleeps.
    ``fault_at``: seconds after watch DONE when Klipper shuts down on key559. ``new_job_at``: when another job
    starts and trips key22 at its home. ``late``: the last layer's frame is not yet encoded at DONE.
    Returns (exit, final frames grabbed, print-status.md)."""
    pw = fake_printer(monkeypatch, tmp_path, "printing", SPRING)
    (tmp_path / "print-status.md").write_text(STATUS_MD)
    clock, calls, done_at = [0.0], [0], 30.0
    monkeypatch.setattr(pw.time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(pw.time, "sleep", lambda s: clock.__setitem__(0, clock[0] + s))
    down = lambda: fault_at is not None and clock[0] >= done_at + fault_at
    other = lambda: new_job_at is not None and clock[0] >= done_at + new_job_at

    def fetch(objs):
        calls[0] += 1
        if calls[0] <= 3:  # running_file, then the last layer printing, before and after the footing is read
            return end_state("printing", 120)
        if other():
            st = end_state("printing", 1, z=0.3)
            st["print_stats"].update(filename="other.gcode", filament_used=40.0)
            st["exclude_object"]["excluded_objects"] = ["other_part"]
            return st
        if down():
            return end_state("complete", 0, "shutdown", "key559 chamber_heater not heating at expected rate")
        return end_state("complete", 0)

    def api(path, body=None, timeout=5):
        store = [{"message": "echo: END_PRINT", "time": 100.0}]
        if down():
            store.append({"message": '!! {"code":"key559","msg":"chamber_heater not heating at expected rate"}', "time": 500.0})
        if other():
            store.append({"message": '!! {"code":"key22","msg":"No trigger on y"}', "time": 400.0})
        return {"gcode_store": store, "jobs": [{"job_id": "0042"}]}

    monkeypatch.setattr(pw, "fetch", fetch)
    monkeypatch.setattr(pw, "api", api)
    monkeypatch.setattr(pw, "read_job", lambda name: Job(name, "ASA", 90, 10, [], 0, 22 * 60, 2055))
    frames = tmp_path / ".local/state/print-watch" / Path(SPRING).stem
    frames.mkdir(parents=True)
    for name in ("layer-0002.jpg", "layer-0010.jpg", "layer-0119.jpg"):
        (frames / name).write_bytes(b"")
    (frames / "last-duration").write_text("1300.0")
    (frames / "job").write_text("0042")
    grabbed = []

    def frame(a):
        grabbed.append(a.layer)
        return 1 if late and grabbed == [120] else 0

    monkeypatch.setattr(pw, "frame", frame)
    a = watch_args(poll=30, after_min=after_min)
    if judged is not None:
        a.judge_final = True
        monkeypatch.setattr(pw, "judge", lambda path, layer, count: (judged, 0.002))
    rc = pw.next_(a)
    return rc, grabbed, (tmp_path / "print-status.md").read_text()


def watched_entries(text):
    lines = text.splitlines()
    i = lines.index("## Watched jobs")
    j = next(k for k in range(i + 1, len(lines)) if lines[k].startswith("## "))
    return [ln for ln in lines[i:j] if ln.startswith("- ")]


def test_a_fault_after_a_complete_job_goes_to_print_status_in_plain_words(monkeypatch, tmp_path, capsys):
    rc, grabbed, text = watch_a_job_end(monkeypatch, tmp_path, fault_at=330)
    assert rc == 1  # a fault for the user, though the job said complete
    assert grabbed == [120]  # the final frame, after the last layer
    (entry,) = watched_entries(text)
    for words in (f"{SPRING}: the printer said the job was complete at layer 120.",
                  "5.5 min after the end, a fault: Klipper shutdown (key559): key559 chamber_heater not heating at expected rate.",
                  "The printer is in a fault now.",
                  "Dropped from the job: spring_b.",
                  "It used 1858 of the 2055 mm of filament the slicer planned: 10% of the planned filament was never laid down.",
                  "Bed at Z 172.8 mm.",
                  "final.jpg, not yet looked at."):
        assert words in entry
    out = capsys.readouterr().out
    assert "watch DONE" in out and "watch END: " + entry.split(", ", 1)[1] in out


def test_the_watched_jobs_section_leaves_the_table_and_the_deferred_list_as_they_were(monkeypatch, tmp_path):
    import importlib.util

    from shop import serve

    watch_a_job_end(monkeypatch, tmp_path, fault_at=330)
    text = (tmp_path / "print-status.md").read_text()
    assert text.index("## Watched jobs") < text.index("## Indefinitely deferred")
    spec = importlib.util.spec_from_file_location("report", Path(__file__).parents[1] / ".claude/skills/print-status/report.py")
    report = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(report)
    assert report.parse(text) == report.parse(STATUS_MD)
    rows, deferred = serve.print_status(tmp_path)
    assert list(rows) == ["k2-nozzle-wiper"] and deferred == ["imu-tray"]


def test_a_quiet_end_is_written_after_the_whole_watch(monkeypatch, tmp_path, capsys):
    rc, _, text = watch_a_job_end(monkeypatch, tmp_path, fault_at=11 * 60)  # after the window: not this watch's to see
    assert rc == 3
    (entry,) = watched_entries(text)
    assert "No fault in the 10 min watched after the end." in entry and "fault:" not in entry


def test_a_new_job_inside_the_window_ends_the_watch_and_lends_nothing_to_the_old_one(monkeypatch, tmp_path):
    rc, _, text = watch_a_job_end(monkeypatch, tmp_path, new_job_at=180)
    assert rc == 3  # the new job's key22 at its home is not the ended job's fault
    (entry,) = watched_entries(text)
    assert "Another job started 3.0 min after the end; the watch stopped there." in entry
    assert "key22" not in entry and "other_part" not in entry and "Dropped from the job: spring_b." in entry
    assert "1858 of the 2055 mm" in entry and "Bed at Z 172.8 mm." in entry


def test_a_last_frame_not_yet_encoded_at_the_end_is_grabbed_again_after_the_watch(monkeypatch, tmp_path):
    _, grabbed, text = watch_a_job_end(monkeypatch, tmp_path, late=True)
    assert grabbed == [120, 119, 120]
    assert "Final frame after layer 120: " in text


def test_a_new_jobs_timelapse_is_not_taken_for_the_last_frame(monkeypatch, tmp_path):
    _, grabbed, text = watch_a_job_end(monkeypatch, tmp_path, late=True, new_job_at=180)
    assert grabbed == [120, 119]
    assert "Final frame after layer 119 of 120: " in text


def test_after_min_0_reads_once_and_ends(monkeypatch, tmp_path):
    rc, _, text = watch_a_job_end(monkeypatch, tmp_path, after_min=0)
    assert rc == 3 and "not watched after it (--after-min 0)" in text


def test_run_has_the_model_read_the_final_frame(monkeypatch, tmp_path):
    rc, _, text = watch_a_job_end(monkeypatch, tmp_path, after_min=0, judged="HIDDEN: the toolhead is over the plate")
    assert "the model reads it as: part hidden: the toolhead is over the plate." in text


def test_the_watched_jobs_keep_the_newest_ten(tmp_path):
    from shop.printwatch import WATCHED_KEEP, record_end

    status = tmp_path / "print-status.md"
    status.write_text(STATUS_MD)
    for n in range(12):
        assert record_end(status, f"job {n}")
    entries = watched_entries(status.read_text())
    assert entries == [f"- job {n}" for n in range(11, 11 - WATCHED_KEEP, -1)]
    assert status.read_text().count("## Watched jobs") == 1


def test_record_end_appends_where_there_is_no_deferred_list_and_skips_a_missing_file(tmp_path):
    from shop.printwatch import record_end

    status = tmp_path / "print-status.md"
    assert not record_end(status, "job")
    status.write_text("# Print status\n\n| a |\n")
    assert record_end(status, "job")
    assert status.read_text().endswith("\n\n- job\n") and "| a |\n\n## Watched jobs" in status.read_text()


def test_bed_words_say_unknown_when_z_is_not_homed():
    from shop.printer import bed_words

    assert bed_words({"position": [0, 0, 172.81, 0], "homed_axes": "xyz"}) == "bed at Z 172.8 mm"
    assert bed_words({"position": [0, 0, 172.81, 0], "homed_axes": "xy"}) == "bed position unknown: Z is not homed"


def test_end_words_without_a_frame_or_a_reading():
    from shop.printwatch import end_words

    words = end_words(Job("a.gcode", "PETG", 70, 5), "standby", 0, None, "No fault.", "")
    assert words == "a.gcode: the printer went to standby with no job loaded at layer 0. No fault. Bed position not read. No final frame: the camera gave none."


def test_frame_cadence_scales_with_job_length():
    from shop.printwatch import EVERY_MIN, frame_every

    assert frame_every(22 * 60) == pytest.approx(66)  # 5% of a 22 min job
    assert frame_every(10 * 3600) == EVERY_MIN * 60  # a long job keeps the 15 minute ceiling
    assert frame_every(0) == EVERY_MIN * 60  # no estimate in the file


def frames_of(layers: int, minutes: float, est_min: float) -> list[float]:
    """Print minutes of each checkpoint over a job of even layers, with the cadence its estimate sets."""
    from shop.printwatch import frame_every

    per, seen, at, got = minutes * 60 / layers, set(), 0.0, []
    for layer in range(1, layers + 1):
        dur = layer * per
        c = checkpoint_due(layer, seen, dur - at, every=frame_every(est_min * 60))
        if c is not None:
            seen.add(c)
            at = dur
            got.append(dur / 60)
    return got


def test_a_22_minute_job_has_no_gap_over_a_twentieth_of_it():
    # 2026-12-03: 3 frames in a 22 min job, and a 15 min gap in which the part failed
    got = frames_of(60, 22, 22)
    gaps = [b - a for a, b in zip(got, got[1:])]
    assert len(got) >= 15
    assert max(gaps[1:]) <= 22 * 0.05 + 22 / 60 + 1e-9  # after layer 10's frame: a twentieth, one layer late at most
    long = frames_of(500, 600, 600)
    assert max(b - a for a, b in zip(long[1:], long[2:])) <= 15 + 600 / 500 + 1e-9  # unchanged for a 10 h job


def test_next_frames_a_short_job_by_its_estimate(monkeypatch, tmp_path, capsys):
    pw = fake_printer(monkeypatch, tmp_path, "printing", "lid.gcode")
    st = pw.fetch(["x"])
    st["print_stats"]["info"]["current_layer"] = 21
    st["print_stats"]["print_duration"] = 380.0
    monkeypatch.setattr(pw, "api", lambda path, body=None, timeout=5: {"gcode_store": [], "jobs": [{"job_id": "7"}]})
    monkeypatch.setattr(pw, "read_job", lambda name: Job(name, "PETG", 70, 5, [], 0, 22 * 60))
    monkeypatch.setattr(pw, "frame", lambda a: 0)
    frames = tmp_path / ".local/state/print-watch/lid"
    frames.mkdir(parents=True)
    for name in ("layer-0002.jpg", "layer-0010.jpg"):
        (frames / name).write_bytes(b"")
    (frames / "last-duration").write_text("300.0")  # 80 s ago: past 66 s, far short of 15 min
    (frames / "job").write_text("7")
    assert pw.next_(watch_args()) == 0
    assert "CHECKPOINT layer 20 " in capsys.readouterr().out


def test_the_judge_may_say_the_part_is_hidden():
    from shop.printwatch import JUDGE, caption

    assert "HIDDEN" in JUDGE
    assert caption("HIDDEN: nozzle over the part") == "part hidden: nozzle over the part"
    assert caption("OK") == "OK"


def kept_3mf(path, parts):
    """A kept 3MF of named boxes, each (name, width, depth, height), standing on the bed."""
    import zipfile

    import trimesh

    objs, items, names = [], [], []
    for i, (name, w, d, h) in enumerate(parts, 1):
        m = trimesh.creation.box(bounds=[(0, 0, 0), (w, d, h)])
        v = "".join(f'<vertex x="{x}" y="{y}" z="{z}"/>' for x, y, z in m.vertices)
        t = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in m.faces)
        objs.append(f'<object id="{i}"><mesh><vertices>{v}</vertices><triangles>{t}</triangles></mesh></object>')
        items.append(f'<item objectid="{i}" transform="1 0 0 0 1 0 0 0 1 {60 * i} 100 0"/>')
        names.append(f'<object id="{i}"><metadata key="name" value="{name}"/></object>')
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("3D/3dmodel.model", '<model xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
                   f'<resources>{"".join(objs)}</resources><build>{"".join(items)}</build></model>')
        z.writestr("Metadata/model_settings.config", f'<config>{"".join(names)}</config>')


def framed(monkeypatch, tmp_path, height, name="part.gcode", upto=250, header=None, job="1", after=None):
    """The layers framed by successive ``next`` calls over a mocked 300-layer job at 0.2 mm, quick enough that the
    time rule never fires: the printer is a counter, one layer per poll, and the camera a stub.
    ``after`` maps a framed layer to what happens between that ``next`` call and the one after it."""
    pw = fake_printer(monkeypatch, tmp_path, "printing", name)
    at = {"layer": 0}

    def fetch(objs):
        if objs == pw.WATCH_OBJECTS:
            at["layer"] += 1
        n = at["layer"]
        return {"webhooks": {"state": "ready"},
                "print_stats": {"state": "printing", "filename": name, "info": {"current_layer": n}, "print_duration": float(n)},
                "virtual_sdcard": {"file_position": n, "layer_count": 300},
                "gcode_move": {"gcode_position": [0, 0, n * 0.2, 0], "speed_factor": 1.0}}

    monkeypatch.setattr(pw, "fetch", fetch)
    monkeypatch.setattr(pw, "api", lambda path, body=None, timeout=5: {"gcode_store": [], "jobs": [{"job_id": job}] if job else []})
    if header:
        monkeypatch.setattr(pw, "on_printer", lambda cmd, timeout=60: header)
    monkeypatch.setattr(pw, "read_job", lambda n: Job(n, "ASA", 90, height, []))
    monkeypatch.setattr(pw, "frame", lambda a: Path(a.out).write_bytes(b"") and 0 or 0)
    got = []
    while not got or got[-1] < upto:
        a = watch_args()
        assert pw.next_(a) == 0
        got.append(a.last_frame[0])
        (after or {}).get(got[-1], lambda: None)()
    return got


AS_TODAY = [2, 10, 40, 70, 100, 130, 160, 190, 220, 250]


def test_a_part_over_the_tip_ratio_is_framed_every_10_layers(monkeypatch, tmp_path, capsys):
    kept_3mf(tmp_path / "projects/part/out/part.3mf", [("post", 20, 20, 60)])  # ratio 3.0
    assert framed(monkeypatch, tmp_path, 60) == [2, *range(10, 251, 10)]
    line = "footing  post: 60.0 mm tall, mean foot 20.0 mm, ratio 3.00 (limit 2.5); a frame about every 10 layers"
    assert capsys.readouterr().out.count(line) == 1  # said once a job, not at every frame


def test_a_plates_kept_3mf_is_read_too(monkeypatch, tmp_path):
    kept_3mf(tmp_path / "plates/out/part.3mf", [("post", 20, 20, 60)])
    assert framed(monkeypatch, tmp_path, 60) == [2, *range(10, 251, 10)]


@pytest.mark.parametrize("width", [24, 30])  # 60 tall: exactly the 2.5 ratio, and under it
def test_a_part_at_or_under_the_tip_ratio_is_watched_as_today(monkeypatch, tmp_path, capsys, width):
    kept_3mf(tmp_path / "projects/part/out/part.3mf", [("block", width, width, 60)])
    assert framed(monkeypatch, tmp_path, 60) == AS_TODAY
    out = capsys.readouterr().out
    assert f"footing  block: 60.0 mm tall, mean foot {width:.1f} mm, ratio {60 / width:.2f} (limit 2.5)" in out
    assert "every 10 layers" not in out


def test_the_extra_frames_stop_at_the_tall_parts_top(monkeypatch, tmp_path):
    # the post's 20 mm are layers 1 to 100; the block beside it goes on alone
    kept_3mf(tmp_path / "plates/out/part.3mf", [("post", 5, 5, 20), ("block", 50, 50, 60)])
    assert framed(monkeypatch, tmp_path, 60) == [2, *range(10, 91, 10), 120, 150, 180, 210, 240, 270]


def test_no_kept_3mf_is_watched_as_today(monkeypatch, tmp_path, capsys):
    assert framed(monkeypatch, tmp_path, 60) == AS_TODAY
    assert "footing  not read: no kept 3MF matches its name; frames as usual" in capsys.readouterr().out


def test_a_3mf_rebuilt_since_the_slice_is_not_this_jobs_footing(monkeypatch, tmp_path, capsys):
    # 2026-12-09: the gauge-springs 3MF was rebuilt 23.1 tall beside a g-code 20.4 tall
    kept_3mf(tmp_path / "projects/part/out/part.3mf", [("post", 5, 5, 23.1)])
    assert framed(monkeypatch, tmp_path, 20.4) == AS_TODAY
    assert "part.3mf is 23.1 mm tall and the job 20.4" in capsys.readouterr().out


@pytest.mark.parametrize("width, layers, sliced, said", [
    (30, AS_TODAY, "2026-12-01 at 10:00:00", True),  # under the ratio as it is now: the printed foot may have been narrower
    (20, [2, *range(10, 251, 10)], "2026-12-01 at 10:00:00", True),  # over it: the extra frames are kept
    (30, AS_TODAY, "2026-12-05 at 09:58:00", False),  # the slice and its model committed together, two minutes on
    (30, AS_TODAY, "2026-12-06 at 10:00:00", False),
])
def test_a_3mf_that_changed_shape_at_the_same_height_is_said(monkeypatch, tmp_path, capsys, width, layers, sliced, said):
    import subprocess

    kept_3mf(tmp_path / "projects/part/out/part.3mf", [("post", width, width, 60)])
    when = "2026-12-05T10:00:00"
    env = {"GIT_AUTHOR_DATE": when, "GIT_COMMITTER_DATE": when, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t", "PATH": "/usr/bin:/bin"}
    for cmd in (["init", "-q"], ["add", "projects"], ["commit", "-qm", "foot changed"]):
        subprocess.run(["git", "-C", str(tmp_path), *cmd], check=True, env=env)
    date, _, at = sliced.partition(" at ")
    assert framed(monkeypatch, tmp_path, 60, header=f"; generated by OrcaSlicer 2.5.2 on {date} at {at}\n") == layers
    note = f"footing  part.3mf changed shape 2026-12-05 10:00, after this job was sliced {date} {at[:5]}"
    assert capsys.readouterr().out.count(note) == said


def test_a_3mf_rebuilt_during_the_print_leaves_the_jobs_frames_alone(monkeypatch, tmp_path, capsys):
    kept = tmp_path / "projects/part/out/part.3mf"
    kept_3mf(kept, [("post", 20, 20, 60)])
    got = framed(monkeypatch, tmp_path, 60, after={40: lambda: kept_3mf(kept, [("post", 20, 20, 75)]), 80: kept.unlink})
    assert got == [2, *range(10, 251, 10)]
    assert capsys.readouterr().out.count("footing  ") == 1


def test_a_new_job_of_the_same_file_reads_its_own_footing(monkeypatch, tmp_path):
    kept = tmp_path / "projects/part/out/part.3mf"
    kept_3mf(kept, [("post", 20, 20, 60)])
    assert framed(monkeypatch, tmp_path, 60, job="1") == [2, *range(10, 251, 10)]
    kept_3mf(kept, [("post", 30, 30, 60)])
    assert framed(monkeypatch, tmp_path, 60, job="2") == AS_TODAY
    kept_3mf(kept, [("post", 20, 20, 60)])
    assert framed(monkeypatch, tmp_path, 60, job="3") == [2, *range(10, 251, 10)]


@pytest.mark.parametrize("job, spoil", [
    ("1", lambda f: f.write_text("")),  # the kept answer is damaged
    ("", lambda f: None),  # the printer can't say which job this is, so no answer is kept
])
def test_frames_that_fall_back_during_a_print_say_so(monkeypatch, tmp_path, capsys, job, spoil):
    kept = tmp_path / "projects/part/out/part.3mf"
    kept_3mf(kept, [("post", 20, 20, 60)])

    def rebuilt():
        kept_3mf(kept, [("post", 20, 20, 75)])
        spoil(tmp_path / ".local/state/print-watch/part/tall-to")
        capsys.readouterr()

    assert framed(monkeypatch, tmp_path, 60, job=job, after={40: rebuilt}) == [2, 10, 20, 30, *range(40, 251, 30)]
    assert "part.3mf is 75.0 mm tall and the job 60.0, so it is not the model this was sliced from; frames as usual" in capsys.readouterr().out


def test_a_fault_before_layer_1_waits_for_no_footing(monkeypatch, tmp_path, capsys):
    pw = fake_printer(monkeypatch, tmp_path, "printing", "part.gcode")
    st = pw.fetch(["x"])
    st["print_stats"]["info"]["current_layer"] = 0
    st["webhooks"]["state_message"] = "key836"
    read = []
    monkeypatch.setattr(pw, "tall_to", lambda job: read.append("3MF") or 0.0)
    monkeypatch.setattr(pw, "reshaped", lambda name: read.append("git") or "")
    assert pw.next_(watch_args()) == 1
    assert "watch FAULT at layer 0: key836" in capsys.readouterr().out and read == []


def test_a_fault_during_the_footing_read_is_seen_before_the_frame(monkeypatch, tmp_path, capsys):
    pw = fake_printer(monkeypatch, tmp_path, "printing", "part.gcode")  # at layer 3: the layer 2 frame is due
    st = pw.fetch(["x"])

    def slow_read(job):
        st["webhooks"]["state_message"] = "key836"
        return 0.0

    monkeypatch.setattr(pw, "tall_to", slow_read)
    monkeypatch.setattr(pw.time, "sleep", lambda s: pytest.fail("waited a poll first"))
    monkeypatch.setattr(pw, "frame", lambda a: pytest.fail("took the frame first"))
    assert pw.next_(watch_args()) == 1
    assert "watch FAULT at layer 3: key836" in capsys.readouterr().out


def test_the_reshaped_note_comes_after_the_first_frame_and_once(monkeypatch, tmp_path, capsys):
    from shop import printwatch as pw

    kept_3mf(tmp_path / "projects/part/out/part.3mf", [("post", 20, 20, 60)])
    monkeypatch.setattr(pw, "reshaped", lambda name: "NOTE")
    framed(monkeypatch, tmp_path, 60, upto=30)
    out = capsys.readouterr().out
    assert out.count("footing  NOTE") == 1
    assert out.index("CHECKPOINT layer 2 ") < out.index("NOTE") < out.index("CHECKPOINT layer 10 ")


def test_the_reshaped_note_has_one_budget_for_all_its_calls(monkeypatch, tmp_path):
    # each git call is slow but inside its own cap; only the total is over
    import subprocess
    import time

    from shop import printwatch as pw

    kept_3mf(tmp_path / "projects/part/out/part.3mf", [("post", 30, 30, 60)])
    who = ["-c", "user.name=t", "-c", "user.email=t@t"]
    git = ["git", "-C", str(tmp_path), *who]
    for cmd in (["init", "-q"], ["add", "projects"], ["commit", "-qm", "part"]):
        subprocess.run([*git, *cmd], check=True)
    clock, real = [0.0], subprocess.run

    def slow(cmd, timeout, **kw):
        clock[0] += min(4.0, max(0.0, timeout))
        if timeout < 4:
            raise subprocess.TimeoutExpired(cmd, timeout)
        return real(cmd, timeout=timeout, **kw)

    monkeypatch.setattr(pw, "ROOT", tmp_path)
    monkeypatch.setattr(time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(subprocess, "run", slow)
    monkeypatch.setattr(pw, "on_printer", lambda cmd, timeout: slow(["true"], timeout, capture_output=True) and
                        "; generated by OrcaSlicer 2.5.2 on 2026-11-01 at 10:00:00")
    assert pw.reshaped("part.gcode") == f"part.3mf: not checked for a change since the slice, out of time ({pw.NOTE_S} s, 4.0 of it the printer's ssh)"
    assert clock[0] <= pw.NOTE_S < 30  # 30 s is an ordinary poll


@pytest.mark.parametrize("parts", [[], [("post", 20, 20, 75)]])  # no kept 3MF; one of another height
def test_no_reshaped_note_where_no_footing_was_read(monkeypatch, tmp_path, parts):
    from shop import printwatch as pw

    if parts:
        kept_3mf(tmp_path / "projects/part/out/part.3mf", parts)
    monkeypatch.setattr(pw, "reshaped", lambda name: pytest.fail("the note ran"))
    assert framed(monkeypatch, tmp_path, 60, upto=40) == [2, 10, 40]


@pytest.mark.parametrize("text", ["-5", "999", "nan", "inf"])
def test_a_kept_answer_no_part_could_have_is_read_again(monkeypatch, tmp_path, text):
    kept_3mf(tmp_path / "projects/part/out/part.3mf", [("post", 20, 20, 60)])
    f = tmp_path / ".local/state/print-watch/part/tall-to"
    assert framed(monkeypatch, tmp_path, 60, after={20: lambda: f.write_text(text)}) == [2, *range(10, 251, 10)]
    assert f.read_text() == "60.0"


def test_one_failed_read_is_tried_again_at_the_next_frame(monkeypatch, tmp_path, capsys):
    kept = tmp_path / "projects/part/out/part.3mf"
    kept.parent.mkdir(parents=True)
    kept.write_bytes(b"half a zip")
    assert framed(monkeypatch, tmp_path, 60, after={2: lambda: kept_3mf(kept, [("post", 20, 20, 60)])}) == [2, *range(10, 251, 10)]
    out = capsys.readouterr().out
    assert out.count("footing  not read: ") == 1 and out.count("footing  post: ") == 1


def test_a_3mf_that_never_reads_goes_quiet_after_its_retry(monkeypatch, tmp_path, capsys):
    (tmp_path / "plates/out").mkdir(parents=True)
    (tmp_path / "plates/out/part.3mf").write_bytes(b"half a zip")
    assert framed(monkeypatch, tmp_path, 60) == AS_TODAY
    out = capsys.readouterr().out
    assert out.count("footing  not read: ") == 2 and out.count("read once more at the next frame") == 1


def test_an_answer_that_cant_be_written_never_ends_the_watch(monkeypatch, tmp_path, capsys):
    kept_3mf(tmp_path / "projects/part/out/part.3mf", [("post", 20, 20, 60)])
    real = Path.write_text

    def full_disk(self, text, *a, **kw):
        if self.name.startswith("tall-to"):
            real(self, text[:1])
            raise OSError("No space left on device")
        return real(self, text, *a, **kw)

    monkeypatch.setattr(Path, "write_text", full_disk)
    assert framed(monkeypatch, tmp_path, 60, upto=40) == [2, 10, 20, 30, 40]
    assert not (tmp_path / ".local/state/print-watch/part/tall-to").exists()  # never half an answer
    assert "footing  not kept: No space left on device" in capsys.readouterr().out


def test_a_slice_time_that_cant_be_read_costs_no_frames(monkeypatch, tmp_path):
    kept_3mf(tmp_path / "projects/part/out/part.3mf", [("post", 20, 20, 60)])  # no git here, and no header
    from shop import printwatch as pw

    monkeypatch.setattr(pw.gcodeage, "last_change", lambda model, root: 1 / 0)
    assert framed(monkeypatch, tmp_path, 60, header="; nothing") == [2, *range(10, 251, 10)]


def test_an_unreadable_3mf_never_ends_the_watch(monkeypatch, tmp_path, capsys):
    (tmp_path / "plates/out").mkdir(parents=True)
    (tmp_path / "plates/out/part.3mf").write_bytes(b"not a zip")
    assert framed(monkeypatch, tmp_path, 60) == AS_TODAY
    assert "footing  not read: " in capsys.readouterr().out


def test_the_tip_ratio_is_the_slice_guards_own(monkeypatch, tmp_path):
    from shop import footing

    kept_3mf(tmp_path / "plates/out/part.3mf", [("post", 20, 20, 60)])
    monkeypatch.setattr(footing, "RATIO", 3.5)
    assert framed(monkeypatch, tmp_path, 60) == AS_TODAY


def test_a_tall_part_without_a_layer_count_still_gets_its_frames():
    assert checkpoint_due(20, {10}) is None
    assert checkpoint_due(21, {10}, tall=True) == 20
    assert checkpoint_due(20, {10}, tall=True) is None
    assert checkpoint_due(16, {10}, count=35, tall=True) == 15  # a short job's closer stride stays
