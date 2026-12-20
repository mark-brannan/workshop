"""The shop's cords: watchers end first, every path to the printer is tried, and only the printer's own word confirms."""

import subprocess
import sys
from pathlib import Path

import pytest

from shop import stop

ROOT = Path(__file__).resolve().parents[1]


def boom():
    raise OSError("refused")


@pytest.fixture
def rig(monkeypatch, tmp_path):
    """A fake K2: which paths take the stop, what state it reports, and a log of what happened in order."""
    log = []

    def wire(paths=(("moonraker direct", True),), states=("shutdown",)):
        seq = iter(states)

        def path(name, ok):
            return name, (lambda: log.append(name)) if ok else boom

        monkeypatch.setattr(stop, "k2_paths", lambda: iter([path(n, ok) for n, ok in paths]))
        monkeypatch.setattr(stop, "k2_state", lambda **kw: next(seq, states[-1] if states else None))
        monkeypatch.setitem(stop.PRINTERS, "k2", stop.stop_k2)
        return log

    monkeypatch.setattr(stop.time, "sleep", lambda s: None)
    monkeypatch.setattr(stop.subprocess, "run", lambda cmd, **kw: log.append("watchers") or subprocess.CompletedProcess(cmd, 0, "", ""))
    monkeypatch.setattr(stop, "MARK", tmp_path / "state" / "stopped")
    return wire


def test_shop_stop_ends_the_watchers_before_it_stops_the_printer(rig):
    log = rig()
    assert stop.main([]) == 0 and log == ["watchers", "moonraker direct"]


def test_printer_stop_ends_the_watchers_too(rig):
    log = rig()
    assert stop.printer_main(["k2"]) == 0 and log == ["watchers", "moonraker direct"]


def test_each_path_is_tried_twice_then_the_next_takes_it(rig, capsys):
    log = rig(paths=(("moonraker direct", False), ("web proxy", False), ("ssh", True)))
    assert stop.main([]) == 0 and log == ["watchers", "ssh"]
    assert capsys.readouterr().err.count("failed") == 4


def test_sent_but_the_printer_does_not_say_shutdown_is_not_a_pass(rig, capsys):
    rig(states=("ready",))
    assert stop.main([]) == 2
    out = capsys.readouterr().out
    assert "NOT CONFIRMED" in out and stop.POWER_OFF in out


def test_no_path_reaching_the_printer_fails_and_names_the_power_switch(rig, capsys):
    rig(paths=(("moonraker direct", False), ("ssh", False)), states=(None,))
    assert stop.main([]) == 1
    out = capsys.readouterr().out
    assert "NOT STOPPED" in out and stop.POWER_OFF in out


def test_no_name_stops_every_printer_and_a_name_stops_one(rig, monkeypatch):
    rig()
    done = []
    monkeypatch.setitem(stop.PRINTERS, "k2", lambda: done.append("k2") or stop.DOWN)
    monkeypatch.setitem(stop.PRINTERS, "second", lambda: done.append("second") or stop.DOWN)
    assert stop.printer_main([]) == 0 and done == ["k2", "second"]
    done.clear()
    assert stop.printer_main(["second"]) == 0 and done == ["second"]


def test_a_name_no_printer_has_still_stops_every_printer(rig, capsys):
    log = rig()
    assert stop.printer_main(["k3"]) == 0 and "moonraker direct" in log
    assert "stopping every printer" in capsys.readouterr().out


def test_one_printer_unreached_fails_the_whole_pull(rig, monkeypatch):
    rig()
    monkeypatch.setitem(stop.PRINTERS, "second", lambda: stop.UNREACHED)
    assert stop.main([]) == 1


def test_a_pull_leaves_a_mark_until_reset(rig):
    rig()
    assert stop.pulled() is None
    stop.main([])
    assert "shop" in stop.pulled()
    assert stop.main(["reset"]) == 0 and stop.pulled() is None


def test_status_and_help_stop_nothing(rig):
    log = rig()
    assert stop.main(["status"]) == 0 and stop.main(["--help"]) == 64
    assert log == [] and stop.pulled() is None


def test_redirects_are_refused_so_the_key_goes_nowhere_else():
    assert stop.NoRedirect().redirect_request(None, None, 302, "Found", {}, "http://elsewhere/") is None


def test_runs_as_a_plain_file_with_no_virtualenv():
    r = subprocess.run([sys.executable, "-S", str(ROOT / "src/shop/stop.py"), "--help"], capture_output=True, text=True, timeout=30)
    assert r.returncode == 64 and "shop stop" in r.stdout


def test_the_last_line_is_the_whole_result(rig, monkeypatch, capsys):
    rig()
    stop.main([])
    assert capsys.readouterr().out.strip().splitlines()[-1].startswith("stop  STOPPED, all confirmed: k2 down")
    monkeypatch.setitem(stop.PRINTERS, "second", lambda: stop.UNREACHED)
    stop.main([])
    last = capsys.readouterr().out.strip().splitlines()[-1]
    assert last.startswith("stop  NOT ALL STOPPED") and "second unreached" in last


def test_shop_watch_refuses_to_start_while_the_mark_stands(rig, monkeypatch, tmp_path, capsys):
    from shop import printwatch as pw

    monkeypatch.setattr(pw, "ANDON", tmp_path / "no-andon")
    rig()
    assert pw.andon_pulled("start") is False
    stop.main([])
    assert pw.andon_pulled("start") is True and "shop stop reset" in capsys.readouterr().out
    stop.main(["reset"])
    assert pw.andon_pulled("start") is False


# --- pause: against a mock Moonraker on this machine's loopback, never the printer ---

import json  # noqa: E402
import time  # noqa: E402
import shutil  # noqa: E402
import socket  # noqa: E402
import threading  # noqa: E402
from http.server import BaseHTTPRequestHandler, HTTPServer  # noqa: E402


REAL_SLEEP, REAL_MONOTONIC = time.sleep, time.monotonic


class Moonraker(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def reply(self, code, body):
        data = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self.server.log.append(("GET", self.path))
        self.reply(200, {"result": {"status": {"print_stats": {"state": self.server.state}, "webhooks": {"state": "ready"}}}})

    def do_POST(self):
        self.server.log.append(("POST", self.path))
        if self.server.refuse:
            return self.reply(400, {"error": {"message": "Must be printing"}})
        if self.server.obeys:
            self.server.state = "paused"
        if self.server.stall:
            REAL_SLEEP(self.server.stall)  # the pause macro runs before Moonraker replies
        self.reply(200, {"result": "ok"})


@pytest.fixture
def moon(monkeypatch):
    srv = HTTPServer(("127.0.0.1", 0), Moonraker)
    srv.state, srv.refuse, srv.obeys, srv.stall, srv.log = "printing", False, True, 0, []
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_port}"
    monkeypatch.setattr(stop, "K2_DIRECT", base)
    monkeypatch.setattr(stop, "K2_PROXY", "http://127.0.0.1:1")  # no key, so never tried; and never the real proxy
    monkeypatch.setattr(stop, "k2_key", lambda: None)
    skew = [0.0]  # a sleep costs no real time but moves the clock, so a poll loop ends at its deadline at once
    monkeypatch.setattr(stop.time, "sleep", lambda s: skew.__setitem__(0, skew[0] + s))
    monkeypatch.setattr(stop.time, "monotonic", lambda: REAL_MONOTONIC() + skew[0])
    srv.watchers_ended = []
    monkeypatch.setattr(stop, "end_watchers", lambda: srv.watchers_ended.append(1) or True)  # never pkill on a test
    assert stop.K2_DIRECT.startswith("http://127.0.0.1:") and stop.K2_HOST not in stop.K2_DIRECT  # never the real printer
    yield srv
    srv.shutdown()
    srv.server_close()


def posts(srv):
    return [p for m, p in srv.log if m == "POST"]


def test_pause_sends_the_pause_and_exits_0_once_the_printer_says_paused(moon, capsys):
    assert stop.main(["pause"]) == 0
    assert posts(moon) == ["/printer/print/pause"] and moon.state == "paused"
    assert capsys.readouterr().out.strip().splitlines()[-1].startswith("pause k2 paused")


def test_pause_of_a_paused_print_sends_nothing_and_exits_0(moon, capsys):
    moon.state = "paused"
    assert stop.main(["pause"]) == 0 and posts(moon) == []
    assert "already paused" in capsys.readouterr().out


def test_pause_with_nothing_printing_sends_nothing_and_says_so(moon, capsys):
    moon.state = "standby"
    assert stop.main(["pause"]) == 1 and posts(moon) == []
    assert "nothing printing" in capsys.readouterr().out


def test_pause_that_never_reaches_paused_exits_non_zero_and_says_so(moon, capsys):
    moon.obeys = False
    assert stop.main(["pause"]) == 1 and posts(moon)
    assert "NOT PAUSED" in capsys.readouterr().out.strip().splitlines()[-1]


def test_pause_the_printer_refuses_exits_non_zero_and_says_so(moon, capsys):
    moon.refuse = True
    assert stop.main(["pause"]) == 1
    assert "refused" in capsys.readouterr().out


def test_pause_of_an_unreachable_printer_exits_non_zero_and_says_so(moon, monkeypatch, capsys):
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    dead = f"http://127.0.0.1:{s.getsockname()[1]}"
    s.close()
    monkeypatch.setattr(stop, "K2_DIRECT", dead)
    assert stop.main(["pause"]) == 1
    assert "does not answer" in capsys.readouterr().out and moon.log == []


def test_pause_leaves_no_pulled_mark(moon, monkeypatch, tmp_path):
    monkeypatch.setattr(stop, "MARK", tmp_path / "stopped")
    stop.main(["pause"])
    assert stop.pulled() is None


# --- the cord: a plain python3 call, with uv absent from PATH ---


@pytest.fixture
def cord_path(tmp_path):
    """A PATH holding only sh's own tools and a recording python3 stand-in: no uv, and nothing reaches a printer."""
    bin = tmp_path / "bin"
    bin.mkdir()
    for tool in ("readlink", "dirname", "head"):
        (bin / tool).symlink_to(shutil.which(tool))
    py = bin / "python3"
    py.write_text(f'#!/bin/sh\necho "$@" >> {tmp_path}/calls\n[ "$2" = status ] && echo "k2  ready"\nexit 0\n')
    py.chmod(0o755)
    assert shutil.which("uv", path=str(bin)) is None
    return bin, tmp_path / "calls"


@pytest.mark.parametrize("verb,args", [("pause", "src/shop/stop.py pause"), ("stop", "src/shop/stop.py"), ("status", "src/shop/stop.py status")])
def test_the_cord_calls_stop_py_with_python3_and_needs_no_uv(cord_path, verb, args):
    bin, calls = cord_path
    r = subprocess.run(["/bin/sh", str(ROOT / "scripts/workshop-andon"), verb], env={"PATH": str(bin)}, capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, r.stderr
    assert calls.read_text().strip() == args


def test_the_cord_refuses_an_unknown_verb_with_64(cord_path):
    bin, calls = cord_path
    r = subprocess.run(["/bin/sh", str(ROOT / "scripts/workshop-andon"), "resume"], env={"PATH": str(bin)}, capture_output=True, text=True, timeout=30)
    assert r.returncode == 64 and not calls.exists()


def test_pause_that_outlasts_the_timeout_is_not_resent_and_still_exits_0(moon, monkeypatch, capsys):
    moon.stall = 1.0
    monkeypatch.setattr(stop, "PAUSE_TIMEOUT", 0.2)
    assert stop.main(["pause"]) == 0
    assert posts(moon) == ["/printer/print/pause"]
    assert capsys.readouterr().out.strip().splitlines()[-1].startswith("pause k2 paused")


def test_pause_ends_the_watchers_once_after_the_printer_says_paused(moon, monkeypatch, capsys):
    seen = []
    monkeypatch.setattr(stop, "end_watchers", lambda: seen.append(moon.state) or True)
    assert stop.main(["pause"]) == 0 and seen == ["paused"]
    last = capsys.readouterr().out.strip().splitlines()[-1]
    assert last == "pause k2 paused; shop watch ended, start it again after resuming"  # andon shows only the last line


def test_pause_that_fails_leaves_the_watchers_running(moon, monkeypatch, capsys):
    moon.refuse = True
    assert stop.main(["pause"]) == 1
    moon.refuse, moon.obeys = False, False
    assert stop.main(["pause"]) == 1
    out = capsys.readouterr().out
    assert "may still be running" in out and "start it again" not in out and "after 10 s" in out and "took the pause" in out
    # unreachable after the first state read: the state answers once, then the printer is gone
    answers = iter(["printing"])
    monkeypatch.setattr(stop, "k2_print_state", lambda until=None, routes=None: next(answers, None))
    dead = "http://127.0.0.1:1"
    monkeypatch.setattr(stop, "K2_DIRECT", dead)
    assert stop.main(["pause"]) == 1
    assert moon.watchers_ended == []


def test_pause_with_nothing_to_pause_leaves_the_watchers_alone(moon):
    moon.state = "paused"
    stop.main(["pause"])
    moon.state = "standby"
    stop.main(["pause"])
    assert moon.watchers_ended == []


def test_a_pause_that_never_reached_the_printer_goes_on_to_the_proxy(moon, monkeypatch, capsys):
    proxy = HTTPServer(("127.0.0.1", 0), Moonraker)
    proxy.state, proxy.refuse, proxy.obeys, proxy.stall, proxy.log = "printing", False, True, 0, []
    threading.Thread(target=proxy.serve_forever, daemon=True).start()
    monkeypatch.setattr(stop, "K2_PROXY", f"http://127.0.0.1:{proxy.server_port}")
    monkeypatch.setattr(stop, "k2_key", lambda: "test-key")
    real = stop.http

    def http(base, path, post=False, key=None, timeout=None):
        if post and base == stop.K2_DIRECT:
            raise stop.urllib.error.URLError(TimeoutError("connect timed out"))  # never reached the printer
        out = real(base, path, post=post, key=key, timeout=timeout)
        if post:
            moon.state = "paused"  # the printer, which the direct mock speaks for, took the pause the proxy carried
        return out

    monkeypatch.setattr(stop, "http", http)
    assert stop.main(["pause"]) == 0
    assert posts(proxy) == ["/printer/print/pause"] and posts(moon) == []
    err = capsys.readouterr().err
    assert err.count("failed") == 1 and stop.K2_PROXY not in err  # the proxy's success leaves no failure for it
    proxy.shutdown()
    proxy.server_close()


def test_pause_never_runs_past_its_one_deadline(moon, monkeypatch, capsys):
    """A printer that answers every call with a timeout: the verb ends inside its budget, whatever the retries."""
    clock = [1000.0]
    monkeypatch.setattr(stop.time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(stop.time, "sleep", lambda s: clock.__setitem__(0, clock[0] + s))
    calls = []

    def http(base, path, post=False, key=None, timeout=None):
        calls.append(timeout)
        clock[0] += timeout or stop.PAUSE_TIMEOUT  # each call burns its whole timeout
        if "print_stats" in path and len(calls) == 1:
            return {"status": {"print_stats": {"state": "printing"}}}
        raise TimeoutError("timed out")

    monkeypatch.setattr(stop, "http", http)
    monkeypatch.setattr(stop, "k2_key", lambda: "test-key")
    began = clock[0]
    assert stop.main(["pause"]) == 1
    assert clock[0] - began <= stop.PAUSE_BUDGET + 0.001 < 45
    assert max(c for c in calls if c) <= stop.PAUSE_TIMEOUT
    assert moon.watchers_ended == []
    assert "NOT CONFIRMED" in capsys.readouterr().out.strip().splitlines()[-1]


def test_status_gives_a_hung_printer_only_its_short_budget(monkeypatch, capsys):
    clock = [0.0]
    monkeypatch.setattr(stop.time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(stop.time, "sleep", lambda s: clock.__setitem__(0, clock[0] + s))
    monkeypatch.setattr(stop, "k2_key", lambda: "test-key")

    def http(base, path, post=False, key=None, timeout=None):
        clock[0] += timeout or stop.PAUSE_TIMEOUT
        raise TimeoutError("timed out")

    monkeypatch.setattr(stop, "http", http)
    assert stop.main(["status"]) == 0
    assert clock[0] <= stop.STATUS_BUDGET + 0.001 and "no answer" in capsys.readouterr().out


def test_pause_then_status_against_a_printer_that_never_answers_fit_the_hard_stop_window(monkeypatch, capsys):
    """What andon waits on before a hard stop: the pause, then the status. Together under 13 s, on a fake clock."""
    clock = [0.0]
    monkeypatch.setattr(stop.time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(stop.time, "sleep", lambda s: clock.__setitem__(0, clock[0] + s))
    monkeypatch.setattr(stop, "k2_key", lambda: "test-key")

    def http(base, path, post=False, key=None, timeout=None):
        clock[0] += timeout or stop.TIMEOUT
        raise TimeoutError("timed out")

    monkeypatch.setattr(stop, "http", http)
    assert stop.main(["pause"]) == 1 and stop.main(["status"]) == 0
    assert clock[0] <= stop.PAUSE_BUDGET + stop.STATUS_BUDGET + 0.001 <= 13.001
    assert (stop.PAUSE_BUDGET, stop.STATUS_BUDGET) == (10, 3)


def test_a_pause_taken_but_unconfirmed_and_one_that_never_answered_are_told_apart(moon, monkeypatch, capsys):
    moon.obeys = False
    assert stop.main(["pause"]) == 1
    taken = capsys.readouterr().out.strip().splitlines()[-1]
    assert "took the pause but still says printing" in taken and "after 10 s" in taken
    answers = iter(["printing"])
    monkeypatch.setattr(stop, "k2_print_state", lambda until=None, routes=None: next(answers, None))
    assert stop.main(["pause"]) == 1
    silent = capsys.readouterr().out.strip().splitlines()[-1]
    assert "NOT CONFIRMED" in silent and "stopped answering" in silent and "NOT PAUSED" not in silent and silent != taken
    assert moon.watchers_ended == []


@pytest.fixture
def hung_direct(moon, monkeypatch):
    """The direct route hangs on every call, reads and sends; the proxy is a second mock that works. Fake clock."""
    proxy = HTTPServer(("127.0.0.1", 0), Moonraker)
    proxy.state, proxy.refuse, proxy.obeys, proxy.stall, proxy.log = "printing", False, True, 0, []
    threading.Thread(target=proxy.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{proxy.server_port}"
    monkeypatch.setattr(stop, "K2_PROXY", base)
    monkeypatch.setattr(stop, "k2_key", lambda: "test-key")
    real, clock = stop.http, [0.0]
    asked = []
    monkeypatch.setattr(stop.time, "monotonic", lambda: REAL_MONOTONIC() + clock[0])
    monkeypatch.setattr(stop.time, "sleep", lambda s: clock.__setitem__(0, clock[0] + s))

    def http(b, path, post=False, key=None, timeout=None):
        asked.append(b)
        if b == stop.K2_DIRECT:
            clock[0] += timeout  # the direct route burns its whole timeout
            raise stop.urllib.error.URLError(TimeoutError("timed out"))
        return real(b, path, post=post, key=key, timeout=timeout)

    monkeypatch.setattr(stop, "http", http)
    yield proxy, asked, clock
    proxy.shutdown()
    proxy.server_close()


def test_a_hung_direct_route_still_lets_pause_confirm_by_the_proxy(hung_direct, capsys):
    proxy, asked, clock = hung_direct
    assert stop.main(["pause"]) == 0
    assert posts(proxy) == ["/printer/print/pause"] and proxy.state == "paused"
    assert asked.count(stop.K2_DIRECT) <= 2 and clock[0] <= 2 * stop.PAUSE_TIMEOUT + 0.001  # hung once or twice, not once per call


def test_a_hung_direct_route_still_lets_status_answer_by_the_proxy(hung_direct, capsys):
    proxy, asked, clock = hung_direct
    assert stop.main(["status"]) == 0
    assert capsys.readouterr().out.splitlines()[0] == "k2  ready"


def test_a_reply_that_trickles_in_is_cut_off_at_the_request_limit(monkeypatch):
    """A socket timeout bounds each wait, not the request: a reply dribbled out byte by byte must still end in time."""
    from http.server import ThreadingHTTPServer

    class Dribble(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_GET(self):
            self.send_response(200)
            self.send_header("Content-Length", "1000")
            self.end_headers()
            try:
                for _ in range(100):
                    self.wfile.write(b" ")
                    self.wfile.flush()
                    REAL_SLEEP(0.05)
            except OSError:
                pass

    srv = ThreadingHTTPServer(("127.0.0.1", 0), Dribble)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_port}"
    assert base.startswith("http://127.0.0.1:")
    began = REAL_MONOTONIC()
    with pytest.raises(TimeoutError):
        stop.http_within(base, "/x", timeout=0.3)
    assert REAL_MONOTONIC() - began < 0.3 + stop.GRACE + 0.3
    srv.shutdown()
    srv.server_close()


def test_connections_refused_at_first_then_answered_still_end_in_a_pause(moon, monkeypatch, capsys):
    real, start = stop.http, stop.time.monotonic()

    def http(base, path, post=False, key=None, timeout=None):
        if stop.time.monotonic() - start < 0.4:  # a brief spell of refused connections, which fail at once
            raise stop.urllib.error.URLError(ConnectionRefusedError("refused"))
        return real(base, path, post=post, key=key, timeout=timeout)

    monkeypatch.setattr(stop, "http", http)
    assert stop.main(["pause"]) == 0
    assert posts(moon) == ["/printer/print/pause"]
    assert capsys.readouterr().out.strip().splitlines()[-1].startswith("pause k2 paused")
