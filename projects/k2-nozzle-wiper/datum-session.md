# Datum session: where the chute's edge is, and where the nozzle is against it

For the agent working with the owner at the printer. The owner sets the pace: one state, one ask, one number at a time.
Their words go into [README.md](README.md) as said, dated; a feel is not rounded into a number.

The datum (owner, 2026-12-01): "the front, right edge of the chute, at the same vertical height as the main edge of both
edges of the chute (i.e. not the level of any hypothetical cutout in the lip)." On the cutout: "I am almost certain that
it does have such an offset ... but I think it is a few mm only".

## What the session is for

| Reading | Why | How |
|---|---|---|
| **Nozzle tip above the chute's main top edge** | the one that has to be right: the tube and bristles are set from it. Today's value is a photo guess, 4 to 7 | bare nozzle over the main edge, the gap filled with feelers, drill shanks or a caliper |
| Datum corner in machine X, Y | pins the recorded wipe path to the part (`wipe_overlay.py`, `ANCHOR_*`) | needle in the nozzle, sighted over the corner |
| The cutout: its two ends along the lip, and its depth below the main edge | the model's zero rests there, not on the main edge | needle over each end for Y; caliper depth rod for depth |
| The two screw holes: Y of each, height below the main edge | model has 10 apart, 6.2 down, both pencil | needle over each centre; caliper |
| Lip thickness | slot is 4.0, pencil | caliper |

## Before the owner reaches in

1. Check the printer is idle (`uv run python -m shop.printer`): no job, heaters off, nozzle cold. Heating and fan tests may
   have been running; ask before ending anything.
2. Home all axes. Creality's screen refuses jogs until it has; jogs go over the API instead (below).
3. Drop the bed well clear: the toolhead's height is fixed, the bed is what moves.
4. Move the head out of the way of the rear left chute, somewhere mid-bed and right of it, **not** the front corner at zero.
5. Lights on and left on. The light's command on this printer is unread: find it in `printer.cfg` first.
6. Keep the steppers holding for the whole session so the position survives. If they drop, home again before any reading.
7. Say "clear to reach in", and send nothing until the owner says the stock wiper is off. The owner takes it off by its
   two screws.

## Jogging

- `shop.printer.api("/printer/gcode/script", {"script": ...})` sends a line. Relative moves: `G91`, one `G1` on one axis,
  `G90`. Slow feed.
- Say the move before sending it ("X +0.1") and wait for the owner's go while their hands are near the head.
- Steps the owner can ask for by size: 10, 1, 0.1, 0.05. After each, read the position back and say it.
- The wipe's own spot is (158.5, 374); the circles are centred X163 and X167 at Y374. The chute is toward lower X.
- The owner may fit a needle in the nozzle tip to sight with, silicone boot off. Height readings are to the bare tip, not
  the needle.
- If the owner would rather jog by hand, find what the screen wants first and say so; don't fight it mid-session.

## Photos

Boot off, with the needle and without. Square on from the front at lip height with a scale in frame, from above, and
along the lip from the side. At each of: the datum corner, (158.5, 374), X163 and X167. Into `photos/`, dated names.

## Then

1. A test fit, if a print is in hand. There is no separate gauge: the full part is the fit test (owner, 2026-11-30). With it
   on and pushed down, the gap from its flat deck to the nozzle tip is a second reading of the height; the deck is 1.3 above
   the model's zero.
2. The owner fits a new stock wiper; the one on the printer is "absolutely trashed".
3. Write the numbers into the README as pen, set `ANCHOR_*` and `TIP_*` in `wipe_overlay.py`, re-render, push to `main`.
4. Only if the owner asks: try `clean_pos_right_x` 170 to 178 in `box.cfg` and record `BOX_NOZZLE_CLEAN` with
   `../k2-plus-mods/record_toolhead.py`, to see where the circles go.
