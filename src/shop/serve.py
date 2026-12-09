"""One local web server that makes every project's ``out/`` folder a link the user can click.

The desktop app's chat makes ``http://`` links clickable but not ``file://`` ones, and WSL2 hands
``localhost`` through to the Windows browser. So a build's outputs are served at
``http://localhost:<port>/<absolute path>`` by one long-lived server per box, started on first need
(``ensure``) and left running, detached, for every later session and worktree to reuse.

It serves only what sits inside some ``projects/<slug>/out/`` folder, files and folder listings,
and answers only requests addressed to ``localhost`` or ``127.0.0.1``. Nothing else on the disk is
reachable through it, and a page on another site cannot reach it through a rebound DNS name.

    python3 src/shop/serve.py [port]    run the server in the foreground (``ensure`` starts it detached)

Standard library only, so the Stop hook can load it without the project's venv.
"""

from __future__ import annotations

import http.server
import os
import socket
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import quote, urlsplit

PORT = int(os.environ.get("SHOP_VIEW_PORT", "8740"))
HEALTH = "/__shop_view__"
SIGNATURE = b"shop view server\n"
STATE = Path(os.environ.get("SHOP_VIEW_STATE", Path.home() / ".local/state/shop-view"))


def servable(path: Path) -> bool:
    """True for a path inside a ``projects/<slug>/out/`` folder (or that folder itself)."""
    parts = Path(path).resolve().parts
    return any(parts[i] == "projects" and parts[i + 2] == "out" for i in range(len(parts) - 2))


def url(path: Path, port: int = PORT) -> str:
    return f"http://localhost:{port}{quote(Path(path).resolve().as_posix())}"


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory="/", **kw)

    def log_message(self, fmt, *args):  # a quiet server: the log holds only what went wrong
        pass

    def _host_ok(self) -> bool:
        host = (self.headers.get("Host") or "").rsplit(":", 1)[0]
        return host in ("localhost", "127.0.0.1")

    def send_head(self):
        if not self._host_ok():
            self.send_error(403, "localhost only")
            return None
        path = urlsplit(self.path).path
        if path == HEALTH:
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(SIGNATURE)))
            self.end_headers()
            return _Bytes(SIGNATURE)
        if not servable(Path(self.translate_path(self.path))):  # the file that would be sent, links followed
            self.send_error(404, "only projects/<slug>/out/ is served")
            return None
        return super().send_head()


class _Bytes:
    def __init__(self, b: bytes):
        self.b = b

    def read(self, *_):
        b, self.b = self.b, b""
        return b

    def close(self):
        pass


def make_server(port: int = PORT) -> http.server.ThreadingHTTPServer:
    return http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler)


def running(port: int = PORT) -> bool | None:
    """True: ours is answering. False: nothing is listening. None: something else holds the port."""
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}{HEALTH}", timeout=2) as r:
            return r.read() == SIGNATURE or None
    except urllib.error.HTTPError:
        return None
    except OSError:
        with socket.socket() as s:
            s.settimeout(1)
            return None if s.connect_ex(("127.0.0.1", port)) == 0 else False


def ensure(port: int = PORT) -> None:
    """Make sure our server is answering on port, starting it detached if not. Raises RuntimeError."""
    state = running(port)
    if state:
        return
    if state is None:
        raise RuntimeError(f"port {port} is held by something other than the shop view server (set SHOP_VIEW_PORT)")
    STATE.mkdir(parents=True, exist_ok=True)
    with open(STATE / "server.log", "ab") as log:  # run as a plain script: stdlib only, so any python3 will do
        p = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), str(port)], cwd="/",
                             stdin=subprocess.DEVNULL, stdout=log, stderr=log, start_new_session=True)
    (STATE / "server.pid").write_text(f"{p.pid}\n")
    for _ in range(50):  # up to 5 s
        if running(port):
            return
        if p.poll() is not None:
            break
        try:
            p.wait(timeout=0.1)
        except subprocess.TimeoutExpired:
            pass
    if not running(port):  # a racing session may have won the port with its own copy; that is ours too
        raise RuntimeError(f"the shop view server did not start on port {port}; see {STATE / 'server.log'}")


def main(argv: list[str]) -> int:
    port = int(argv[0]) if argv else PORT
    with make_server(port) as srv:
        srv.serve_forever()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
