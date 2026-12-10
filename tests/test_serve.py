"""The local view server: an index and the checkout's files, to localhost only; one server, reused."""

import http.client
import os
import signal
import socket
import threading

import pytest

from shop import serve, view, viewer


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture
def tree(tmp_path):
    out = tmp_path / "projects" / "wiper" / "out"
    out.mkdir(parents=True)
    (out / "wiper_3d.html").write_text("<html>view</html>")
    (tmp_path / "secret.txt").write_text("key")
    (out / "escape").symlink_to(tmp_path / "secret.txt")
    return tmp_path


@pytest.fixture
def server():
    srv = serve.make_server(_free_port())
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield srv.server_address[1]
    srv.shutdown()
    srv.server_close()


def _get(port, path, host="localhost"):
    c = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    c.request("GET", path, headers={"Host": f"{host}:{port}"})
    r = c.getresponse()
    return r.status, r.read()


def test_servable_is_inside_an_out_folder_only(tree):
    assert serve.servable(tree / "projects/wiper/out/wiper_3d.html")
    assert serve.servable(tree / "projects/wiper/out")
    assert not serve.servable(tree / "secret.txt")
    assert not serve.servable(tree / "projects/wiper/model.scad")
    assert not serve.servable(tree / "projects/wiper/out/escape")   # a link out of out/ is judged by its target


def test_serves_out_files_and_nothing_else(tree, server):
    page = tree / "projects/wiper/out/wiper_3d.html"
    assert _get(server, serve.url(page, server).split(str(server), 1)[1]) == (200, b"<html>view</html>")
    assert _get(server, str(tree / "secret.txt"))[0] == 404
    assert _get(server, str(tree / "projects/wiper/out/escape"))[0] == 404
    assert _get(server, str(tree / "projects/wiper/out/../../../secret.txt"))[0] == 404
    assert _get(server, "/etc/passwd")[0] == 404


def test_a_checkout_is_browsable_but_not_its_dot_files(tree, server):
    (tree / "src/shop").mkdir(parents=True)
    (tree / "projects/wiper/model.scad").write_text("cube();")
    (tree / ".env").write_text("key")
    status, body = _get(server, f"{tree}/")
    assert status == 200
    assert f'href="{tree}/projects/wiper/out/wiper_3d.html"'.encode() in body
    assert _get(server, f"{tree}/projects/")[0] == 200
    assert _get(server, f"{tree}/projects/wiper/model.scad") == (200, b"cube();")
    assert _get(server, f"{tree}/.env")[0] == 404
    assert _get(server, "/etc/passwd")[0] == 404


def test_root_is_the_index(server):
    status, body = _get(server, "/")
    assert status == 200 and b"<table>" in body


def test_answers_localhost_only(tree, server):
    page = str(tree / "projects/wiper/out/wiper_3d.html")
    assert _get(server, page, host="127.0.0.1")[0] == 200
    assert _get(server, page, host="evil.example")[0] == 403      # a rebound DNS name gets nothing


def test_url_is_a_clickable_http_link(tree):
    assert serve.url(tree / "projects/wiper/out/a b.html", 8740) == \
        f"http://localhost:8740{tree}/projects/wiper/out/a%20b.html"


def test_ensure_starts_one_detached_server_and_reuses_it(tree, tmp_path, monkeypatch):
    monkeypatch.setattr(serve, "STATE", tmp_path / "state")
    port = _free_port()
    assert serve.running(port) is False
    serve.ensure(port)
    pid = int((tmp_path / "state/server.pid").read_text())
    try:
        assert serve.running(port) is True
        serve.ensure(port)                                          # reused, not a second one
        assert int((tmp_path / "state/server.pid").read_text()) == pid
        assert _get(port, str(tree / "projects/wiper/out/wiper_3d.html"))[0] == 200
    finally:
        os.kill(pid, signal.SIGTERM)


def test_ensure_refuses_a_port_someone_else_holds(server, monkeypatch):
    monkeypatch.setattr(serve, "running", lambda port: None)
    with pytest.raises(RuntimeError, match="something other"):
        serve.ensure(server)


def test_browser_url_gives_the_served_link_for_out_files(tree, monkeypatch):
    monkeypatch.setattr(serve, "ensure", lambda port=serve.PORT: None)
    page = tree / "projects/wiper/out/wiper_3d.html"
    assert viewer.browser_url(page) == serve.url(page)


def test_browser_url_falls_back_to_the_file_form_when_the_server_fails(tree, monkeypatch, capsys):
    def boom(port=serve.PORT):
        raise RuntimeError("port held")
    monkeypatch.setattr(serve, "ensure", boom)
    monkeypatch.delenv("WSL_DISTRO_NAME", raising=False)
    page = tree / "projects/wiper/out/wiper_3d.html"
    assert viewer.browser_url(page) == page.resolve().as_uri()
    assert "no clickable link: port held" in capsys.readouterr().err


def test_shop_view_prints_the_project_link(tree, monkeypatch, capsys):
    monkeypatch.setattr(serve, "ensure", lambda port=serve.PORT: None)
    assert view.main([str(tree / "projects/wiper")]) == 0
    assert capsys.readouterr().out.strip() == serve.url(tree / "projects/wiper/out/wiper_3d.html")
    assert view.main([str(tree / "projects/wiper"), "assembly"]) == 1   # not built
    assert view.main([str(tree / "secret.txt")]) == 2


def test_index_shows_print_state_and_files_deferred_and_nested_projects(tree):
    (tree / "src/shop").mkdir(parents=True)
    (tree / "projects/sensors/pod/out").mkdir(parents=True)
    (tree / "projects/old/out").mkdir(parents=True)
    (tree / "print-status.md").write_text(
        "| Project | State | Last print | Problems | Next |\n|---|---|---|---|---|\n"
        "| [wiper](projects/wiper/) · [out](projects/wiper/out/) | printed, fit check | 2026-12-04 | sags | reprint |\n"
        "| [pod](projects/sensors/pod/) · [out](projects/sensors/pod/out/) | done | | | |\n"
        "\n## Indefinitely deferred\n\n- old\n")
    rows, deferred = serve.print_status(tree)
    assert rows["wiper"] == {"state": "printed, fit check", "last": "2026-12-04", "problems": "sags",
                             "notes": "reprint"}
    assert "sensors/pod" in rows and deferred == ["old"]
    assert serve._projects(tree) == ["old", "sensors/pod", "wiper"]
    page = serve.index(tree).decode()
    assert "printed, fit check" in page and 'title="sags · reprint"' in page
    assert "<h2>Done</h2>" in page and "<h2>Deferred</h2>" in page
    assert page.index("wiper") < page.index("<h2>Done</h2>") < page.index(">pod<")


def test_ago_reads_in_the_largest_whole_unit():
    assert [serve.ago(100 - s, 100) for s in (0, 90)] == ["now", "1 m"]
    assert serve.ago(0) == "" and serve.ago(1, 1 + 3 * 86400 + 5) == "3 d"


def test_cards_pass_the_repo_to_cards_page_and_refuse_a_bad_one(server, tmp_path, monkeypatch):
    tool = tmp_path / "cards-page"
    tool.write_text("import sys\nprint('<p>cards ' + ' '.join(sys.argv[1:]) + '</p>')\n")
    monkeypatch.setenv("SHOP_CARDS_PAGE", str(tool))
    serve._cards_cache.clear()
    status, body = _get(server, "/cards?repo=mark-brannan/workshop&embed=1")
    assert status == 200 and b"--repo mark-brannan/workshop --fragment" in body
    assert _get(server, "/cards?repo=x;rm%20-rf")[0] == 400


def test_cards_without_the_tool_say_so_instead_of_failing(server, tmp_path, monkeypatch):
    monkeypatch.setenv("SHOP_CARDS_PAGE", str(tmp_path / "absent"))
    serve._cards_cache.clear()
    status, body = _get(server, "/cards")
    assert status == 200 and b"did not answer" in body


def test_a_rebuilt_view_is_revalidated_not_served_from_the_browser_cache(tree, server):
    page = tree / "projects/wiper/out/wiper_3d.html"
    c = http.client.HTTPConnection("127.0.0.1", server, timeout=5)
    c.request("GET", str(page), headers={"Host": f"localhost:{server}"})
    r = c.getresponse()
    assert r.status == 200 and r.getheader("Cache-Control") == "no-cache"
