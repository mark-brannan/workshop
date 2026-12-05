---
name: print-status
description: Update or lint the print list (print-status.md) and show it as a report. Use on "print status", "update the print list", "mark X printed", "X failed at layer N", "what's next to print", "lint the print list", or after a print finishes or its result is read. Not for starting or watching a print (print-watch) or for modelling.
model: haiku
---

# Print status

`print-status.md` at the repo root is the print list: one row per project.
This skill keeps it and shows it. Every update or lint ends with the report.

## Columns

| Column | Holds |
|---|---|
| Project | `[slug](projects/slug/) · [out](projects/slug/out/)` |
| State | a short phrase: `next`, `printing`, `printed, fit untested`, `done`, `low priority` … |
| Last print | `YYYY-MM-DD` of the last job attempted, finished or not; blank if unknown |
| Problems with the last print | what went wrong on that job, once seen; blank = none seen |
| Next, notes | what happens next, and anything the user said about it |

## Update

1. Read `print-status.md`.
2. Find the facts, cheapest first. Don't ask for what one of these answers:
   - what the user just said in this session;
   - `git log --oneline -10 -- projects/<slug>` and `git log -5 -- print-status.md`;
   - `uv run shop ledger --last 10` (the printer's job history; it may be unreachable, that's fine);
   - the project's `README.md`.
3. Edit only the rows that changed, with the Edit tool. Change the `Updated` date in the header to today.
4. Run the report (below) and show it.
5. Commit `print-status.md` alone and push to `main` (`git push origin HEAD:main`). No asking.

## Rules

- **The user's words stay the user's words.** "close, probably fine" is never rewritten as "fits". Don't round a feel into a fact.
- **Never mark printed, done or fixed on a guess.** No evidence, no change; say what's missing in one line.
- A new problem replaces the old one only when the new print is the last print. Older history lives in git and the project README.
- **Every project has a row**, except those on the **Indefinitely deferred** list, which is the ignore list. A project the lint calls "not listed" gets a row now, state `not yet set` unless the facts above give one. Moving a project onto or off the deferred list is the user's call.
- Deferred projects are never named in the report or a reply unless the user asks about one by name.
- Don't touch any other file.

## Report

```bash
uv run python .claude/skills/print-status/report.py
```

Paste its output into the chat as it comes (markdown renders). Then, below it:

- for each lint line, fix it if the fix is mechanical (a bad date format, a broken link); otherwise list it;
- one line naming what is next to print, from the rows in `next` / `printing`.

Nothing else. No recap.
