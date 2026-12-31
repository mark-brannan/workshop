# DIN-rail bench stand

Purpose: a desk "mini rack" for the bench: PSUs, buck/boost, a Pi or ESP32 on breakouts, a V/A meter, within reach.
Several stands sit side by side. Each stand is two of these end brackets and four TS35 rails cut to length:
two across the sloped face, one flat on the foot in front, and one flat at the back under the face for AC gear
(a small PSU, mains terminals, relays), out of reach from the front.

The construction is Szmalu's [DIN Rail Stand KIT](https://www.thingiverse.com/thing:3609072) (CC BY-NC), which holds one rail:
an A-frame end bracket, a thick plate of thin ladder bars, the rail passing through a slot of its own section.
Its top, above the crossbar, is the original's profile cut from its mesh and used as is (`szmalu_top.scad`, CC BY-NC, attribution above); below that, this one is scaled up to hold four rails.

Prototype, not printed. Nothing here is measured.

![profile beside the original](out/din-rail-bench-stand_vs_original.png)
![assembly](out/din-rail-bench-stand_assembly.png)

`view="assembly"` stands two brackets up with 300 mm rails and orange module envelopes (60 tall, 45 deep); the back rail's are red (55 deep).
Front of the desk is +X (right in the side view).

## Sizes

| Size | Value | Source |
|---|---|---|
| Rail | TS35, 35 × 7.5 | standard |
| Face slope | 60° above the desk | guess |
| Tier pitch, along the face | 70 | 60 module + 10 wiring room; guess |
| Module envelope | 60 tall, 45 deep from the rail base; 55 on the back rail | guesses: the small boards planned, not 90 standard DIN gear |
| Face angle and top | 60°, the top and its rail as the original's, unchanged | the original |
| Tier 1 | 106.5 along the face from its foot, high enough that the back (AC) rail's modules clear it by 10 | the model; the test holds 10 |
| Back (AC) rail | flat, its block flush with the back post, never behind it | Solace |
| Flat rail | 108.5 from the back; the face runs into its holder, as the original's face runs through its holders | the model |
| Gap, tier 1 envelope to flat-rail envelope | ≥ 10 (test) | guess |
| Plate, across the rail | 20 | the original's, unscaled |
| Bars | post, face, crossbar and diagonal solid 3 mm; the foot a 10 mm ladder, two 3 mm strips and a 4 mm slot | the original's (Light), measured off its mesh |
| Rail holder | the original's, lifted from its top rail at every seat: two hooks round the lips, the channel open between, no screw | the original |
| Bracing | the original's top and crossbar; a 3 mm diagonal from below tier 1's centre to the back rail's holder, a triangle with face and foot, as the Pro's diagonal | the original; the diagonal's ends are ours |
| Footprint, side | 154 deep × 180 tall (the original: 130 × 90) | the model |
| Bracket volume | 80 cm³ each | the model |

## How a rail is held

As the original holds its rails: the rail slides through a slot of its own section in the original's holder,
two hooks round its lips with the channel open between. Nothing pins it lengthwise but the slot's grip, as in the original.

Modules clip onto the rail between the brackets, so they only need room from each other, not from the frame.

## Mains inlet bracket

**This part carries mains voltage. It is a pencil draft: not printed, not wired, no inlet chosen.**

`part-inlet.scad` is one end bracket with a closed box on it for a C14 inlet with fuse and switch, in the back post above
the back rail, facing back. It replaces the stand's left end, seen from the front; the other end is the plain bracket.
It fits that end only: at the right end the same print would put the box inside, over the rails.

![the stand with the inlet, from behind and from the front](out/din-rail-bench-stand_inlet_stand.png)
![the box, from behind and from inside](out/din-rail-bench-stand_inlet_box.png)
![lid off](out/din-rail-bench-stand_inlet_open.png)
![inside the box](out/din-rail-bench-stand_inlet_inside.png)
![side view with sizes](out/din-rail-bench-stand_side.png)

- The bracket is 55 thick at the box and 20 elsewhere, plus a 3 mm lid on the stand's outer end. The box takes no rail length.
- The inlet goes in from behind and is held by two screws. Two screws out and it draws straight back, the stand whole.
  Four screws take the lid off, from the outer end, to reach the wires.
- The cord to the back rail leaves through a cord gland in the box's inner wall, between the back rail's modules and the flat rail's.
  The gland is the strain relief.
- The frame's diagonal stops at the box and goes on below it: whole, it stood right behind the inlet's tabs. The box's walls and floor carry across.
- The box keeps 3.5 off the back rail's holder, so its hooks still flex.
- With the lid on, a 1 mm ball cannot reach the inlet's tabs from outside; a test looks for a way in, and finds one with the lid off.

### Sizes to measure

All pencil. They are together in `model.scad` under "MEASURE HERE"; the box follows from them, and the model stops
with a message where a size no longer fits. The inlet's part number, or a caliper on the part, settles all but the gland.

| Size | Drawn | Source | A wrong guess costs |
|---|---|---|---|
| Cutout | 47 × 27.5 | the first brief's guess, room to spare | 1 over: an edge to file; 1 under: a gap the flange covers |
| Screws, centre to centre | 40 | agent, from memory of common modules | a reprint |
| Flange | 52 × 50 over the ears | agent's guess | a flange past the box's edge, or a reprint |
| Depth behind the panel | 30 body + 10 tabs | agent's guess | nothing up to about 46 in all; past that the gland and front wall move |
| Cord gland | PG11: hole 18.6, nut 24, head 22 long | hole as on [`workshop-relay-box`](../workshop-relay-box/), also pencil; the rest guessed | a hole to ream, or a washer |

### Fits

| Pair | Fit | Clearance |
|---|---|---|
| Inlet body in the cutout | slip | in the cutout's own size, pencil |
| Lid lip and tongue in the box | slip, loose | 0.3 a side, pencil |
| Lid on the box | clamped at the box's rim; the lip ends 3 inside and touches nothing | |
| M3 self-tapping screws | 2.6 pilot, 3.4 in the lid | pencil, as `workshop-relay-box` |

### Before it is ever wired, a person checks

- Earth: continuous from the inlet's earth tab to every metal rail and to the supply's earth.
- The fuse: rated for the cord, the switch and the load, and in the live wire.
- The plastic: its flame rating. Ordinary ASA and PETG filament is not rated for holding live parts.
- Every tab: a fully insulated connector, crimped, that stays on when pulled.
- The gland: grips the actual cord's jacket, and a hard pull moves nothing inside.
- The lid and the inlet: screwed down, nothing live to be touched, no wire pinched under the lip.

### Printing it

Flat, outer end up, 55 tall; the lid lies beside it, outer face down. Nothing hangs: the cutout is open to the box's open side,
and a tongue on the lid closes it. The two 2.6 mm holes for the inlet's screws lie on their side and print bare.
No gauge yet: the size to prove first is the cutout with its two screw holes, once the inlet is in hand.

## How it prints

Flat, as modelled, 20 mm tall; every wall is vertical, so no overhangs. The rail slots and ladder slot run straight through.

Print the gauge first (`out/din-rail-bench-stand_gauge.3mf`, 5.5 cm³): one rail holder, 10 tall, a strut under it.
Slide a rail offcut through and feel the grip before the brackets.

## Open

- The holder's grip on a rail in PETG: unmeasured; the gauge settles it.
