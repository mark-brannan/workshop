---
name: simplify-part
description: Draft a redraw of one printed part that shop build flags for revision debris (stubs, mixed edge breaks, clashing curves, micro-steps) as one rounded cross-section run along its length plus only the cuts its function needs, then show the owner before and after. Use on "/simplify-part <project> <part>", "simplify this part", "clean up the debris on X", or when the owner asks for "normal, smooth, simple geometry". Drafts only; the redraw lands on the owner's yes. Not for supports or print-stage changes (AGENTS.md, Conventions) or for modelling a new part.
---

# Simplify a part

A model built up revision by revision (a box added, a cut made, an edge broken, one at a
time) collects geometry nobody designed. `shop build` names it (`revision debris, ...`,
from `src/shop/debris.py`) with the body and the spot. This skill drafts the same part
drawn once, simply. It never lands one on its own: a change of form is the owner's call
(AGENTS.md: Soft edges; Measurements and fits).

## What the redraw keeps

Everything the part does and everything it touches:

- every dimension a fit turns on, pen or pencil, and its clearance (README's fit list);
- every mating face, its position in the datum frame, and its print pose;
- every stand-in the tests seat, seated as before, with the same clearance on every axis.

Read the project README, its `Related:` paths and `parts.md` for what is measured
before touching a number. A number that must move to simplify the form is a question
for the owner, not a draft decision.

## What the redraw is

1. **One cross-section.** Find the part's run: the axis it is longest along, or the axis
   its features already extrude along. Draw its section as one 2D polygon, then round
   every corner alike with `offset(r = r) offset(r = -2 * r) offset(r = r)` (convex and
   concave both), r the part's one edge radius (0.8 is the shop's usual; keep the part's
   own if it has one). `linear_extrude` it along the run. Where the section must change
   along the run, use two or three sections, each run its own length, never a box added
   per revision.
2. **Only the cuts the function needs.** Each cut (a bristle gap, a screw's way, a slot)
   is a clean slot whose 2D outline gets the same rounding, cut through the whole
   section so it leaves no stub, ledge or bite. A cut that leaves a piece under 5 mm,
   or under a third of the run, is a sign the run should stop there instead.
3. **One edge vocabulary.** Every convex edge of one kind (top edges, outer verticals)
   gets the same break: the profile's round. A downward-facing edge takes a 45° chamfer
   (AGENTS.md); that is the one exception, and it is the same 45° everywhere.
4. **No curve meets a face at a sharp edge** unless it is a bore's mouth on the face it
   goes through square. Move the bore, or the face, or round the meeting.
5. **No overrun boxes.** No `- 1` / `+ 1` overruns, `0.01` slivers or mask squares left in
   the source; a cut runs past the body by a clear margin and nothing else does.

Keep the parameters at the top and the `// parts:` line as they were.

## Steps

1. Build the flagged project and copy the `revision debris` lines: they are the list
   the draft must clear.
2. Draft the redraw in a scratch directory outside the repo (`$TMPDIR` or the session
   scratchpad), as a copy of the `.scad` with the module(s) redrawn. Nothing under
   `projects/` changes until the owner says yes.
3. Build the draft there; run `shop.debris.warnings` on its STL. The flagged lines on
   the redrawn part should be gone; anything left is named in the report.
4. Prove the fits: run the project's own tests against the draft (copy them beside it
   with the path pointed at the draft's STL), at minimum the stand-in seating tests and
   `seated_overlap` for any mating pair. A test that fails is reported, not edited.
5. Render before and after side by side, the same camera, the same part, in its
   assembled pose: two `shop.render.render_png` PNGs composed into one image, and the
   rotatable view where the chat can draw it (AGENTS.md, Showing a design). Look at it
   before sending.
6. Report to the owner: the picture, the debris lines cleared, any number that moved
   (none, ideally), the tests run and their result, and what the redraw costs in
   print time or plastic against the original. Then stop.

## On the owner's yes

Apply the draft to the project, rebuild (`shop build projects/<slug>`), run
`uv run pytest -q`, look at the PNG, commit with the owner's words as the reason, and
push to `main` the same turn a print or test is next (AGENTS.md, Repo rules).

## Never

- Change a fit, a clearance, a mating face or a print pose to make the form simpler.
- Commit, push or overwrite the project's model before the owner's yes.
- Add supports, fins or print-stage changes here: that is the print stage's work.
