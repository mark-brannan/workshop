"""The PreToolUse guard on `--bed-confirmed`: a look, then the user's yes, or the command is blocked.

Synthetic transcripts in the shape Claude Code writes them: assistant entries carry `tool_use` blocks,
user entries carry `tool_result` blocks, and an AskUserQuestion result carries `toolUseResult.answers`
keyed by the question text.
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / "scripts" / "hooks" / "guard-bed-confirmed.py"
START = "uv run shop watch start box.gcode --vents open --bed-confirmed"
Q = "The frame and the live view: is the bed clear?"


class T:
    """Builds a transcript one tool call at a time."""

    def __init__(self):
        self.lines: list[dict] = []
        self.n = 0

    def _id(self) -> str:
        self.n += 1
        return f"toolu_{self.n:04d}"

    def _use(self, name: str, inp: dict) -> str:
        tid = self._id()
        self.lines.append({"type": "assistant", "message": {"role": "assistant", "content": [
            {"type": "tool_use", "id": tid, "name": name, "input": inp}]}})
        return tid

    def _result(self, tid: str, content: str, tur=None, is_error=False) -> None:
        block = {"tool_use_id": tid, "type": "tool_result", "content": content}
        if is_error:
            block["is_error"] = True
        self.lines.append({"type": "user", "message": {"role": "user", "content": [block]}, "toolUseResult": tur})

    def look(self, verdict: str = "CLEAR") -> "T":
        tid = self._use("Bash", {"command": "uv run shop bed-clear", "description": "Look at the bed"})
        out = f"bed {verdict}  (look $0.0015)\nframe /tmp/bed.jpg\ncamera http://192.168.0.190:4408/camera.html"
        self._result(tid, out if verdict == "CLEAR" else f"Exit code 1\n{out}", {"stdout": out}, verdict != "CLEAR")
        return self

    def ask(self, answer: str, question: str = Q) -> "T":
        tid = self._use("AskUserQuestion", {"questions": [{"question": question, "header": "Bed", "multiSelect": False,
                                                          "options": [{"label": "Yes, clear"}, {"label": "No"}]}]})
        self._result(tid, f'The user answered: "{question}"="{answer}". Read the answers carefully.',
                     {"questions": [{"question": question}], "answers": {question: answer}})
        return self

    def bash(self, command: str, out: str = "") -> "T":
        self._result(self._use("Bash", {"command": command}), out)
        return self

    def write(self, tmp_path: Path) -> Path:
        p = tmp_path / "t.jsonl"
        p.write_text("".join(json.dumps(d) + "\n" for d in self.lines))
        return p


def run(command: str, transcript: Path | str) -> subprocess.CompletedProcess:
    hook = {"session_id": "s", "transcript_path": str(transcript), "hook_event_name": "PreToolUse",
            "tool_name": "Bash", "tool_input": {"command": command}}
    return subprocess.run([sys.executable, str(HOOK)], input=json.dumps(hook), capture_output=True, text=True)


def test_look_then_yes_allows(tmp_path):
    assert run(START, T().look().ask("Yes, clear").write(tmp_path)).returncode == 0


def test_unsure_then_yes_allows(tmp_path):
    assert run(START, T().look("UNSURE: glare on the rear half").ask("Yes, clear").write(tmp_path)).returncode == 0


def test_watch_run_and_bare_file_are_guarded(tmp_path):
    t = T().bash("ls").write(tmp_path)
    for cmd in ("uv run shop watch run box.gcode --bed-confirmed", "uv run shop watch box.gcode --bed-confirmed",
                "uv run shop watch start box.gcode --bed-confirmed=yes"):  # shortenings: printwatch rejects them itself
        assert run(cmd, t).returncode == 2, cmd


def test_no_look_blocks(tmp_path):
    r = run(START, T().ask("Yes, clear").write(tmp_path))
    assert r.returncode == 2 and "shop bed-clear" in r.stderr


def test_look_without_verdict_does_not_count(tmp_path):
    t = T().bash("uv run shop bed-clear", "error: no camera").ask("Yes, clear").write(tmp_path)
    assert run(START, t).returncode == 2


def test_not_clear_blocks(tmp_path):
    r = run(START, T().look("NOT CLEAR: a part front-left").ask("Yes, clear").write(tmp_path))
    assert r.returncode == 2 and "NOT CLEAR" in r.stderr


def test_no_question_blocks(tmp_path):
    r = run(START, T().look().write(tmp_path))
    assert r.returncode == 2 and "AskUserQuestion" in r.stderr


def test_question_not_about_the_bed_does_not_count(tmp_path):
    assert run(START, T().look().ask("Yes", question="Vents open?").write(tmp_path)).returncode == 2


def test_no_answer_blocks(tmp_path):
    for answer in ("No", "Not clear, there is a brim left", "wait"):
        assert run(START, T().look().ask(answer).write(tmp_path)).returncode == 2, answer


def test_no_then_yes_without_a_fresh_look_blocks(tmp_path):
    assert run(START, T().look().ask("No").ask("Yes, clear").write(tmp_path)).returncode == 2


def test_question_before_look_blocks(tmp_path):
    assert run(START, T().ask("Yes, clear").look().write(tmp_path)).returncode == 2


def test_not_clear_after_confirmation_blocks(tmp_path):
    r = run(START, T().look().ask("Yes, clear").look("NOT CLEAR: a scraper on the bed").write(tmp_path))
    assert r.returncode == 2 and "NOT CLEAR" in r.stderr


def test_fresh_look_needs_fresh_yes(tmp_path):
    assert run(START, T().look().ask("Yes, clear").look().write(tmp_path)).returncode == 2
    assert run(START, T().look().ask("Yes, clear").look().ask("yes").write(tmp_path)).returncode == 0


def test_answer_read_from_result_text_when_no_tool_use_result(tmp_path):
    t = T().look().ask("Yes, clear")
    t.lines[-1]["toolUseResult"] = None
    assert run(START, t.write(tmp_path)).returncode == 0


def test_echoed_verdict_outside_bed_clear_does_not_count(tmp_path):
    t = T().bash("echo 'bed CLEAR'", "bed CLEAR").ask("Yes, clear").write(tmp_path)
    assert run(START, t).returncode == 2


def test_unreadable_transcript_blocks(tmp_path):
    assert run(START, tmp_path / "missing.jsonl").returncode == 2
    bad = tmp_path / "bad.jsonl"
    bad.write_text("{not json\n")
    assert run(START, bad).returncode == 2


def test_commands_without_the_flag_pass(tmp_path):
    missing = tmp_path / "missing.jsonl"  # never read
    for cmd in ("uv run shop watch start box.gcode", "uv run shop watch next", "uv run shop bed-clear",
                "uv run shop watch soak box.gcode --bed 90", "ls --block-size=1", "git status"):
        assert run(cmd, missing).returncode == 0, cmd


import importlib.util  # noqa: E402

import pytest  # noqa: E402

_spec = importlib.util.spec_from_file_location("guard", HOOK)
guard = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(guard)
FLAG_TEXT = guard.FLAG


@pytest.mark.parametrize(("command", "guarded"), [
    ("uv run shop watch start box.gcode " + FLAG_TEXT, True),
    ("uv run shop watch box.gcode " + FLAG_TEXT, True),
    ("uv run shop watch run box.gcode " + FLAG_TEXT, True),
    ("F=" + FLAG_TEXT + "; uv run shop watch start box.gcode $F", False),  # built by expansion: not read, not blocked
    ("cd /Users/me/workshop && echo \"$HOME\" --ok `date` | xargs echo", False),  # "workshop", $ and -- never block
    ("python3 edit.py  # adds " + FLAG_TEXT + " to printwatch's help text", False),  # only in a comment
    ("uv run shop watch " + FLAG_TEXT + " box.gcode", True),  # before the file: still run
    ("uv run shop watch start box.gcode --bed-con'firmed'", True),  # quotes split it in the raw text
    ("F=$(printf '%sbed-confirmed' -); uv run shop watch start box.gcode -$F", False),  # built by expansion: not read
    ("ls -la $HOME", False),  # expansion that cannot reach the start
    ("F=$(printf '\\055\\055bed\\055confirmed'); uv run shop watch start box.gcode $F", False),  # no dash written at all: not read
    ("uv run python -m shop.cli watch start box.gcode " + FLAG_TEXT, True),
    (".venv/bin/shop watch start box.gcode " + FLAG_TEXT + "=1", True),
    ("uv run shop watch soak box.gcode --bed 90", False),
    ("grep -n 'bed-confirmed' src/shop/printwatch.py", False),
    # spurious blocks seen in real sessions: an unparseable heredoc (an apostrophe in it) that edits code
    ("python3 - <<'EOF'\np = \"user's\"  # " + FLAG_TEXT + " in printwatch\nEOF", False),
    ("git commit -m \"$(cat <<'EOF'\nguard: it's narrower; uv run shop watch start x " + FLAG_TEXT + "\nEOF\n)\"", False),
    ("rg -- " + FLAG_TEXT + " src/", False),  # the flag without the watch entry point: not a print
    ("echo 'it's' && uv run shop watch start box.gcode " + FLAG_TEXT, True),  # unparseable, still a real start
    ("bash <<'EOF'\nuv run shop watch start box.gcode " + FLAG_TEXT + "\nEOF", True),  # a shell reads the heredoc
    ("cd ~/workshop && uv run shop watch start box.gcode " + FLAG_TEXT, True),
    ("cat <<'EOF' > n.txt && uv run shop watch start box.gcode " + FLAG_TEXT + "\nit's a note\nEOF", True),  # rest of the << line
])
def test_only_a_real_watch_start_with_the_flag_is_guarded(command, guarded):
    assert guard.guarded(command) is guarded
