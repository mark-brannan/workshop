"""The K2 Plus andon cord (scripts/andon-k2-plus) against a fake Moonraker.

What matters: stop exits 0 only when the printer itself says shutdown; a dropped call is retried, then the next path
taken; no path exits 1 and says the power switch; an unconfirmed stop exits 2; an override URL that is not this box
is ignored, so the API key never leaves for it.
"""

import http.server
import json
import os
import socket
import subprocess
import sys
import threading
from pathlib import Path

import pytest

CORD = Path(__file__).resolve().parents[1] / "scripts/andon-k2-plus"


class Fake(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def reply(self):
        srv = self.server
        srv.calls.append((self.command, self.path, self.headers.get("X-Api-Key")))
        if srv.need_key and self.headers.get("X-Api-Key") != "k":
            self.send_response(401); self.end_headers(); return
        if srv.drop > 0:
            srv.drop -= 1
            self.send_response(503); self.end_headers(); return
        if self.path == "/printer/emergency_stop" and srv.obeys:
            srv.state = "shutdown"
        body = {"result": {"status": {"webhooks": {"state": srv.state, "state_message": "msg"}}}}
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
        self.wfile.write(json.dumps(body).encode())

    do_GET = do_POST = reply


def fake(need_key=False, drop=0, obeys=True):
    s = http.server.HTTPServer(("127.0.0.1", 0), Fake)
    s.calls, s.need_key, s.drop, s.obeys, s.state = [], need_key, drop, obeys, "ready"
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s, f"http://127.0.0.1:{s.server_address[1]}"


@pytest.fixture
def dead():
    sock = socket.socket(); sock.bind(("127.0.0.1", 0)); port = sock.getsockname()[1]; sock.close()
    return f"http://127.0.0.1:{port}"


def cord(tmp_path, dead, direct=None, proxy=None, verb="stop"):
    (tmp_path / "key").write_text("K2PLUS_API_KEY=k\n")
    env = dict(os.environ, ANDON_K2_SSH="", ANDON_K2_KEYFILE=str(tmp_path / "key"),
               ANDON_K2_DIRECT=direct or dead, ANDON_K2_PROXY=proxy or dead)
    return subprocess.run([sys.executable, str(CORD), verb], env=env, capture_output=True, text=True)


def test_stop_confirmed_by_the_printer(tmp_path, dead):
    s, url = fake()
    r = cord(tmp_path, dead, direct=url)
    assert r.returncode == 0, r.stdout + r.stderr
    assert ("POST", "/printer/emergency_stop", None) in s.calls


def test_a_dropped_call_is_retried(tmp_path, dead):
    _, url = fake(drop=1)
    r = cord(tmp_path, dead, direct=url)
    assert r.returncode == 0 and "try 1 failed" in r.stderr


def test_falls_to_the_proxy_with_the_key(tmp_path, dead):
    _, url = fake(need_key=True)
    r = cord(tmp_path, dead, proxy=url)
    assert r.returncode == 0 and "web proxy" in r.stdout


def test_no_path_says_the_power_switch(tmp_path, dead):
    r = cord(tmp_path, dead)
    assert r.returncode == 1 and "Power switch" in r.stdout


def test_unconfirmed(tmp_path, dead):
    _, url = fake(obeys=False)
    assert cord(tmp_path, dead, direct=url).returncode == 2


def test_a_foreign_override_is_ignored(tmp_path, dead, monkeypatch):
    import importlib.machinery
    import importlib.util

    loader = importlib.machinery.SourceFileLoader("andon_k2", str(CORD))
    m = importlib.util.module_from_spec(importlib.util.spec_from_loader("andon_k2", loader))
    loader.exec_module(m)
    for url in ["http://127.0.0.1:80@evil.com/", "http://evil.com#@127.0.0.1:1", "http://u:p@127.0.0.1:1"]:
        assert not m.is_local(url), url
    assert m.is_local("http://127.0.0.1:5000")
