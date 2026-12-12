import json

import pytest

from shop import ledger

ASA = {"filament_type": "ASA", "filament_name": "Generic ASA", "filament_total": 10000.0,
       "filament_weight_total": 30.0, "estimated_time": 5400, "slicer": "OrcaSlicer"}


def job(job_id, status, used, start, metadata=None, seconds=3600.0):
    return {"job_id": job_id, "filename": f"{job_id}.gcode", "status": status, "filament_used": used,
            "print_duration": seconds, "total_duration": seconds + 600, "start_time": start, "end_time": start + seconds + 600,
            "metadata": metadata or {}, "exists": True}


FULL = job("000001", "completed", 9000.0, 1000.0, ASA)  # 9 of 10 m sliced at 30 g
BARE = job("000002", "completed", 4000.0, 2000.0)  # no metadata: 4 m at the unknown density
CANCELLED = job("000003", "cancelled", 1000.0, 3000.0, {**ASA, "filament_type": "PETG"}, seconds=600.0)
ERROR = job("000004", "error", 0.0, 4000.0, seconds=0.0)
HISTORY = [FULL, BARE, CANCELLED, ERROR]


def held(path):
    return {r["job_id"]: r for r in ledger.load(path)}


def test_grams_scale_the_sliced_weight_by_what_was_extruded():
    assert ledger.grams(FULL) == (pytest.approx(27.0), False)
    assert ledger.grams(CANCELLED) == (pytest.approx(3.0), False)


def test_grams_without_sliced_weight_are_estimated_from_length_and_density():
    assert ledger.grams(BARE) == (pytest.approx(4 * 2.405 * 1.2), True)
    petg = job("000009", "completed", 1000.0, 1.0, {"filament_type": "PETG"})
    assert ledger.grams(petg) == (pytest.approx(2.405 * 1.27), True)


def test_a_job_that_extruded_nothing_is_zero_and_no_estimate():
    assert ledger.grams(ERROR) == (0.0, False)


def test_pull_stores_each_job_with_grams_estimate_flag_and_pull_time(tmp_path):
    path = tmp_path / "deep" / "ledger.jsonl"
    assert ledger.pull(path, HISTORY, now=50) == {"printer": 4, "new": 4, "changed": 0, "kept": 0}
    got = held(path)
    assert [(r["grams"], r["grams_estimated"]) for r in got.values()] == [(27.0, False), (11.54, True), (3.0, False), (0.0, False)]
    assert got["000001"]["metadata"] == ASA and got["000001"]["pulled"] == 50
    assert got["000003"]["filament_used"] == 1000.0 and got["000003"]["status"] == "cancelled"
    assert len(path.read_text().splitlines()) == 4


def test_pulling_twice_changes_nothing(tmp_path):
    path = tmp_path / "ledger.jsonl"
    ledger.pull(path, HISTORY, now=50)
    before = path.read_bytes()
    assert ledger.pull(path, HISTORY, now=99) == {"printer": 4, "new": 0, "changed": 0, "kept": 0}
    assert path.read_bytes() == before


def test_a_job_the_printer_forgot_stays(tmp_path):
    path = tmp_path / "ledger.jsonl"
    ledger.pull(path, HISTORY, now=50)
    assert ledger.pull(path, [ERROR], now=99)["kept"] == 3
    assert set(held(path)) == {"000001", "000002", "000003", "000004"}


def test_a_job_that_finished_since_the_last_pull_is_updated(tmp_path):
    path = tmp_path / "ledger.jsonl"
    ledger.pull(path, [{**FULL, "status": "in_progress", "filament_used": 100.0}], now=50)
    assert ledger.pull(path, [FULL], now=99)["changed"] == 1
    assert held(path)["000001"] == ledger.record(FULL, 99)


def test_a_reset_printer_reusing_a_job_id_does_not_overwrite_the_old_job(tmp_path):
    path = tmp_path / "ledger.jsonl"
    ledger.pull(path, [FULL], now=50)
    ledger.pull(path, [job("000001", "completed", 500.0, 9000.0)], now=99)
    assert [r["start_time"] for r in ledger.load(path)] == [1000.0, 9000.0]


def test_history_is_paged_until_a_short_page():
    asked = []

    def api(path):
        asked.append(path)
        start = int(path.split("start=")[1].split("&")[0])
        return {"count": 1, "jobs": HISTORY[start:start + 2]}

    assert ledger.fetch_history(api, page=2) == HISTORY
    assert [p.split("start=")[1].split("&")[0] for p in asked] == ["0", "2", "4"]


def test_summary_numbers(tmp_path):
    path = tmp_path / "ledger.jsonl"
    ledger.pull(path, HISTORY, now=50)
    s = ledger.summarize(ledger.load(path))
    assert (s["jobs"], s["grams"], s["estimated"], s["seconds"]) == (4, pytest.approx(41.54), True, 7800.0)
    assert {k: (v["jobs"], v["grams"]) for k, v in s["by_status"].items()} == {
        "completed": (2, pytest.approx(38.54)), "cancelled": (1, 3.0), "error": (1, 0.0)}
    assert {k: (v["grams"], v["estimated"]) for k, v in s["by_material"].items()} == {
        "ASA": (27.0, False), "?": (11.54, True), "PETG": (3.0, False)}
    assert s["completed"] == {"min": 11.54, "median": pytest.approx(19.27), "p90": pytest.approx(25.454), "max": 27.0}


def test_price_is_the_profile_default_unless_one_is_given():
    assert ledger.price_per_kg() == (30.0, "profile default")
    assert ledger.price_per_kg(22.5) == (22.5, "--price")


def test_default_file_is_under_xdg_data_home(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    assert ledger.default_path() == tmp_path / "shop" / "ledger.jsonl"


def test_show_prints_from_the_file_when_the_printer_is_unreachable(tmp_path, monkeypatch, capsys):
    path = tmp_path / "ledger.jsonl"
    ledger.pull(path, HISTORY, now=50)

    def down(*_, **__):
        raise OSError("no route to host")

    monkeypatch.setattr(ledger.printer, "api", down)
    assert ledger.main(["--file", str(path), "--last", "2"]) == 0
    out, err = capsys.readouterr()
    assert err.count("\n") == 1 and "pull failed" in err and "no route to host" in err
    assert "000004.gcode" in out and "000003.gcode" in out and "000002.gcode" not in out
    assert "profile default" in out
    assert ledger.main(["pull", "--file", str(path)]) == 1


def test_show_pulls_first_and_no_pull_does_not(tmp_path, monkeypatch, capsys):
    path = tmp_path / "ledger.jsonl"
    monkeypatch.setattr(ledger.printer, "api", lambda *_: {"jobs": HISTORY})
    assert ledger.main(["--file", str(path), "--no-pull"]) == 0
    assert not path.exists()
    assert ledger.main(["--file", str(path)]) == 0
    assert [json.loads(line)["job_id"] for line in path.read_text().splitlines()] == ["000001", "000002", "000003", "000004"]


# The tail of projects/k2-nozzle-wiper/out/k2-nozzle-wiper_gauge-spring.gcode, as OrcaSlicer 2.5.2 wrote it.
GCODE = """\
G1 X10 Y10 E1
; filament_cost = 30
; filament_density = 1.1
; filament used [mm] = 2055.35
; filament used [cm3] = 4.94
; filament used [g] = 5.44
; filament cost = 0.16
; total filament used [g] = 5.44
; total filament cost = 0.16
; total layers count = 102
; estimated printing time (normal mode) = 36m 52s
; estimated first layer printing time (normal mode) = 12m 58s
"""


def test_quote_reads_grams_cost_price_and_time_from_orca_gcode():
    q = ledger.gcode_quote(GCODE.splitlines())
    assert q == {"grams": 5.44, "cost": 0.16, "price": 30.0, "time": "36m 52s"}
    line = ledger.format_quote(q)
    assert "5.44 g" in line and "0.16" in line and "30 per kg" in line and "profile price" in line and "36m 52s" in line


def test_quote_leaves_out_what_the_gcode_lacks():
    q = ledger.gcode_quote(["; filament used [g] = 11.61", "G1 X1"])
    assert q == {"grams": 11.61}
    assert "cost" not in ledger.format_quote(q) and "per kg" not in ledger.format_quote(q)
    assert ledger.format_quote(ledger.gcode_quote(["G28", "; filament cost = n/a"])) == ""


def test_quote_sums_per_filament_grams_and_drops_prices_that_differ():
    q = ledger.gcode_quote(["; filament_cost = 30,24", "; filament used [g] = 1.50, 2.25", "; filament cost = 0.05, 0.05"])
    assert q == {"grams": 3.75, "cost": pytest.approx(0.10)}
