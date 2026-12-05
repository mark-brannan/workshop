---
name: print-watch
description: Start and watch a K2 Plus print, any material, with the agent driving and the `shop watch` commands as its parts. Preflight, soak when needed, start, then watch frame by frame and send the user each checkpoint. Use on "print this", "start <file>", "watch this print", "soak and start <file>", or when a `shop watch` command has failed. Not for slicing or modelling.
---

# Print watch

You drive; `shop watch` is a box of parts. Each subcommand does one job
and returns, and you read what it printed before picking the next. Don't
hand the whole job to `shop watch run` / `shop watch <file>`: that loop
hides a failure behind one line and gets a frame judged by a model of its
own, when you can look at the frame yourself.

Steps and output: `RUNBOOK.md`, "Print a high-temperature job". Why each
check exists: `projects/k2-plus-mods/printer-notes.md`.

## The parts

| Part | Does | Returns |
|---|---|---|
| `shop watch preflight <file> [--plate … --vents …] [--fix]` | Checks the job against the printer. `--fix` sends the fixes and strips tool changes from a spool job, on the printer over SSH | `ok`/`FAIL` lines, then PASS or FAIL |
| `shop watch soak <file> --plate …` | One `HEAT_HOLD` for ASA/ABS; ends by the macro's own timer | PASS, or FAIL with the reason |
| `shop watch start <file> [--plate … --vents …] [--bed-confirmed]` | a fresh look at the bed (Look before you ask), preflight `--fix`, CFS switch, start, confirms it is printing | `start … printing` or FAIL |
| `shop watch next` | Blocks until the next checkpoint layer, then grabs the frame | `CHECKPOINT` + frame path, `DONE`, or `FAULT` |
| `shop watch frame <layer> <out.jpg>` | One camera frame now | the file |
| `shop stop` | Stops everything in the shop: ends every `shop watch` on this box, then emergency-stops every printer by whichever path reaches it. No arguments, no questions. Leaves a mark that start, soak and a fault restart refuse on; only the user clears it (`shop stop reset`) | one line per printer; exit 0 only when each says shutdown, 2 sent but not confirmed, 1 not reached |
| `shop printer stop [k2]` | The same for the printers only, all or one by name | the same lines |
| `shop bed-clear [machine] [frame.jpg]` | Grabs a frame from every camera of the machine (default `k2`; cameras in `src/shop/camera.py`) now, any time (or takes one frame from any source); a free comparison and a cheap model look for anything a nozzle could hit; the worst camera decides | `CLEAR` (exit 0), `NOT CLEAR: …` (1) or `UNSURE: …` (2), the look's cost, the frame's path and the live view |
| `shop watch upload <file.gcode>` | Upload from this box, tool changes stripped unless `--cfs` | bytes sent |

`<file>` may be the 3MF name; it resolves to the newest matching gcode on
the printer, and says which.

## Look before you ask

Every question to the user about the printer's state (is the bed clear, did
that print, what is that) comes after a look, never instead of one. An ask
you could have settled by looking is toil, and a risk: asked too often, a
confirmation gets clicked through by habit, and that is how a job starts on
a full bed (2026-12-04).

`shop bed-clear` with no argument grabs a frame from the printer's camera
now, job or none, and looks twice: a free comparison with a clear-plate
reference at the same bed height and light (`--free` runs only this, no API
cost; every session start runs it), then the model. The free look can only
make the answer stricter. A start the user confirmed keeps its frame as the
reference. It prints the verdict, the frame's path and the live view's
address. Then:

- **NOT CLEAR:** no question. Send the frame and say what is on the bed and
  where; the job waits. When the user says it is cleared, look again.
- **CLEAR or UNSURE:** send the frame, then the bare link
  `http://192.168.0.190:4408/camera.html` with your recommendation to glance
  at the live view (the frame is a still; the view shows the bed as it is).
  Then one confirmation dialog (AskUserQuestion): is the bed clear? Only the
  user's yes in that dialog, this session, after that frame, lets you pass
  `--bed-confirmed`.
- **No frame:** say so, send the link, and ask the same dialog.

`shop watch start` takes its own fresh look and refuses on NOT CLEAR
whatever the flag says; without `--bed-confirmed` it refuses on anything.
A restart before layer 1 (`next`) needs a plain CLEAR, since nobody confirms
it.

A hook enforces this: `scripts/hooks/guard-bed-confirmed.py` blocks any
`--bed-confirmed` unless the session's transcript holds a `shop bed-clear`
verdict other than NOT CLEAR and, after it, the user's yes to a question about
the bed. A fresh look needs a fresh yes.

## The loop

1. **Ask once, both, unless the message says:** rear vents (`closed`, `open`),
   feed (spool, or `--cfs`). The plate is `epoxy`, always, unless the message
   names another (owner, 2026-12-01). The file's `curr_bed_type` label is the
   slicer's and is not the plate on the bed; never raise it. A PETG job with
   vents open and the spool needs no question.
2. `preflight … --fix`. A FAIL with no fix goes to the user with its line. A `STALE GCODE` warning goes to the user with its line before `start`: the file on the printer was sliced before the model last changed shape.
3. ASA or ABS: `soak` in the background; on PASS, go on.
4. Look at the bed (Look before you ask), then `start … --bed-confirmed` on the user's yes.
5. `next` in the background. On `CHECKPOINT`, Read the frame, send it with one
   line on what it shows (brim down or lifting, part on the bed or moved,
   spaghetti). Run `next` again. `DONE` ends it.

## When the frame shows a failure

Act, then tell. The print is unattended; a question waits while the mess grows.

- One object failed, the rest good: drop it. Names from
  `curl -s 'http://192.168.0.190:4408/printer/objects/query?exclude_object'`, then
  `curl -s -X POST 'http://192.168.0.190:4408/printer/gcode/script?script=EXCLUDE_OBJECT%20NAME=<name>'`.
- Nothing good left, or filament balling at the nozzle: cancel,
  `curl -s -X POST http://192.168.0.190:4408/printer/print/cancel`.
- The user says stop, in any words, or the printer may be hurting itself: `andon pull`,
  alone in its own call, before anything else. It halts everything until the user resets it.
- Then send the frame and say what you did.

## When a part fails

Its message is a lead, not a verdict. Look at the printer yourself before
you tell the user anything, in one call:

```bash
curl -s -m 5 -o /dev/null -w '%{http_code} %{time_total}s\n' http://192.168.0.190:4408/printer/info
```

- Answers fast: the printer is up. A timeout or 504 was the web front end
  choking, often seconds after an upload. Wait 10 s and rerun the same part;
  each part is safe to rerun.
- No answer: then say it is off the network.
- A part that fails the same way twice is a bug in the part: fix it in
  `src/shop/printwatch.py` with a test, push, then go on with the print.

## Never yours

- **Restart mid-print.** `next` restarts Klipper and the job itself, only before
  layer 1 and only on `key22`, `key798`, `key559` or `key852`, at most twice.
  Any `FAULT` line goes to the user verbatim; touch nothing.
- **Heat the bed past the plate's rating**, or the chamber past 50. Never
  extend a soak, send a second `HEAT_HOLD`, or pass `--over-rating` without
  the user's word.
- **Jog Z by hand.** A jog drove the bed into the nozzle on 2026-11-22; use
  `BED_VIEW` to see the bed.
