import pytest

from shop import vent


@pytest.fixture
def calls(monkeypatch):
    sent = []
    monkeypatch.setattr(vent, "ha", lambda path, body=None: sent.append((path, body)) or {"state": "on"})
    return sent


def test_high_temp_job_keeps_the_fan_off_while_printing(calls):
    vent.at_start("ASA-CF")
    assert calls == [("services/switch/turn_off", {"entity_id": vent.ENTITY})]


def test_petg_job_runs_the_fan_while_printing(calls):
    vent.at_start("PETG")
    assert calls == [("services/switch/turn_on", {"entity_id": vent.ENTITY})]


def test_no_purge_while_the_heat_hold_runs(calls, capsys):
    vent.at_end("ABS", hold=True)
    assert calls == []
    assert "shop vent purge" in capsys.readouterr().out


def test_high_temp_job_without_a_hold_purges(calls):
    vent.at_end("ASA", hold=False)
    assert calls == [("services/script/workshop_vent_purge", {"minutes": vent.PURGE_MIN})]


def test_pla_job_purges_at_the_end(calls):
    vent.at_end("PLA", hold=False)
    assert calls == [("services/script/workshop_vent_purge", {"minutes": vent.PURGE_MIN})]


def test_unreachable_home_assistant_warns_and_never_raises(monkeypatch, capsys):
    def down(path, body=None):
        raise OSError("no route to host")

    monkeypatch.setattr(vent, "ha", down)
    vent.at_start("PETG")
    vent.at_end("PETG", hold=False)
    out = capsys.readouterr().out
    assert out.count("vent WARN") == 2


def test_cli_purge_minutes(calls):
    assert vent.main(["purge", "--min", "3"]) == 0
    assert calls[-1] == ("services/script/workshop_vent_purge", {"minutes": 3.0})


def test_redirects_are_refused():
    assert vent.NoRedirect().redirect_request() is None


def test_a_job_with_no_material_leaves_the_fan_alone(calls, capsys):
    vent.at_start(None)
    assert calls == [] and "vent WARN" in capsys.readouterr().out
