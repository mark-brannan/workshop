# One-wire bus case

Related: [`firmware/halmet/src/halmet_onewire.h`](https://github.com/mark-brannan/symphony/tree/main/firmware/halmet/src/halmet_onewire.h)

Purpose: a printed case for the pinwheel [one-wire bus board](../one-wire-bus-board/), instead of drilling the bought box in
[one-wire-enclosure](../one-wire-enclosure/). Seven 3.5 mm cables, each with its own strain relief. Indoors and dry: the cable holes are not sealed.

![lid off, and lid lifted](out/one-wire-bus-case_assembled.png)

A tray and a deep lid, 56.8 x 56.8 x 21.6 mm, split at the cables' centre line. Walls, floor and lid top are 2 mm.
With the lid off, every terminal screw, board screw and cable tie is in the open.

## Screws and ties

| Where | Qty | Part |
|---|---|---|
| Board to tray | 2 | M3 x 6 machine screw, head 5.6 or smaller (pan, button, socket). M3 x 8 bottoms out |
| Lid to tray | 2 | M3 x 10 machine screw, any head up to 6.5; M3 x 8 also works, M3 x 12 is too long |
| Cables | 7 | cable tie, 2.5 wide |

The screws cut their own thread in 2.6 mm holes: no inserts, no nuts.

## Putting it together

1. Screw the board down, MASTER toward the side marked **M**. G and V are engraved in the tray in front of each terminal, as the board's own letters are under the blocks.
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
| Lid over the blocks (10 tall, pencil) | clear | 2 | nothing, up to 12 tall |
| Pins under the board (3, pencil) | clear | 1 | trim the pins |

Clamp surface: the tray's rim against the lid's rim. The lid's screw posts stop 0.2 short of the tray's.

## Print

`out/one-wire-bus-case_scad.3mf`: `base` and `lid`, both flat side down, as modelled. In the shared ASA profile it slices to 22.4 g, 1 h 7 min.
Gauge first: `out/one-wire-bus-case_gauge.3mf`, the MASTER corner of both parts, 6.0 g, 31 min. It tries both board screws, one lid screw,
the cable hole, a staple and the tongue.

| Overhang | Rung |
|---|---|
| Staple tunnels, 3.6 wide | nothing: half-round roof |
| Lid screw seats | nothing: 45 degree cone |
