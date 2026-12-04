"""The shop's cords: shop stop stops printers and watchers; shop printer stop stops printers only."""

import subprocess

from shop import stop


def wire(monkeypatch, states, api_raises=None, pids="4242\n4243\n"):
    sent, killed, seq = [], [], iter(states)

    def api(path, body=None, timeout=None):
        sent.append(path)
        if api_raises:
            raise api_raises

    monkeypatch.setattr(stop, "api", api)
    monkeypatch.setattr(stop, "fetch", lambda objs: {"webhooks": {"state": next(seq)}})
    monkeypatch.setattr(stop.time, "sleep", lambda s: None)
    monkeypatch.setattr(stop.subprocess, "run", lambda cmd, **kw: subprocess.CompletedProcess(cmd, 0, pids, ""))
    monkeypatch.setattr(stop.os, "kill", lambda pid, sig: killed.append(pid))
    monkeypatch.setitem(stop.PRINTERS, "k2", stop.stop_k2)
    return sent, killed


def test_shop_stop_stops_the_printer_then_the_watchers(monkeypatch, capsys):
    sent, killed = wire(monkeypatch, ["ready", "shutdown"])
    assert stop.main([]) == 0
    assert sent == ["/printer/emergency_stop"] and killed == [4242, 4243]
    assert "shut down" in capsys.readouterr().out


def test_shop_stop_never_ends_itself(monkeypatch):
    _, killed = wire(monkeypatch, ["shutdown"], pids=f"{stop.os.getpid()}\n77\n")
    assert stop.main([]) == 0 and killed == [77]


def test_printer_stop_leaves_the_watchers_alone(monkeypatch):
    sent, killed = wire(monkeypatch, ["shutdown"])
    assert stop.printer_main(["k2"]) == 0
    assert sent == ["/printer/emergency_stop"] and killed == []


def test_printer_stop_with_no_name_stops_every_printer(monkeypatch):
    wire(monkeypatch, [])
    pulled = []
    monkeypatch.setitem(stop.PRINTERS, "k2", lambda: pulled.append("k2") or True)
    monkeypatch.setitem(stop.PRINTERS, "second", lambda: pulled.append("second") or True)
    assert stop.printer_main([]) == 0 and pulled == ["k2", "second"]
    pulled.clear()
    assert stop.printer_main(["second"]) == 0 and pulled == ["second"]


def test_a_name_no_printer_has_still_stops_every_printer(monkeypatch, capsys):
    sent, _ = wire(monkeypatch, ["shutdown"])
    assert stop.printer_main(["k3"]) == 0
    assert sent == ["/printer/emergency_stop"] and "stopping every printer" in capsys.readouterr().out


def test_a_failed_request_still_checks_the_printer(monkeypatch):
    wire(monkeypatch, ["shutdown"], api_raises=TimeoutError("late"))
    assert stop.main([]) == 0


def test_a_printer_still_ready_fails_names_the_power_switch_and_still_ends_watchers(monkeypatch, capsys):
    _, killed = wire(monkeypatch, ["ready"] * 5)
    assert stop.main([]) == 1
    assert stop.POWER_OFF in capsys.readouterr().out and killed == [4242, 4243]


def test_help_sends_nothing(monkeypatch):
    sent, killed = wire(monkeypatch, [])
    assert stop.main(["--help"]) == 2 and sent == [] and killed == []
