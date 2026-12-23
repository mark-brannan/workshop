# One-wire bus case

Related: [`firmware/halmet/src/halmet_onewire.h`](https://github.com/mark-brannan/symphony/tree/main/firmware/halmet/src/halmet_onewire.h)

Purpose: a printed case for the pinwheel [one-wire bus board](../one-wire-bus-board/), instead of drilling the bought box in
[one-wire-enclosure](../one-wire-enclosure/). Seven 3.5 mm cables, each with its own strain relief. Indoors and dry: the cable holes are not sealed.

![lid off, and lid lifted](out/one-wire-bus-case_assembled.png)

A tray and a deep lid, 54.4 x 54.4 x 19 mm, split at the cables' centre line. Walls, floor and lid top are 1.2 mm; nothing is thicker than 2.
A light draft part for prototyping at home, not a strong one (owner, 2026-12-22).
With the lid off, every terminal screw, board screw and cable tie is in the open.

## Screws and ties

| Where | Qty | Part |
|---|---|---|
| Board to tray | 2 | M3 x 6 machine screw, head 5.6 or smaller (pan, button, socket) |
| Lid to tray | 2 | M3 x 6 machine screw, any head up to 6.5 |
| Cables | 7 | cable tie, 2.5 wide |

All four are the same screw; M3 x 8 bottoms out in either place. The screws cut their own thread in 2.6 mm holes: no inserts, no nuts.

## Putting it together

1. Screw the board down, MASTER toward the side with one cable notch. Every terminal reads G D V, left to right, seen from outside.
2. Thread a tie through each staple, lay the cable on it with the jacket's end at the staple's inner edge, land the wires, pull the tie tight.
3. Lid on, either way round (half a turn apart).

## Fits

| Pair | Fit | Clearance | If the number is wrong by 1 mm |
|---|---|---|---|
| Board in the tray | on two screws, no edge touches | 14.4 to the walls | nothing |
| Board screws in 2.6 holes | thread cut in plastic, by design | | loose or tight screw: the gauge shows it |
| Lid screws through 3.5 holes | slip | 0.25 a side | gauge |
| Cable (3.5, owner, caliper, approx) in its 4.3 hole | slip; the tie holds it, not the hole | 0.4 a side | a 4.5 cable is pinched by the lid |
| Tongue in the lid's spare notch | slip | 0.25 | an edge to sand |
| Lid over the blocks (10 tall, pencil) | clear | 1 | the lid stands off its rim by whatever is over 11 |
| Pins under the board (3, pencil) | clear | 1 | trim the pins |

Clamp surface: the tray's rim against the lid's rim. The lid's screw posts stop 0.2 short of the tray's.

## Print

`out/one-wire-bus-case_scad.3mf`: `base` and `lid`, both flat side down, as modelled. In the shared ASA profile it slices to 12.7 g, 46 min
(the first draft, with 2 mm walls, was 22.4 g and 67 min).
The case prints without its gauge first (owner, 2026-12-22). The gauge stays ready: `out/one-wire-bus-case_gauge.3mf`, the MASTER corner of both parts, 3.5 g, 25 min.

| Overhang | Rung |
|---|---|
| Staple tunnels, 3.6 wide | nothing: half-round roof |
| Lid screw seats | nothing: 45 degree cone |
