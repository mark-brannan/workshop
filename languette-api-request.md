# Request: a supported surface for guards that live outside languette

## Who I am

I run a home workshop with a networked 3D printer, and coding agents work in
my repo. One command in my toolchain starts a print; it carries a
confirmation flag on its command line. I want a guard that denies that
command unless, earlier in the same agent session, (1) a camera check of the
bed ran and did not report "not clear", and (2) after that check, a human
answered yes to "is the bed clear?". Every other command must pass untouched
and fast. This guard belongs in my repo, not in languette, and I expect
others have their own "this one command needs a precondition" cases.

I tried to write it as an `ask-first` entry. The match and the one-click,
one-run yes fit well. What I can't express: a yes that only counts *after*
another call, and a precondition read from that call's *output*.

## Asks

1. **An importable, documented entry to the parse and the matcher.** Today
   `Document`, `scan` and `match_rule` work for my purpose, but nothing says
   which names are public. *Solves:* I want languette's handling of wrappers,
   `sh -c`, chains, launchers and prose commands (`grep` naming my command
   is not a run) without copying it, and without breaking on a patch
   release.

2. **A three-way match: runs it / doesn't / can't tell.** *Solves:* false
   alarms. My guard should stay silent on a command it can't parse unless the
   parse can't rule out my command (a variable in command position, say).
   The library knows better than I do where "can't tell" really starts, and
   when a match is safe to skip before any parse.

3. **Session history with results and order.** The `history` Need gives
   earlier calls in order, but not what they returned. I'd want, for an
   earlier call: whether it ran, its exit status, and a bounded slice of its
   output, each with an order key that `AskUserQuestion` answers share.
   *Solves:* "the check ran, its verdict was not NOT CLEAR, and the yes came
   after it", read from the agent host's own record, not a file the agent
   could write.

4. **The yes semantics as a reusable fact.** The `approvals` rules (only the
   answer side counts, one yes per run, spent after the verdict) are exactly
   what I want, with one more condition: "a yes given after event X".
   *Solves:* I don't want to reinvent the part that's easiest to get wrong.

5. **The fail-closed runner and the Need/Act pattern, usable from outside.**
   Either a way to register my guard so languette's runner runs it (crash is
   a deny, one parse shared), or a small runner I call from my own hook.
   *Solves:* my guard stays pure and testable, and a bug in it can't open the
   gate.

6. **A test harness.** A way to build a payload plus a synthetic transcript
   and assert a verdict, and the purity check, runnable from my repo.
   *Solves:* I can prove the guard, and that it stays silent on unrelated
   commands, before I trust it.

## What I'd want to rely on

- One named module (say `languette.api`) with its own version, separate from
  the patch-only release number, a changelog entry when it changes, and a
  deprecation window before a name goes.
- Standard library only, as now, so importing it adds nothing to my repo.
- Installable as a library dependency (`pip install languette` into my
  venv), or importable from the plugin's install with a documented path.
- A documented per-call cost for my guard on a command it doesn't match, so
  I can check it stays near zero.

## Sketch

```python
from languette.api import Guard, match, history, approved_after, deny

START = {"cmd": "shop", "args": ["watch", "start"], "flags_long": ["--bed-confirmed"]}
CHECK = {"cmd": "shop", "args": ["bed-clear"]}

class BedClear(Guard):
    name = "guard-bed-clear"

    def check(self, doc):
        hit = match(doc, START)               # RUNS / NO / UNSURE
        if hit is match.NO:
            return None                       # silent, the common case
        if hit is match.UNSURE:
            return deny("can't tell whether this starts a print")
        last = yield from history.last(CHECK, ran=True)
        if last is None or "NOT CLEAR" in last.output:
            return deny("run the bed check first; it must not say NOT CLEAR")
        return (yield from approved_after(last, label="Bed is clear"))
```

## Open questions

- Is an in-process plug for outside code something you'd consider, or should
  outside guards always be their own hook process using languette as a
  library? What would each cost in latency per call?
- Could "requires an earlier call, and a yes after it" be a data rule instead
  of code? It only tightens, which seems to fit the repo tier.
- How much of an earlier call's output can a guard read from the transcript,
  bounded how, and is output something you'd want guards to depend on?
- Would the `languette scan` JSON become a stable, versioned contract for
  guards written in other languages?
- What does AGPL mean for a guard in my repo that imports languette? A note
  in the README on that would help other outside authors.
