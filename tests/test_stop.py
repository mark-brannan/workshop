"""shop stop: sends the emergency stop, and passes only when the printer confirms shutdown."""

import pytest

from shop import stop


def wire(monkeypatch, states, api_raises=None):
    sent, seq = [], iter(states)

    def api(path, body=None, timeout=None):
        sent.append(path)
        if api_raises:
            raise api_raises

    monkeypatch.setattr(stop, "api", api)
    monkeypatch.setattr(stop, "fetch", lambda objs: {"webhooks": {"state": next(seq)}})
    monkeypatch.setattr(stop.time, "sleep", lambda s: None)
    return sent


def test_sends_the_emergency_stop_and_confirms(monkeypatch, capsys):
    sent = wire(monkeypatch, ["ready", "shutdown"])
    assert stop.main([]) == 0
    assert sent == ["/printer/emergency_stop"] and "shut down" in capsys.readouterr().out


def test_a_failed_request_still_checks_the_printer(monkeypatch):
    wire(monkeypatch, ["shutdown"], api_raises=TimeoutError("late"))
    assert stop.main([]) == 0


def test_a_printer_still_ready_is_a_failure_that_names_the_power_switch(monkeypatch, capsys):
    wire(monkeypatch, ["ready"] * 5)
    assert stop.main([]) == 1
    assert stop.POWER_OFF in capsys.readouterr().out


@pytest.mark.parametrize("argv", [["--help"], ["now"]])
def test_any_argument_sends_nothing(monkeypatch, argv):
    sent = wire(monkeypatch, [])
    assert stop.main(argv) == 2 and sent == []
