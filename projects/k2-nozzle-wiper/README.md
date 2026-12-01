# K2 nozzle wiper

Purpose: wipe the K2 Plus nozzle across a short sprung PTFE tube over the chute, then through a brass brush past the chute's lip.
This variant drops the silicone. A variant that keeps the silicone beside the brush is not designed yet.

![the part in print pose](out/k2-nozzle-wiper_scad_pv_views.png)

![as installed, with the tube and the brush it holds](out/assembly.png)

Along the wipe, as the stock wiper is laid out (owner): the chute, the tube where the metal blade was, the lip with its two
screws, the brush where the silicone was.

One PETG piece: [Printables 1739044](https://www.printables.com/model/1739044-k2-standard-filament-wiper-mod)
(Paul Dryden, CC BY-NC 4.0, for the standard K2) with its spring and tube holder as published. The tube sits between two
ears on a W spring, an M2 into its bore at each end. What differs from the published part: the slot over the lip is
4.0, and closed over its whole length by one flat deck at the front jaw's top (the published jaws were tied only by an end wall
at each end, one 2 tall and one 4, with the slot open to the top between them); the shelf behind the back jaw gives way to a brush channel; the ears' screw-head recesses are filled, so the M2 heads
sit proud and the bed side is flat. The brush lies along the wipe, uncut,
and slides in from the open end of a 20 long channel. The wall toward the back of the chamber, the side that prints on the bed, is as tall as the deck
for its whole length (owner), 2.4 below the bristle tips, with a 1.0 lip over the head's shoulder. On the front side, where the nozzle comes in on its diagonal, a low wall, 4.0 up from the floor, stands square against the head's side (owner: "a nominal side wall on the other side of the brush to hold it square and true in the channel");
the head's end tucks 1.0 into a pocket in the back jaw's face, whose roof keeps its top edge down. Nothing else holds the head yet: no screw. The head stands 20 out
past the channel. The back jaw is solid from the slot's closed end to the channel floor, no seam where the published jaw ended.

This print is the test and the gauge (owner, 2026-11-30). Held in reserve: a spring more like Bambu's, a different slot
width, different hole spacing.

Mount and tube position are pencil, from the published mesh (`ref_k2_filament_wiper.stl`; its two shells are
`ref_mount.stl` and `ref_spring.stl`).

## Fits, and what a millimetre of error does

| Pair | Fit | Number | If it is off |
|---|---|---|---|
| Slot over the lip | slip, loose; the screws close it | 4.0, pencil (published 3.0 was too narrow) | too wide: nothing. Too narrow: a reprint |
| Mount screws | vertical pills as on the stock wiper: through 3.45 countersunk, self-tapped 2.8, 2.0 of travel | 10 apart (stock K2 Plus wiper's slots: ~10.05, owner), 6.2 below the lip's top, pencil | too short: the part sits where the published holes put it |
| Tube between its ears | held by an M2 in the bore at each end | 16.0 bay, 2.05 holes, as published | loose: one M2 x 20 right through |
| Tube height | sprung against the nozzle | as published: axis 0.8 below the slot's closed end, 10.75 out | the spring takes a millimetre either way |
| Spring's give | published: "initially quite strong", softens after a few prints, 150 hours in PETG; no number | legs 1.45 thick, as published | too stiff: the reserve spring; a reprint |
| Brush head in its channel | slip today; to be held by friction (owner), not designed yet | slot 11.0 x 7.8 for a 10.5 x 7.4 head (owner): 0.25 a side, 0.4 over, pencil | loose: a shim or adhesive. Tight: a reprint |
| Bristle tips | 2.5 above the tube's top, 2.4 above the deck (owner: "at LEAST 2mm higher" than the tube's top) | head 7.4 + bristles 14 (owner, both ~) | low: shim under the head. High: trim the bristles |
| Front jaw's top edge | published; stands 1.3 above the slot's closed end, 0.1 above the tube's top | on the wipe line between tube and brush | the nozzle rubs it: file it down |
| Room past the lip | "there is depth" (owner) | channel floor 17.7 below the slot's closed end; the channel ends 27.8 back from the lip's front face, the uncut brush 48; room back along the wipe unmeasured | under 48: cut the head, the easy cut. Under 28: a reprint with a shorter channel |

The brush head keeps its 40 length: 20 in the channel, 20 standing out. The wipe runs along the 32 long bristle strip.

## Still to do on the printer, after the part fits

The wipe has to reach from the tube to the brush, about 25 across the lip. Which `box.cfg` line that is, and which end
moves, is unread: the two wipe lines are listed below.

Pinning the wipe to the part (owner, 2026-12-01): when the stock wiper comes off for the test print's fit check, park the
cold nozzle at printer (158.5, 374), the wipe's own spot, and read the tip against the bare lip and its two screw holes.
That turns the overlay's anchor (`wipe_overlay.py`, now pencil from photos) into pen. The recorded path itself is in
`../k2-plus-mods/out/2026-12-01-box-nozzle-clean.csv`.

## The fit test (owner, 2026-11-30)

- "I printed it and it broke. I'm not sure if this was a problem with the material (I used ASA-CF) or the nozzle size (unsure) or something with slicer settings (possibly wrong layer heights?)". The job is not in the printer's history. Where it broke: not said.
- On the mount: "I think it was a little off, but the width of the slot that goes over the plastic edge/lip was too narrow, if I remember correctly".
- "the loopy bends (springs) leading to the ptfe tube mount point were weak and we had breakage".
- "in the original design the tube is a very short section that runs perpendicular to the direction of the wipe itself"; "the spring accounts for variation in tube height naturally: the head just gently glanced over the rounded surface of the tube".
- Brushes on hand: "bristles are ~8mm wide by 32mm long, and the head of the brush where the bristles mount is ~40mm long and 10.5mm wide, 7.4mm tall/thick. The bristles extend from the surface of the plastic brush head ~14mm." The head's 40 length is the easy one to cut; height and width are harder.
- The stock wiper from above, along the wipe: "[    0    ][ 1 ][2][ 3 ] where 1 is the thin piece of metal that we are replacing with ptfe tube, 2 is the lip of the chute where the screws go through, 3 is the silicone brush area. And 0 is the open space for the chute."
- On the model of 2026-11-30 (brush beyond the tube): it puts the brush over the chute, "increasing risk of blockage", or the tube outside it; and on its spring: "It was weak before and now is thinner and has potentially less give (unclear)".
- How the brush sits at 3: "Upright, there is depth"; and "I want to also consider a variant of the design that keeps BOTH the brass brush and the silicon piece, vs a variant that drops the silicone piece entirely in favor of the brass brush".
- Next is a design of our own: a PTFE tube with a brass brush, the silicone optional. Widening the wipe move in `box.cfg` is allowed. All numbers pencil; the full part is the first fit test, no gauge and no caliper ask (owner's call).

## The brush's hold, and which way round (owner, 2026-12-01)

- "Ideally there is NO cutting of brush bristles or even the brush head --that's toil. It would be lovely if we can just chop of the handle and insert the brush into a small channel with a friction fit".
- "set screws can come back later (but I think friction is better, or adheseves or shims or something)". The M3 pinch screw is out of the model.
- The part is flipped: it prints on "the side closest to the back of the chamber", and the tall wall is on that side. The nozzle's diagonal into the wipe comes from the front, over the low wall.
- "there seems to be a bit of a slit in that chute's lip where the assembly sits". Not looked at yet.
- An idea, not built: "a design that omits the deck or has a very very minimal deck and then supports it on the other side with a ridge between the walls where the deck could have been (thicker, stronger though)".

## The datum (owner, 2026-12-01)

"the front, right edge of the chute, at the same vertical height as the main edge of both edges of the chute (i.e. not the
level of any hypothetical cutout in the lip)."

Heights are read up from that edge. The model's Z 0, the slot's closed end, sits on it unless the lip is cut down where the
part rests; then the cut's depth is the one offset between them. The one reading that has to be right: the nozzle tip above
that edge. `out/wipe_overlay.png` draws the edge as a white line and the tip as a band.

## What stands highest (owner, 2026-12-01)

"The lip over the chute must NOT be higher than the ptfe tube or the brush bristles. That is the whole function of this
part: the top most 'sticky-outy' bits are the bits that do the wiping --the ptfe tube, the brush."

The brush meets this; the tube does not yet. Heights above the slot's closed end (the chute lip's top):

| | mm |
|---|---|
| Bristle tips | 3.7 |
| Tube ears' tops | 2.6 |
| Deck over the lip, and the brush channel's bed-side wall | 1.3 |
| Tube's top | 1.2 |
| Brush channel's far wall | -13.7 |

Where the nozzle tip stands against these is unmeasured; the overlay assumes 1.2, the tube's top. Pencil, read off the two
photos of the stock wiper on the chute and scaled on its 10.05 screw spacing (2026-12-01): the stock comb's tooth tips
stand 5.5 to 7.5 above the lip's top, which puts the tip about 4 to 7 up, above the bristle tips. One reading settles it:
lip top to nozzle tip, taken with the anchor reading below.

On the brush channel: "I do want a full height wall on the bed side (square/rectangular) for strength"; and of the side
that prints uppermost, "we might need a little bit of a squared corner on the top printed side of the brush, but can wait
to see and maybe do a test fit. It might be just a small lip or overhang anyway".

## The stock K2 Plus wiper (owner, caliper, 2026-11-30)

In [parts.md](../../parts.md). Its chute screw slots read 6.6 inside to inside and "~13.5" outside to outside: ~10.05
centre to centre, which agrees with the published 10.0. The owner's direct centre reading, "~9.5 but I'm less confident".

How it attaches (owner, 2026-11-30): "The face that sits flat against the chute is ~10mm. The *opposite* side of that face
(where the screws enter the slots and the heads of the screws would rest)" is the 20.4 x 9.0 one. Photos: the stock wiper on the
owner's chute ([photos/stock-k2plus-wiper-on-chute.jpg](photos/stock-k2plus-wiper-on-chute.jpg)), and an earlier official
version with threaded holes in place of slots, "a problematic design" Creality retired
([photos/older-official-wiper-threaded-holes.jpg](photos/older-official-wiper-threaded-holes.jpg)). The model's mount is still the
standard K2's and has not been checked against these. Sources the owner pointed to, unread (the wiki needs a browser; MakerWorld
refuses automated fetches): [Creality wiki, K2 Plus nozzle wiper](https://wiki.creality.com/en/k2-flagship-series/k2-plus/nozzle-wiper),
and a PTFE-tube wiper made for the K2 Plus that mounts on the chute without the wings,
[MakerWorld 1325172](https://makerworld.com/en/models/1325172-creality-k2-plus-replacement-nozzle-wiper-updated).

## Read from the printer (2026-11-30)

- The toolhead's height is fixed; the bed moves. A wiper on the frame meets the nozzle at one height, set by the part alone.
- `box.cfg` holds two wipe lines: X135 to X160 at Y378 (`clean_left_pos`, `clean_right_pos`, beside the purge point X133 Y378) and X160 to X170 at Y374 (`clean_pos_left_x`, `clean_pos_right_x`, `clean_pos_middle_y`). Which one runs over the wiper is unread: the move is in compiled code.

## Numbers read from the published mesh (2026-11-29), not from this printer

| Feature | mm |
|---|---|
| Overall | 20.0 along the tube, 21.4 x 28.2 across |
| Shells | mount and spring, overlapping 0.2; one piece once sliced |
| Mount screws | two, 10.0 apart: a 3.25 hole countersunk to 6.5, a 3.0 gap, a 2.8 hole 3.9 deep |
| Mount slot | 3.0 high, 7.8 deep |
| Mount pocket | 17.4 x 11.6 x 1.3 deep |
| Tube bay | 16.0 long; a 2.05 hole and a 5.0 x 1.0 head recess at each end |
| Tube axis to the wall behind it | 1.6: a 4.0 tube presses in 0.4 |
| Tube axis to the pocket's centre | 15.7 |
| Spring legs | 1.45 thick; the two inner ones 3.0 wide, at each end only |

## Print

- PETG, 100 % infill, as the published part was run. The 3MF's saved slicer settings are still the ASA ones: not re-sliced.
- Stands on its end, the tube's axis up, the end that faces the back of the chamber on the bed: the spring bends within its layers, not across them.
- Overhangs: the published part's tube ears exist only at each end, so the upper one starts in mid-air (the W spring's inner
  hairpin and the deck over the slot run the full length here, so they need none). It has a breakaway support modelled in
  (`with_props`), standing on its twin below and stopping one layer short: snap at the top, cut at the foot. Under the upper
  tube ear, a full disc here, seven fins across it, tied by a spine, each
  head widening at 45° to the ear's outline. The fins' feet cross the lower ear's M2 hole (a 2 mm bridge); the screw clears it.
- The brush channel's bed-side wall lies on the bed; the lip stands on it. The far wall is
  uppermost and starts in mid-air over the head's slot: a flat overhang 20 long, 4 out from the floor, and 1.0 on as the roof of the jaw's pocket. Not held yet (owner:
  "Model the part first and then we'll deal with the print mechanics later").
- Left: `shop build` flags that one flat overhang; Orca said "floating cantilever" of the props before the deck (not re-sliced
  since). Fins unproven in print.
- Hardware: two mount screws (M3 self-tapping, length unproven), two M2 x 8 self-tapping or one M2 x 20 for the tube.
- 8.2 cm3, of which 0.23 is fins; the part as used 7.9 (8.2 with a keeper bar standing proud of the jaw; 7.9 with one wall and a rail; 6.2 with the brush across the wipe in a boxed trough; the published part: 4.3).

## Files

- `out/k2-nozzle-wiper_scad.3mf`: one object, `nozzle-wiper`.
