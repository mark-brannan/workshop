#!/usr/bin/env python3
"""PreToolUse guard on Bash: `--bed-confirmed` only after a look and the user's yes.

The print-watch skill's "Look before you ask": an agent passes `shop watch start|run … --bed-confirmed`
only after it ran `shop bed-clear` (a verdict other than NOT CLEAR), sent the frame and the live view, and
then the user answered yes in an AskUserQuestion dialog asking whether the bed is clear. This hook reads
the session transcript and lets the command through only when that sequence is there:

  1. the most recent `shop bed-clear` Bash call whose result printed a `bed <verdict>` line;
     its verdict is not NOT CLEAR;
  2. after that result, an AskUserQuestion whose question mentions the bed;
  3. every such answer after that look is a plain yes (yes/clear, and no "no"/"not").

A later look replaces the earlier one, so a fresh `shop bed-clear` needs a fresh yes. Anything it cannot
read blocks: it is a safety rule and fails closed. Exit 2 blocks, with the reason on stderr.
Standard library only; a hook must not depend on the project's venv.
"""
from __future__ import annotations

import json
import re
import shlex
import sys
from pathlib import Path

FLAG = "--bed-confirmed"
VERDICT = re.compile(r"^bed (NOT CLEAR|CLEAR|UNSURE)\b", re.M)
BED_CLEAR_CALL = re.compile(r"\bshop\s+bed-clear\b")
BED_WORD = re.compile(r"\bbed\b", re.I)
NEGATIVE = re.compile(r"\b(no|nope|not|isn't|isnt|don't|dont|wait|stop|cancel|unsure|maybe)\b", re.I)
AFFIRMATIVE = re.compile(r"\b(yes|yep|yeah|clear|confirmed|confirm)\b", re.I)

HOW = ("Run `shop bed-clear`; on CLEAR or UNSURE send the user the frame and the bare camera link, "
       "then ask in one AskUserQuestion dialog whether the bed is clear. Only their yes, after that "
       "look, lets you pass --bed-confirmed (print-watch skill: Look before you ask).")


HEREDOC = re.compile(r"(<<-?\s*(['\"]?)(\w+)\2[^\n]*\n).*?^\s*\3\s*$", re.S | re.M)  # group 1: the << line, kept
SHELL_FED = re.compile(r"\b(ba|z|da)?sh\s+(-\w+\s+)*<<")
REACH = re.compile(r"(^|/)(watch|printwatch(\.py)?|shop\.printwatch)$")


def _unquoted(text: str) -> str:
    return text.replace("'", "").replace('"', "").replace("\\", "")


def _strip_heredocs(command: str) -> str:
    """The command with every heredoc body cut out, unless a shell reads that body.

    A heredoc fed to python, cat or git is data (an edit to this very file, a commit message); a heredoc fed
    to sh or bash is commands, and stays."""
    if SHELL_FED.search(command):
        return command
    return HEREDOC.sub(r"\1", command)  # the body goes; the rest of the << line stays (cat <<EOF && shop watch …)


def guarded(command: str) -> bool:
    """Is this command about to start a print with the confirmation flag?

    It must name the watch entry point (`shop watch`, `python -m shop.cli watch`, printwatch) and carry the
    whole flag as a word of its own; `shop watch <flag> file` reaches `run`, so any watch subcommand counts.
    printwatch takes no abbreviations, so only the whole flag counts. A flag built by shell expansion is not
    read: the guard blocks the written flag, never ordinary commands. Text the shell cannot parse (an
    apostrophe in a heredoc) is read word by word with its quotes dropped, never blocked for being
    unreadable: a guard that trips on unrelated edits gets switched off, and then guards nothing."""
    if FLAG[2:] not in _unquoted(command):  # quotes can split the flag in the raw text (--bed-con"firmed")
        return False
    body = _strip_heredocs(command)
    try:
        words = shlex.split(body, comments=True)
    except ValueError:
        words = _unquoted(body).split()
    return any(w.split("=")[0] == FLAG for w in words) and any(REACH.search(w) for w in words)


def _text(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(b.get("text", "") for b in content if isinstance(b, dict))
    return ""


def events(lines: list[str]) -> list[tuple]:
    """The transcript as an ordered list of the events the rule turns on.

    ("look", verdict)                 a `shop bed-clear` result that printed a verdict
    ("ask", tool_use_id, [questions]) an AskUserQuestion call with at least one question about the bed
    ("answer", tool_use_id, [answers], is_error)
    """
    looks: set[str] = set()
    asks: dict[str, list[str]] = {}
    out: list[tuple] = []
    seen: set[tuple[str, str]] = set()  # an entry can be logged twice (e.g. a request blob); count it once
    for line in lines:
        line = line.strip()
        if not line:
            continue
        d = json.loads(line)  # a corrupt line raises: fail closed
        if d.get("type") not in ("assistant", "user"):
            continue
        msg = d.get("message") or {}
        content = msg.get("content")
        if not isinstance(content, list):
            continue
        for b in content:
            if not isinstance(b, dict):
                continue
            if b.get("type") == "tool_use":
                key = ("use", b.get("id", ""))
                if key in seen:
                    continue
                seen.add(key)
                inp = b.get("input") or {}
                if b.get("name") == "Bash" and BED_CLEAR_CALL.search(str(inp.get("command", ""))):
                    looks.add(b.get("id", ""))
                elif b.get("name") == "AskUserQuestion":
                    qs = [q.get("question", "") for q in inp.get("questions", []) if isinstance(q, dict)]
                    bed_qs = [q for q in qs if BED_WORD.search(q)]
                    if bed_qs:
                        asks[b["id"]] = bed_qs
                        out.append(("ask", b["id"], bed_qs))
            elif b.get("type") == "tool_result":
                tid = b.get("tool_use_id", "")
                key = ("result", tid)
                if key in seen:
                    continue
                seen.add(key)
                if tid in looks:
                    verdicts = VERDICT.findall(_text(b.get("content")))
                    if verdicts:  # any NOT CLEAR in one result counts, then UNSURE, then CLEAR
                        v = "NOT CLEAR" if "NOT CLEAR" in verdicts else "UNSURE" if "UNSURE" in verdicts else "CLEAR"
                        out.append(("look", v))
                elif tid in asks:
                    out.append(("answer", tid, _answers(asks[tid], b, d.get("toolUseResult")), bool(b.get("is_error"))))
    return out


def _answers(questions: list[str], block: dict, tur) -> list[str]:
    """The user's answer to each bed question; "" where none can be read."""
    got: dict[str, str] = {}
    if isinstance(tur, dict) and isinstance(tur.get("answers"), dict):
        got = {str(k): str(v) for k, v in tur["answers"].items()}
    else:  # the result text: The user answered: "question"="answer", "question"="answer". …
        got = dict(re.findall(r'"((?:[^"\\]|\\.)*)"="((?:[^"\\]|\\.)*)"', _text(block.get("content"))))
    return [got.get(q, "") for q in questions]


def affirmative(answer: str) -> bool:
    return bool(AFFIRMATIVE.search(answer)) and not NEGATIVE.search(answer)


def decide(lines: list[str]) -> str | None:
    """None to allow; otherwise the reason to block."""
    ev = events(lines)
    last_look = max((i for i, e in enumerate(ev) if e[0] == "look"), default=None)
    if last_look is None:
        return "no `shop bed-clear` verdict in this session's transcript."
    if ev[last_look][1] == "NOT CLEAR":
        return "the latest `shop bed-clear` reads NOT CLEAR; no question, the job waits until the bed is cleared and looked at again."
    after = ev[last_look + 1:]
    asked = {e[1] for e in after if e[0] == "ask"}
    answers = [e for e in after if e[0] == "answer" and e[1] in asked]
    if not answers:
        return "no AskUserQuestion about the bed, answered, after the latest `shop bed-clear`."
    for _, _, ans, is_error in answers:
        if is_error or not ans or not all(affirmative(a) for a in ans):
            return f"the user's answer about the bed after the latest look was not a plain yes ({'; '.join(ans) or 'no answer'})."
    return None


def main() -> int:
    raw = sys.stdin.read()
    try:
        hook = json.loads(raw)
        command = str((hook.get("tool_input") or {}).get("command", ""))
    except (ValueError, AttributeError):
        if FLAG in raw:
            print(f"bed-confirmed guard: could not read the hook input. {HOW}", file=sys.stderr)
            return 2
        return 0
    if not guarded(command):
        return 0
    try:
        lines = Path(hook.get("transcript_path") or "").read_text().splitlines()
        reason = decide(lines)
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as e:
        reason = f"could not read the session transcript ({type(e).__name__}: {e})."
    if reason is None:
        return 0
    print(f"bed-confirmed guard: blocked, {reason} {HOW}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
