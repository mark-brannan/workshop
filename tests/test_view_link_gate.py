"""The Stop guard: a turn that worked on a model ends with a clickable link to its fresh 3D view."""

import json
import os
import subprocess
import sys
import threading
from pathlib import Path

import pytest

from shop import serve

HOOK = Path(__file__).resolve().parents[1] / "scripts" / "hooks" / "view-link-gate.py"

try:
    LAYER = serve.layer()
except RuntimeError as e:  # the links come from the Claude layer's view server; a box without it has none
    pytestmark = pytest.mark.skip(str(e))


@pytest.fixture
def proj(tmp_path):
    p = tmp_path / "projects" / "wiper"
    (p / "out").mkdir(parents=True)
    (p / "model.scad").write_text("cube(1);")
    html = p / "out" / "wiper_3d.html"
    html.write_text("<html/>")
    os.utime(p / "model.scad", (1000, 1000))
    return p


def _turn(tmp_path, *assistant, prompt="go"):
    lines = [{"type": "user", "message": {"content": prompt}}]
    lines += [{"type": "assistant", "message": {"content": blocks}} for blocks in assistant]
    t = tmp_path / "t.jsonl"
    t.write_text("\n".join(json.dumps(x) for x in lines) + "\n")
    return t


def _edit(path):
    return [{"type": "tool_use", "name": "Edit", "input": {"file_path": str(path)}}]


def _say(text):
    return [{"type": "text", "text": text}]


def _port():
    return int(os.environ.get("SHOP_VIEW_TEST_PORT", "0")) or 18740 + os.getpid() % 1000


def _run(tmp_path, transcript, active=False):
    port = _port()
    env = {**os.environ, "SHOP_VIEW_PORT": str(port), "SHOP_VIEW_STATE": str(tmp_path / "state")}
    p = subprocess.run([sys.executable, str(HOOK)], input=json.dumps(
        {"transcript_path": str(transcript), "cwd": str(tmp_path), "stop_hook_active": active}),
        capture_output=True, text=True, env=env, timeout=20)
    assert p.returncode == 0, p.stderr
    return (json.loads(p.stdout) if p.stdout.strip() else None), port


@pytest.fixture
def server():
    """The view server answering on the test port, in this process: the hook only reads, it never starts one."""
    srv = LAYER.make_server(_port(), Path(os.devnull))
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    yield
    srv.shutdown()
    srv.server_close()


def test_no_model_work_is_silent(tmp_path, proj):
    assert _run(tmp_path, _turn(tmp_path, _say("hello")))[0] is None


def test_model_edit_without_the_link_blocks_with_the_exact_link(tmp_path, proj):
    out, port = _run(tmp_path, _turn(tmp_path, _edit(proj / "model.scad"), _say("done")))
    assert out["decision"] == "block"
    assert serve.url(proj / "out/wiper_3d.html", port) in out["reason"]


def test_the_link_in_the_reply_lets_the_turn_end_and_the_hook_shows_it_too(tmp_path, proj, server):
    url = serve.url(proj / "out/wiper_3d.html", _port())
    out, _ = _run(tmp_path, _turn(tmp_path, _edit(proj / "model.scad"), _say(f"see {url}")))
    assert "decision" not in out and url in out["systemMessage"]


def test_a_stale_view_blocks_with_the_build_command(tmp_path, proj):
    os.utime(proj / "model.scad", None)                                # model newer than its view
    os.utime(proj / "out/wiper_3d.html", (1000, 1000))
    out, _ = _run(tmp_path, _turn(tmp_path, _edit(proj / "model.scad")))
    assert "shop build projects/wiper" in out["reason"]


def test_shop_build_counts_as_work(tmp_path, proj):
    bash = [{"type": "tool_use", "name": "Bash", "input": {"command": "uv run shop build projects/wiper"}}]
    assert _run(tmp_path, _turn(tmp_path, bash))[0]["decision"] == "block"


def test_any_project_file_counts(tmp_path, proj):
    assert _run(tmp_path, _turn(tmp_path, _edit(proj / "README.md")))[0]["decision"] == "block"


def test_a_project_with_nothing_to_draw_is_silent(tmp_path):
    notes = tmp_path / "projects" / "mods"
    notes.mkdir(parents=True)
    (notes / "plot_heat.py").write_text("")
    assert _run(tmp_path, _turn(tmp_path, _edit(notes / "README.md")))[0] is None


def test_the_harness_own_projects_folder_is_not_a_project(tmp_path):
    memory = tmp_path / ".claude" / "projects" / "-home-user-workshop" / "memory"
    memory.mkdir(parents=True)
    assert _run(tmp_path, _turn(tmp_path, _edit(memory / "note.md")))[0] is None


def test_a_file_changed_on_disk_this_turn_counts_without_any_tool_call(tmp_path, proj):
    t = _turn(tmp_path, _say("ran a script"))
    lines = t.read_text().splitlines()
    first = json.loads(lines[0]); first["timestamp"] = "2001-01-01T00:00:00Z"   # prompt long before any mtime
    t.write_text("\n".join([json.dumps(first)] + lines[1:]))
    assert _run(tmp_path, t)[0]["decision"] == "block"
    first["timestamp"] = "2999-01-01T00:00:00Z"                                  # nothing changed since
    t.write_text("\n".join([json.dumps(first)] + lines[1:]))
    assert _run(tmp_path, t)[0] is None


def test_only_this_turn_counts(tmp_path, proj):
    lines = [{"type": "user", "message": {"content": "first"}},
             {"type": "assistant", "message": {"content": _edit(proj / "model.scad")}},
             {"type": "user", "message": {"content": "thanks"}},
             {"type": "assistant", "message": {"content": _say("welcome")}}]
    t = tmp_path / "t.jsonl"
    t.write_text("\n".join(json.dumps(x) for x in lines))
    assert _run(tmp_path, t)[0] is None


def test_second_stop_shows_the_user_the_link_instead_of_looping(tmp_path, proj):
    out, port = _run(tmp_path, _turn(tmp_path, _edit(proj / "model.scad")), active=True)
    assert "decision" not in out
    assert serve.url(proj / "out/wiper_3d.html", port) in out["systemMessage"]


def test_unreadable_transcript_lets_the_turn_end(tmp_path):
    assert _run(tmp_path, tmp_path / "missing.jsonl")[0] is None


def test_a_named_view_alone_is_enough(tmp_path, proj):
    (proj / "out/wiper_3d.html").rename(proj / "out/wiper_bare_3d.html")
    out, port = _run(tmp_path, _turn(tmp_path, _edit(proj / "model.scad")))
    assert serve.url(proj / "out/wiper_bare_3d.html", port) in out["reason"]


def test_a_down_server_blocks_and_the_hook_starts_nothing(tmp_path, proj):
    url = serve.url(proj / "out/wiper_3d.html", _port())
    out, _ = _run(tmp_path, _turn(tmp_path, _edit(proj / "model.scad"), _say(f"see {url}")))
    assert out["decision"] == "block" and "shop view --ensure" in out["reason"]
    assert not (tmp_path / "state").exists()


def test_a_test_runs_bytecode_cache_is_not_work(tmp_path, proj):
    t = _turn(tmp_path, _say("ran the suite"))
    lines = t.read_text().splitlines()
    first = json.loads(lines[0]); first["timestamp"] = "2001-01-01T00:00:00Z"
    t.write_text("\n".join([json.dumps(first)] + lines[1:]))
    for f in proj.rglob("*"):
        if f.is_file():
            os.utime(f, (1000, 1000))
    (proj / "__pycache__").mkdir()
    (proj / "__pycache__" / "test_model.cpython-312.pyc").write_bytes(b"")
    assert _run(tmp_path, t)[0] is None


def _git(tmp_path, *args):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-C", str(tmp_path), *args],
                   check=True, capture_output=True)


def _long_ago(tmp_path):
    """A transcript whose prompt was sent long before any file's mtime, with no tool call."""
    t = _turn(tmp_path, _say("pulled main"))
    lines = t.read_text().splitlines()
    first = json.loads(lines[0]); first["timestamp"] = "2001-01-01T00:00:00Z"
    t.write_text("\n".join([json.dumps(first)] + lines[1:]))
    return t


def test_files_a_merge_brought_in_are_not_work(tmp_path, proj):
    """A merge or pull rewrites project files on disk, then commits them: clean against HEAD, so not this turn's work."""
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "add", "-f", "projects")
    _git(tmp_path, "commit", "-q", "-m", "merge main")
    assert _run(tmp_path, _long_ago(tmp_path))[0] is None


def test_a_file_changed_since_head_still_counts_in_a_repo(tmp_path, proj):
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "add", "-f", "projects")
    _git(tmp_path, "commit", "-q", "-m", "base")
    (proj / "model.scad").write_text("cube(2);")
    assert _run(tmp_path, _long_ago(tmp_path))[0]["decision"] == "block"


def test_a_new_untracked_file_in_a_repo_counts(tmp_path, proj):
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "add", "-f", "projects")
    _git(tmp_path, "commit", "-q", "-m", "base")
    (proj / "notes.md").write_text("new")
    assert _run(tmp_path, _long_ago(tmp_path))[0]["decision"] == "block"
