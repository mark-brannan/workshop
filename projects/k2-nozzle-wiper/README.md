# K2 nozzle wiper

Purpose: wipe the K2 Plus nozzle across a short sprung PTFE tube over the chute, then through a brass brush past the chute's lip.
This variant drops the silicone. A variant that keeps the silicone beside the brush is not designed yet.
Reference photos (the Bambu wiper, the inside of the machine): [photos/INDEX.md](photos/INDEX.md).

## Frame

The model's zero is the datum (owner, 2026-12-01; "zero it please", owner, 2026-12-06): the top outside corner of the chute wall at the forward wall's end, at the chute's main edge, not the recess floor. Its axes are the K2 Plus machine's: +X outward from the chute, +Y toward the back of the chamber, Z up. Machine X, Y = model X, Y + (159.2, 366.8).

Every installed output (`part` = assembly, wiper, cartridge, brush_cartridge, chute, tube, brush) and every position set in `model.scad` (`nozzle_z`, `tube_x`, `tube_alt_x`) is in this frame. Inside, `model.scad` draws in a construction frame and turns it once (`to_datum()`): construction X along the chute wall from the part's front end, Y chute-ward, Z 0 the recess floor. "The X 0 end", "the X 20 end" and coordinates in dated entries below are in that construction frame; the datum there is X -0.2, Y -4.0, Z 3.1.

![the part in print pose](out/k2-nozzle-wiper_scad_pv_views.png)

## Spec: where the tube's crown sits (invariant)

Invariant (owner, 2026-12-06): the PTFE tube's crown stands exactly where the crown of the stock wiper's silver scraper stood, fixed to the datum. It moves only when the owner remeasures; the design works around it, never the reverse.

**The crown sits inside the chute**: over the chute's opening, where the purge falls, about 5.9 mm past the chute wall's inner face. Not over the wall, and not outside the chute.

### Words, defined once

- **The chute wall**: the wall the wiper clamps over, "a little over 3.5" thick (owner, dial calipers, 2026-11-30); 3.6 is used below. Its outer face looks away from the chute; its inner face looks into it.
- **Chute-ward**: from the datum toward the chute and into it, across the wall and past its inner face, over the opening the purge falls through.
- **Outward**: the opposite way, away from the chute, toward the stock wiper's wings and comb.
- **The scraper**: the "huge piece of silver metal folded back on itself" (owner, 2026-12-06), called the "blade" in earlier entries and parts.md. **Its crown** is "the highest point in the curve, towards the middle biased slightly on the chuteward side" (owner). The "crest of the metal ridge/blade" in the 2026-12-01 readings is the same point.
- **The datum** (owner, 2026-12-01): "the front, right edge of the chute, at the same vertical height as the main edge of both edges of the chute (i.e. not the level of any hypothetical cutout in the lip)". This is the chute wall's top outside corner at the main edge's height, machine X159.2, Y366.8, and the model's origin. The model's axes run the machine's (## Frame), so chute-ward is machine and model −X, and model Z 0 is the main edge's height.

### Where the crown is

| | From the datum | Machine | Model |
|---|---|---|---|
| Across | 9.5 chute-ward: across the 3.6 wall, then 5.9 further, inside the chute | X149.7 | X −9.5 |
| Height of the crown itself, the part resting in the recess (its lowest setting) | 1.7 over the main edge | | Z 1.7 (tube axis Z −0.3) |
| Along | the wipe lines Y374 and Y378, 2 each way | crown clear between its ears over Y372 to 380 | Y 5.2 to 13.2 |

### Where the numbers come from

- **Across, from the owner's words** (2026-12-01, parts.md): "The crest of the metal ridge/blade (silver) is about 10mm in front of the face that the screw heads rest against". The agent reads "in front of" as chute-ward and takes off the body, "the thin metal plate forming the body", which "appears to be 0.5mm thick": 10 − 0.5 = 9.5.
- **Across, checked on the photo** (2026-12-06): the owner marked the scraper in the photo below. In it, chute-ward is to the **left** and outward to the **right**. Black line: the scraper's chute-ward edge. Red vertical line: its edge on the screw side. Grey tick on the red horizontal line: the owner's estimate of the crown. The second copy adds the agent's marks. The datum is the green vertical line, at the wing's chute-ward edge, where the outer plate lies against the chute wall's outer face (the photo looks along the wall, so the datum corner and that face share one line); the wing spans the owner's 8.0 mm, giving 82.5 px/mm. The crown reads **10.6 chute-ward** of the datum, ±15% for perspective, which agrees with 9.5. The comb's outer end reads 7.5 outward.
- **Height** is built up from the recess floor, 3.1 below the main edge (a photo read): body 0.5, rubber pad "~2.9mm thick", then "the blade rises ~1.4mm above that". That puts the crown 1.7 over the main edge. The owner's marked photo agrees to within its perspective.

![the owner's marks on the stock scraper: black, its chute-ward edge; red, its screw-side edge; grey tick, the crown](photos/stock-scraper-crown-marked-2026-12-06.jpg)

![the same photo with the datum (green) placed from the owner's 8.0 mm wing reading, and the crown 10.6 chute-ward of it (magenta)](photos/stock-scraper-crown-datum-2026-12-06.jpg)

![as installed, with the tube and the brush it holds](out/assembly.png)

Along the wipe, as the stock wiper is laid out (owner): the chute, the tube where the metal blade was, the lip with its two
screws, the brush where the silicone was.

One PETG piece: [Printables 1739044](https://www.printables.com/model/1739044-k2-standard-filament-wiper-mod)
(Paul Dryden, CC BY-NC 4.0, for the standard K2) with its spring and tube holder as published. The tube sits between two
ears on a W spring, an M2 into its bore at each end. What differs from the published part: the slot over the lip is
4.0, and closed over its whole length by one flat deck at the front jaw's top (the published jaws were tied only by an end wall
at each end, one 2 tall and one 4, with the slot open to the top between them); the shelf behind the back jaw gives way to a brush channel; the ears' screw-head recesses are filled, so the M2 heads
sit proud and the bed side is flat. The brush lies along the wipe, uncut, on a floor the head's whole length (40.4), its near end butting the back jaw's flat
face. The first 20 from the jaw is floor only: each mount screw sits on a top corner of the head's end, so the screws go in before
the brush, with a clear way in for screw and driver. Over the far 20 a wall each long side, the same on both, with a lip 1.25 over the head's
shoulder, as thick as the walls, 2.0 (owner, 2026-12-01: lips to wall thickness, overhang "increase just a little bit", was 0.8 thick and 1.0 over; squared, symmetric; the long fins removed, then teeny breakaway corbels at 45° under each lip, owner 2026-12-01: "less for me to scrape away and less surface area that risks getting scarred"). The far end is open so
the head slides in; friction holds it: no screw, no pocket. The head is sized for the thinner reading, 7.0, so the bristle tips
stand 2.0 over the tube's top (2.4 if it is 7.4).

This print is the test and the gauge (owner, 2026-11-30). Held in reserve: a spring more like Bambu's, a different slot
width, different hole spacing.

Bambu-style spring and tube, the owner's pictures of 2026-12-01: `photos/bambu-*`.

Mount and tube position are pencil, from the published mesh (`ref_k2_filament_wiper.stl`; its two shells are
`ref_mount.stl` and `ref_spring.stl`).

## Fits, and what a millimetre of error does

| Pair | Fit | Number | If it is off |
|---|---|---|---|
| Slot over the lip | slip; the screws clamp the back jaw to the wall's face, the slot's spare stays open on the chute side | 4.0, pen (owner, 2026-12-01): the comb's 4.0 slot is a slip fit over the wall and the 3.5 splays; dial calipers "a little over 3.5"; 7.0 was "too wide, by far", published 3.0 too narrow | too wide: nothing. Too narrow: a reprint, and the wall gauge says by how much |
| Slot over the chute's forward wall | close (owner, 2026-12-09: "a close fit (for plastic and 3d prints)"); flagged: a transition fit if the wall runs over 3.5 | 3.7 for a wall "~3 to 3.5mm (hard to measure)": 0.2 at 3.5. Pencil; was 4.0 | tight: file the gusset's face. Loose: nothing, the screws hold the part |
| Spring cartridge on the front jaw | slip along a 45° rail on the seat across the jaw's foot (owner, 2026-12-04: the flat spring is the winner); its back 0.2 off the jaw's chute face; it slides on from the X 20 end. No end stop yet (owner's call): the chute's forward wall stops the X 0 end at 0.2 | rail clearance 0.2, pencil | tight: sand the rail's lean; loose: it rattles, a reprint of the spring alone |
| Mount screws | vertical pills, 3.8 across, countersunk; axes from 4.0 to 11.5 below the slot's closed end (7.5 of travel); the head face between them is flat (the millimetre scale cut there is gone, owner, 2026-12-09). The front jaw's self-tapped 2.8 pills are kept for a chute without inserts | 10 apart (stock slots ~10.05, owner); holes guessed 6.1 ± 0.7 below the edge, 7.0 ± 0.9 below the slot's closed end with the tube on the nozzle | the travel covers 3 below the guess and 4.5 above |
| Tube between its ears | held by an M2 in the bore at each end | 16.0 bay, 2.05 holes, as published | loose: one M2 x 20 right through |
| Tube height | sprung against the nozzle, set by touch | top 4.8 resting on the lip (`tube_z` 1.7 over the main edge, + `recess_depth` 3.1 to the recess floor; measured on the built tube), the published 1.2 raised 3.55; 6.0 more up the screws' pills | the travel and the spring take it |
| Spring's give | published: "initially quite strong", softens after a few prints, 150 hours in PETG; no number | legs 1.45 thick, as published | too stiff: the reserve spring; a reprint |
| Brush head in its channel | friction: a light press at the head's two top long edges, by design (owner, 2026-12-03: 11.0 x 7.8 printed "too loose of a slip fit") | slot 10.7 x 7.5 for a 10.5 x 7.0 to 7.4 head: 0.1 a side, 0.1 to 0.5 over; a 0.5 chamfer at 45° under each lip presses a 7.4 head's edges 0.2 and just meets a 7.0 one; lips 1.35 over, the gap between them the bristles' 8.0. Pencil | loose: a shim. Tight: the head will not slide in, a reprint; the chamfer is the first thing to shave |
| Brush cartridge on the screw wall | slip, along the 45° rail at the wall's foot, its lip under the rail's lean | 0.2 on every face (`rail_clear`, `dt_clear`, pencil) | tight: it will not slide, the rail gauge says first. Loose: it rocks; friction and the nozzle's push are all that hold it down |
| Bristle tips | 2.0 above the tube's top, 3.7 above the deck (owner: "at LEAST 2mm higher" than the tube's top); they ride up with the part | head 7.4 + bristles 14 (owner, both ~) | low: shim under the head. High: trim the bristles |
| Front jaw's top edge | published; stands 1.3 above the slot's closed end, 3.7 under the tube's top | on the wipe line between tube and brush | nothing: the nozzle clears it |
| Room past the lip | "there is depth" (owner) | channel floor 14.4 below the slot's closed end; the channel ends 27.8 back from the lip's front face, the uncut brush 48; room back along the wipe unmeasured | under 48: cut the head, the easy cut. Under 28: a reprint with a shorter channel |

The bare mount's tube ears (`part-bare.scad`) are trimmed flat on the S's back, X -7.5, and its front, X -11.5 (2026-12-23), 1.0 left beside the M2 on each side, so they
stand 1.5 off the inner plate's face; the 0.15 rub accepted earlier (owner, 2026-12-07) is gone.

### The bare mount's S on a flared-tail dovetail (2026-12-07)

![section at Y 10: the L's foot, its tail in the S's base](out/bare-s-dovetail.png)

Option A (owner, 2026-12-07: "Let's go with A for now"): the inner plate is a backwards L. Its foot runs chute-ward to X -7.5,
Z -12.25 to -21.56, and ends in a flared tail 2.0 deep: neck 3.0 at the foot, tip 5.31, flanks 30° off X. The S's base,
X -11.5 to -7.5 and the same 9.31 tall, holds the socket. The S slides on along Y, no end stop. Limbs, base and ears all end
on X -7.5 and on X -11.5, so the S lies flat on either face; it prints on its front, the socket up.

The current S again since 2026-12-22 (owner: the cleat on "the ptfe tube holder" "was bad", where "the earlier dovetail did" work). In section, on the models: the cleat's S comes off up and chute-ward at 45°, or slides off along Y, only gravity and friction holding it (straight up stops after 0.2); the dovetail's comes off only along Y. No print of a cleat S is on record, and the dovetail S overlaps the 2026-12-13 cleat mount by 196 mm3, so it cannot seat there: a mount and its S are printed together, on one plate.

From 2026-12-13 to 2026-12-22 the S hung on a cleat (owner: "do it", for "similarity in fitment of the parts"), kept as `spring_joint = "cleat"`: main's C on the bare,
the brush holder's cleat on the inner plate's chute face, the S's foot hung on it over a shelf, the S where A had it. It slides on
along Y. Its foot reaches past its back to the plate, so it does not lie flat on its back and has no print pose. The 3D view's "S on a cleat (before)" tab.

| Pair | Fit | Number | If it is off |
|---|---|---|---|
| S's back on the foot's end face | full contact, the clamp face (owner: "two mating surfaces making full contact"): the nozzle's push toward the plate lands here | 0 by design | fat faces: the tail binds in Z first; sand the S's back |
| Tail in the S's socket | slip on the flanks and the tip; the flare takes the wipe's pull chute-ward after 0.4 of play | 0.2 square to each face, pencil; 30° from best-practices.md, pencil | tight: sand the flanks. Loose: it rattles chute-ward up to the flare |
| Room under the foot | the foot's bottom at Z -21.56, 2.4 under the old shelf's -19.15 | chute depth there unmeasured | if the chute's floor or a rib meets it, a reprint with the base shorter |

The tip clears by 0.2 rather than touching, so the stack keeps one clamp face (an agent's call; the brief said flanks only).

No gauge of this joint exists yet; the rail gauge proves only the brush side now.

### The bare mount's print poses (2026-12-07)

![the S on its front, the mount on its end](out/k2-nozzle-wiper_bare-print_pv_views.png)

`part-bare-print.scad`, `out/k2-nozzle-wiper_bare-print.3mf`: both turned, no props, each in a modelled brim (6 out, two layers, 0.1 off the part) round the hull of its shadow on the bed, so it spans the S's folds and the mount's slot over the chute wall instead of filling them; Orca's brim off. ASA, 0.20 Strength: 4.21 g, 29 min.

| Part | Pose | Why |
|---|---|---|
| Mount | on its Y 0 end, 20 tall | every profile (tail, rail, shelf, deck) is flat in each layer, and the joints' necks don't cross layers |
| S | on its front, X -11.5, the socket open upward (owner, 2026-12-23: printed on its back, "the dovetail overhanging did not come out too nice") | the socket's floor is solid layers and its flanks lean in 30° off vertical; the ears' fronts are cut flat for it. The clamp face is now the top face |
| Brush holder | turned 45° about Y, X toward Z, on the edge where its back meets its floor, sunk 0.3 for a 0.6 flat (2026-12-08, agent's pose after the 2026-12-06 confidence plate's tilted cartridge, which stood on its fins and finished) | every square face lies at exactly 45° and the cleat pocket's 45° faces stand vertical: nothing steeper than 45°, no bridge. Layers cross the cleat's neck on the diagonal ("useful for strength", 2026-12-03) |

| Overhang | Rung | Held by |
|---|---|---|
| Mount: the screw slots' roofs, 5.1 flat across a 2.0 plate (the tap pilots' 1.1) | 1 | bare; a rough roof, filed if the screw drags |
| Mount: tipping, 20 tall on a 6.5 mean foot | 3 | the modelled brim; it grips the deck's top, the shelf's end, the foot and the tail |
| S: the M2 holes' roofs, 2.05 round | 1 | bare |

Since 2026-12-08 the plate holds the mount and the brush holder; the S is off it, unchanged since its print. `plates/k2-wiper-bare.plate`: ASA, 0.20 Strength, the settings of the 2026-12-08 print, 6.88 g, 41 min 30 s, no Orca warnings. Layers: [out/bare-print-slice.png](out/bare-print-slice.png).

| Holder face | Rung | Held by |
|---|---|---|
| Every square face, at 45° | 1 | bare |
| Tipping: 35 tall on a 0.6 line, centre of mass 4.1 out toward the cradle and 15.4 up | 3 | fins 1.6 thick (four lines) at 5 and 10 under the cradle's floor and at 4 under its back, a 0.2 gap and one-layer ribs (0.6 x 0.5, five to seven each), all on one two-layer sheet 5 wide, 0.1 off the part: a stance of 14, the tip rule's 35 / 2.5. Agent's numbers, pencil |
| The cleat hook's head, flat over its notch at print Z 31.86 (owner, 2026-12-12: "a simple fin, one line thick probably, to protect the hanging edge. It goes inside the part, from flat layer to hanging layer") | 3 | one fin a line (0.45) thick on the notch floor under the head's free edge, a layer short of the head; the rest of the head bridges 2.0 to the notch's 45° wall. Fused to the floor, so it is part of the holder's object, cut off there: by the owner's word a departure from "a support stays apart" (AGENTS.md, Derived prints) |
| The hook band's far end, its wings past the cradle's walls (2026-12-12) | 3 | a fin at 15 out, Y 0.3 to 19.7, ribbed every 3.5 |

Fins and sheet 0.61 cm3 (measured, the mesh); the holder 3.37 cm3. Ribs nub the cradle's underside and the back's outer face: file flush where the back meets the plate.

The tube holder alone, `part-s-print.scad`, plate `k2-wiper-tube-holder` (2026-12-23): the same pose and brim, ASA 1.33 g, 16m17s (the slicer's estimate), for a mount with the dovetail (the 2026-12-13 mount has the cleat instead and does not take it). The mount and its tail are unchanged. The whole plate `k2-wiper-bare` with the turned S: ASA 9.11 g, 47m58s. Neither printed.

The S's socket mouth is on top, off the bed: elephant's foot no longer reaches the neck's slip.

### The bare mount's brush holder (2026-12-07)

![section at Y 10 and through a cradle wall](out/bare-brush-holder.png)

The brush head's end touches the screw plate's outer face (X 2.0), over the M3 heads flush in their countersinks; the bristle
tips stand 2.0 over the tube's crown (Z 3.7; 5.0 rubbed the hotend body, 2026-12-08). The holder is `model.scad`'s cradle (the same slot, lips and chamfers) on the brush
cartridge's 45° rail: the same profile, size and slip, turned to face out from the screw plate's foot, so the rail gauge proves
it. It slides on along Y, no end stop, as the S does. The head rests on the rail's top, then on a 2.0 floor past the
shelf. The screw plate now runs down to its shelf, foot at Z -21.8 (the S's side is at -21.56). 3.0 cm3.

The high grip (owner, 2026-12-08: installed, the brush "still sagging a little low"; "a dovetail similar to the spring, but then put that dove tail a higher point", the cradle "up alongside the bristles a little further to hold them in and brace itself"). Agent's reading of the sag, not measured: the low hook was the holder's only grip, about 5 from the edge it tips over, with 0.2 slip, under a 40 reach. Now a flared tenon on the screw plate's outer face (the spring tail's 30° flanks, neck 2.0, 1.8 out, middle Z -3.6), between the countersinks (Y 8.7 to 11.7) and above the head, sits in a socket the holder's full width, 0.2 slip; a block over the head's near end carries the socket and holds the head down; the walls rise 2.0 thick beside the bristles to Z -0.5, 2.2 under the tube's crown and 4.2 under the tips. The holder still slides on along Y. 4.3 cm3 (was 3.0). All pencil; not printed.

The French cleat (owner, 2026-12-08: "strong cleats/dovetails and minimizing brush distance from the chute"; covering the screws acceptable). In place of the three short tenons, one strip the mount's full 20 on the screw plate's outer face, Z -5.1 to -1.1: 2.0 at its root, its top a 45° bevel rising 3.0 out to its outer edge (2.0 until 2026-12-15, when the printed holder "didn't hold and it droops down worse than before": "not enough overlapping surface on the upper cleats", owner). The holder's block over the head's near end hangs on it, the brush where it was: a tongue in the pocket between the bevel and the plate, a 1.5 neck over the strip, a 1.4 front down past it. It goes on and off diagonally, up and out along the bevel; it no longer slides along Y. The strip's underside stays over a driver on the M3 heads at their slots' top ends (a Ø3 shank clears it by 0.45); a head goes in with the mount raised 1.3 or more in its slots. `joint = "dovetail"` draws the tenons, the second tab of the 3D view.

The brush side made stouter (owner, 2026-12-22: "the brush part wasn't working or holding well either (and something broke at one point because it was weak)"; "Build it"). All pencil, from the models, not printed:

| | Printed 2026-12-13 | Drawn 2026-12-15, never sliced | 2026-12-22 |
|---|---|---|---|
| Top cleat's overlap | 2.0 | 3.0 | 3.0 |
| Wall in front of the cleat, which takes the brush's whole pull | 1.2 | 1.2 | 3.2 |
| The mount's cleat at its root | 2.05 | 1.05 | 1.45, and a 1.0 flat under it |
| Slip per face, both cleats | 0.2 | 0.2 | 0.1 |
| Sag the slip allows at the brush's far end, ~36 out | 1.7 | 1.6 | 0.8 |
| Screw heads | none allowed proud | pockets closed at the sides | a groove open at both Y ends |
| The slot's inside corners under the deck | square | square | 0.8 fillets |

- On this holder, the one before the lower cleat was flipped, the two cleats lean opposite ways, so it comes off along Y only: "up and out along both", in the 2026-12-12 entry below, is wrong. Today's holder does come off up and out along both leans.
- The screw slots' top end is lower, centre Z -8.85 (was -7.05): 3.3 of travel, was 5.1. The countersinks ran up behind the cleat, so mid-length the strip did not touch the plate, and no head could seat up there under it anyway. With the mount at its drawn height the holes are guessed near -9.2 (6.1 ± 0.7 below the recess floor, the agent's reading), so check the head seats.
- The groove: 1.85 deep over the heads' whole travel, room for a stock M3 button head (1.65 tall, 5.7 across). A proud head at the top of its slot still meets the mount's own cleat, and the brush head's end still butts the heads.
- The fillets are where the inner plate "broke off due to a thin/weak joint near the top \"deck\"" (owner, of an earlier print); the plate and deck are still 2.0 thick. They hang above the chute wall's top, in the 1.1 between it and the deck (a photo read).
- Plate `k2-wiper-bare`, sliced 2026-12-22 with the 2026-12-13 print's settings: the mount, the holder and the S, ASA 9.82 g, 52m06s (the slicer's estimate; the 2026-12-13 plate's 46m07s printed in 33 min).
- 0.1 slip may be tight in ASA: sand the cleats' faces, never force the holder on. Too loose: it sags as before.

The lower cleat flipped (owner, 2026-12-22: "flip the lower cleat and build it. I want no play"). It leans away from the plate, as the upper one does. Rolling clockwise about the upper cleat swings the holder's foot toward the plate; the old lean pushed the foot the same way, the new one pushes it back. Its middle at the foot is 3.9 out, was 5.9, so the lip outside it is 2.3 to 4.3 thick. All pencil, not printed.

- Slip is 0.05 on the faces that stop the brush rolling down: the holder's back on the plate, the upper cleat's top, the lower one's underside. 0.1 on the rest, so the weight lands on the upper cleat before the shelf. The fit to match: the lower cleat alone, drawn at 0.2, printed as "a good slip/transition fit with a small amount of friction" (owner, 2026-12-22). Tight: sand those two slopes, never force it. Too tight is sanded, too loose is a reprint.
- Clockwise play, calculated on the section, rigid: 0.5°, was 1.4°. Fall at the brush's far end: 0.15 under its weight, was 0.4.
- The groove for the screw heads stops 1.95 short of the front, so that end bears on the plate its whole height (owner, 2026-12-22, of the material removed: "a little too much, too aggressive"). The holder goes on from the front only. The solid end also stands under the upper cleat's foot, which stops it climbing out along the two leans.
- In print, the flat over the lower cleat's way (print Z 19.3) stands on the fin at 19.1 out, moved from 18.8, under its free edge.
- Plate `k2-wiper-bare`, sliced 2026-12-22 with the last print's settings: ASA 9.90 g, 52m11s (the slicer's estimate).
- Entries round this one that say the two cleats lean opposite ways, or that the groove is open at both ends, describe the holder before this.

The holder shorter, its bristle walls cut back (owner, 2026-12-22: "reducing the size of the brush holder to reduce material use"; "Half (or less) of the top that covers bristles, but probably keep more of the lower level that has the lip over the head of the brush"; "let's do B"). All pencil, not printed.

![today's holder, A, and B, the one built](out/bare-holder-shorter.png)

| | Before | Now |
|---|---|---|
| Lower level (floor, side walls, lip), out from the plate | 30 | 25 |
| Walls beside the bristles | full height for all 30 | full height to 7, then 45° down to the lip at 15.9 |
| Weight (calculated, the mesh) | 4.3 g | 3.2 g |
| Sag at the bristles' far end, from the head's 0.1 to 0.5 slack in its slot alone (calculated) | 0.1 to 0.6 | 0.15 to 0.7 |
| Load on the lips (calculated) | 1 | 1.2 times |

- Cleats, screw-head recesses and the block over the head's near end are unchanged.
- In print it stands 32 tall, was 35, on four fins, was five: the tall ones follow the cleat end down 3.5, and the one 10 out is gone, the hook band's fin now 11.5 out in its place. Print heights and fin places in the entries below are the longer holder's.
- Plate `k2-wiper-bare`, sliced 2026-12-22 with the last print's settings: ASA 9.13 g, 48m09s (the slicer's estimate; was 10.60 g, 52m24s). Read layer by layer: no layer of the holder starts in mid-air.

The upper cleat a parallelogram, uncut, and more holder over it (owner, 2026-12-22: "it should be like the bottom cleat with parallel faces on top and bottom"; "TIGHT FIT"; "I want the yellow part (potentially) to be reinforced"; "Build it"). All pencil, not printed.

![section through the built parts: the mount, the brush holder, the screw heads](out/bare-profile.png)

| | Before | Now |
|---|---|---|
| Holder over the cleat's point | 1.5 | 2.8: its top 0.5 higher, Z 1.1, the cleat 0.6 lower |
| Its resistance to bending there (thickness squared, calculated) | 1 | 3.4 times |
| The upper cleat's underside | 45°, then a flat 1.0 out from the plate | one 45° face, parallel to its top, sharp at the plate |
| The upper cleat at its root on the plate | 4.9, cut by an arch over each head and over the bristles | 3.0 (Z -4.7 to -7.7), uncut its whole length |
| Gap in both cleats' slots, at the holder's back and floor | 0.05 and 0.1 | none, by design |
| Bristles start, out from the plate | 2.65 | 3.05, just past the cleat |

- Both cleats' faces lean the same way, so the holder goes on and off along them, down and in at 45°. That way its recesses pass heads standing 1.65 proud with the screws in (tested on the meshes). Sideways, the heads stop it.
- Nothing but weight and friction stops it lifting off up and out along the leans; the solid front end that did is gone with the flat it stood under. The wipe pushes down and along, not that way.
- No gap means the printed faces interfere by what the print adds: sand the slopes until it seats, never force it.
- Plate `k2-wiper-bare`, sliced 2026-12-22 with the last print's settings: ASA 10.60 g, 52m24s (the slicer's estimate). Read layer by layer: no layer of the holder starts in mid-air. Not printed.
- Where the entries below give 0.05, 0.1, an arch, a fillet, or a holder that comes off sideways only, this one replaces them.

The holder's back flat (owner, 2026-12-22: "FLATTEN The front face of the ... brush holder"; "round out only a very very small rounded recess for the screw heads"). It lies on the plate its whole width, from the upper cleat's pocket down to its foot; the channel for the heads is gone. All pencil, not printed.

![the holder alone, on the mount, and its flat face](out/bare-holder-flat-face.png)

- One recess a head: the head's own dome and 0.2 round it, 1.85 deep, at Z -9.2, where the holes are guessed. A head more than 0.2 above or below that meets the holder.
- Where the entry below gives the channel, the stop or 1.9, this one replaces it.

Round M3 heads and a deep upper cleat (owner, 2026-12-22: "I want to have rounded M3 heads in the model and design around adding a small clearance for those rounded heads"; "I want a strong cleat, even if it means doing something different with the screws"). All pencil, not printed.

![sections at three places along the mount: before above, redrawn below](out/bare-round-heads-section.png)

| | Before | Now |
|---|---|---|
| Screw head in the model | countersunk, flush | round: 5.7 across, 1.65 tall, on the plate's flat face, no countersink |
| The upper cleat's root, 0.06 off the plate | 1.5 its whole length | 4.9 clear of the screws, 3.1 beside one, 2.3 over one |
| Its resistance to bending there, both strips (section modulus, calculated 0.4 off the plate) | 6.4 mm3 | 21.1 mm3 |
| The corner between its bevel and the plate | sharp | 0.4 fillet, and at its foot |
| The brush head's end | on the plate | 1.9 off it, on a stop in the holder, 0.25 over the round heads |

- An arch in the cleat, 0.4 clear round the head and open outward over the slot's whole travel, lets a head go straight in and turn before the holder slides on. The slots are where they were.
- The bristles start 1.9 farther from the tube. The lower cleat's lean, the 0.05 on the bearing faces and the holder's solid front end are unchanged.
- The holder's pocket is deeper to match; the wall in front of it is still 3.2.
- In print, the fin inside the pocket is 3.4 tall, was 2.1, under the same flat.
- The holes' height is still a guess (near Z -9.2, 0.35 below the slots' top): a hole higher than -8.85 seats the mount lower than drawn.
- Entries round this one that say the heads are flush, or that the brush head's end touches the plate, describe the mount before this.

The screw heads "stick out too much" (owner, 2026-12-15): the holder's end plate has a pocket in its back over each head, the slot's whole travel, up into the cleat's pocket, 1.85 deep and 6.5 across: room for a stock M3 button head (1.65 tall, 5.7 across) standing on the face. Replaced by the groove above. Pencil; how far the heads really stand out is not measured. A head proud of the face at the top of its slot still meets the mount's own cleat strip, and the brush head's end still butts the heads.

Agent's statics on the single-cleat holder of 2026-12-08 (a rigid 2D calculation, weight ignored, not a test): a 45° cleat holds by gravity and friction. A downward push on the bristles' far half would roll that holder off a frictionless one; at ASA's sliding friction (0.55, pencil) it holds with about twice the friction it needs for a push at the far end. Today's lower cleat stops the roll by its shape.

Two cleats, top and bottom (owner, 2026-12-12: "It should have two"; of a leg in a pocket, a heel behind an upturned L and the 2026-12-07 low hook, the owner chose the low hook). The flat shelf under the cradle gives way to the 2026-12-07 shelf and 45° rail at the screw plate's foot, its foot level with the chute side's (Z -21.56), the rail's top the head's underside (Z -17.3); the holder carries the hook band again, the mount's full 20, its lip under the rail's lean. The rail's lean is parallel to the top cleat's bevel, so the holder still comes off up and out along both, or slides off along Y. Mount 2775 mm3, holder 3413 mm3. Pencil, not printed.

In print, the cleat hook's head (print Z 31.86, flat over its notch) stands on one fin a line thick inside the part, from the notch floor to a layer under the head's free edge, either side of the bristles' cut (owner, 2026-12-12; the first try, a stub tied to the bed by posts, was "stupid": "There's no reason for them to touch the bed"). It is fused to the floor, so the knife cut is there. A fifth fin at 15 out, Y 0.3 to 19.7, holds the hook band's far end, whose wings past the cradle's walls otherwise start in mid-air. Plate `k2-wiper-bare`: 8.26 g, 46m07s with the S's shelf and cleat (8.31 g, 46m12s on its tail). Orca calls the holder "floating": it stands on rib-held fins.


| Pair | Fit | Number | If it is off |
|---|---|---|---|
| Holder on the French cleat | interference, by design (owner, 2026-12-22: "TIGHT FIT"); the brush's weight and the nozzle's push slide the tongue down the 45° bevel toward the plate | 0 on every face, pencil | tight: sand the slopes. Loose: it sags, ~1.6 at the brush's far end with 0.2 |
| Round M3 heads under the holder and the brush | clear of the holder and the brush; the upper cleat makes no way for them (owner, 2026-12-22) | 0.2 all round, pencil: the ISO 7380 size, the owner's screws not measured | a taller head, or one off Z -9.2 by more than 0.2, stops the holder seating: file its recess, or a reprint |

| Pair | Fit | Number | If it is off |
|---|---|---|---|
| Brush head in the holder | friction at the head's top long edges, as `model.scad`'s cradle | slot 10.7 x 7.5, pencil | loose: a shim. Tight: shave the chamfers |
| Holder on the screw plate's rail | interference, by design, as the upper cleat; its lip under the lean stops the foot swinging toward the plate | 0 on every face, pencil | tight: sand the lean. Loose: it rocks; friction and the nozzle's push hold it |
| Bristle tips | 2.0 over the crown with the 7.0 head | head 7.0 to 7.4 + bristles 14 (owner, both ~) | a 7.4 head: 2.4. Still on the hotend body: trim the bristles |
| Room under the screw plate | the shelf's foot at Z -21.8, 9.8 out from the plate | pencil: `model.scad`'s foot at -18.5 was confirmed | the foot is 0.2 lower than the -18.5 confirmed 2026-12-04 (model Z -18.7, datum -21.8; measured): nothing to the fit unless the chute's outside meets that 0.2, then a reprint with the shelf shallower (pencil) |

Flagged, the slot over the lip: it could land in a transition fit. The comb proved 4.0 on a slot 3 thick; the part's is
20 long and 7.8 deep, over a wall that may bulge at its inserts. Snug: file the front jaw's slot face. Stuck: 4.5 and a reprint.

The brush head keeps its 40 length: 20 in the channel, 20 standing out. The wipe runs along the 32 long bristle strip.

## Still to do on the printer, after the part fits

The wipe has to reach from the tube to the brush, about 22 across the lip. Which `box.cfg` line that is, and which end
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

## The stock wiper on the chute (owner, 2026-12-01)

- "As best I can tell, the assembly rests on a cut out down from the lips top edge (datum) in addition to the screws."
- "The crest of the metal ridge/blade (silver) is about 10mm in front of the face that the screw heads rest against."
- Blade crest above the top of the thin black metal plate the comb is fixed to: "between ~4 or 4.5 mm", chained: rubber pad ~2.9 thick (blade bedding), blade ~1.4 above it; the plate "appears to be 0.5mm thick, so that's 4.5 to 5mm above our datum, minus the depth of the hypothetical cut out that the assembly rests on".
- Against the model (agent's reading): measured from the same resting surface, the stock blade's crest stands 4.5 to 5.0 and this tube's top 5.0 at its lowest setting, so the tube starts level with the blade it replaces and slides up from there. The 10 mm offset is not yet compared with the tube's place: which face "in front" counts from is unread.
- Compared, 2026-12-04 (agent, from the pen datum X159.2 at the wall's outer face; chute toward lower X): the screw heads rest outboard of the wall (photos), so the blade crest is at X149.2 + t, t the stock body's thickness under the heads, recorded nowhere found (repo, branches, state repo, this Mac's transcripts); the photos all look along machine X, so none shows it. The crest also lies chute-ward of the wall's inner face, X155.7: so X149.2 to 155.7. The model's tube crowns: X144.2 (`jaw`), 147.2 (`lean`), 143.7 (`up`), every one at least 2.0 further into the chute than the blade can be. Heights agree (crest 1.4 to 1.9 over the main edge, tube 1.9). `wipe_overlay.py`'s anchor (X158.5 at model Y 0) predates the datum, which puts model Y 0 at X155.2.

## What still comes from the standard K2 (2026-12-01)

Heights are above the chute's main top edge. K2 Plus evidence is the owner's calipers (parts.md) and the front photo
(`photos/2026-12-01-nozzle-at-158.5-374-front.jpg`), read by the agent, pencil.

| In the model, from the published mesh | K2 Plus evidence |
|---|---|
| Screw holes 6.25 below the lip's top | photo, scaled on the 10.05 spacing: 6.7 as it reads, about 6.1 with the camera's upward look taken off. 6.4 ± 0.8 |
| Screw spacing 10.0 | 10.05, owner caliper |
| Countersunk self-tappers through the lip into the front jaw | stock: M3, 2.0 hex key (Creality). A copper-coloured ring shows round each head in the owner's photo. Early chutes had a thin wall with through holes and a wiper with threaded holes; newer ones a thicker wall with "nut inserts molded into the chute" and, on the owner's, a slotted wiper |
| The slot's closed end rests on the lip's top | unproven: the 3.0 slot never went on; the cut-out is unmeasured |
| The tube's place across the lip | blade crest "about 10mm in front" of the screw-head face; not compared |

The photo looks up from below: the comb's short teeth to a slot's top end read 9.4 on it against the caliper's 8. Heights
read off it for anything behind the bracket's face run high by up to about 1: the nozzle tip is 5.0 to 6.0, not 6.0, and
the short teeth's tips 4.9 to 5.5 (caliper: 11.6 above the screw axis, the screws at their slots' bottom ends in the photo).

Screws against the brush head: the head's top is 11.5 below the nozzle tip (0.5 + 2.0 - 14), so -6.5 to -5.5; the screw
axes are at -6.4 ± 0.8. Across, the axes are 5.0 either side of centre and the head's sides 5.25. Each screw sits on a top
corner of the head's end; for the head to pass under the screw heads it would have to drop 3 to 5.

## The test print of 2026-12-01: what it reads (owner: make it a gauge)

No measuring asked for; the print carries its own scales.

| Feature | What it tells |
|---|---|
| Wall gauge, a flat comb: slots 3.0 to 7.5 in steps of 0.5, the cut corner at the 3.0 end | the narrowest slot that slides over the chute wall where the wiper sits is the wall's thickness; a slot that stops short of its 12 depth has met something on the wall's face |
| Scale between the screw pills | where the screw heads' centres sit with the tube just touching the nozzle; pushed down onto the wall, the same scale reads the holes' depth below the edge, less any cut-out |
| Slot 7.0 | the spare on the chute side, seen from above, is 7.0 less the wall |
| Clear run | whether a driver reaches both screws with the brush out |

From public K2 Plus sources (read 2026-12-01): [Creality's wiper page](https://wiki.creality.com/en/k2-flagship-series/k2-plus/nozzle-wiper)
and its video give 2 x M3 with a 2.0 hex key, and set height by bringing the nozzle onto the spring plate, then tightening.
[MakerWorld 1325172](https://makerworld.com/en/models/1325172-creality-k2-plus-replacement-nozzle-wiper-updated) is a remix
"to fit the thicker wall" that reuses the original screws. No source states the wall's thickness or the holes' depth.

## The wall gauge, felt (owner, 2026-12-01)

"I can feel that the width of the chute wall where the assembly attaches is closest to the 3rd slot, but the 2nd slot is
pretty close too...just not quite." The comb's slots run 3.0, 3.5, 4.0 ... 7.5 from the cut-corner end, so the 3rd is 4.0
and the 2nd 3.5. Pencil, a feel: the wall is a little over 3.5 and about 4.0, and the 7.0 slot has about 3 spare, which the
screws take up. The agent's read, not the owner's number: about 3.8.

## The test fit on the chute (owner, 2026-12-01)

"I've done some test fits of the part and the brush and chute. I did not test fit the screw holes because I dropped a
screw, and our width is far off on the chute wall thickness." The stock wiper is off. Which way the width is off, and by
how much, is not said yet: the comb felt 4.0 and the slot is 7.0.

Tried: the part on the lip, the brush in its channel, the two together. Not tried: the screws, the driver's reach, the
tube, the nozzle against either.

The slot (owner, later the same day): "too wide, by far." The comb, again: "the third size (starting from smallest) fit
the best (slip fit), with the 2nd being close but not quite and probably splaying the gauge slightly. Part of that width
is possible heat insert screw threads. My dial calipers give me a little over 3.5 mm there." Pen: the wall where the part
pinches it is a little over 3.5, and a printed 4.0 slot slips over it. For reference, not used by this design: "The chute
wall to the side of that is 2.5mm and the forward chute wall is ~3 to 3.5mm (hard to measure)".

On the brush's hold: "the brush friction fit feels pretty good, but the fins are adding friction as much as the actual
measurement/width (a guess)". Pencil, a feel: the 11.0 x 7.8 channel is not proven by this hold.

On the supports under the tube's ears: "The fins/supports around the area holding the ptfe tube are excessive. Full
stop."; "it would have been better to print that totally unsupported in my opinion (and have drips/defects) than what we
have now: I can't get the supports out without likely damaging the whole part". The seven fins and their spine are
still in the printed part. The next print carries none there.

The agent's read of the owner's photos (`photos/2026-12-01-testfit-01` to `-11`), pencil:

| Photo | Reads |
|---|---|
| [01](photos/2026-12-01-testfit-01-brush-in-channel.jpg) | the uncut head sits in the channel, handle still on |
| [02](photos/2026-12-01-testfit-02-on-lip-side.jpg), 03 | the head's end meets the back jaw; the bristle tips stand highest, over the tube ears |
| 02, 03 | bristles 14 long set the scale; the tips then read 5 to 6 over the deck (model 5.7) |
| 02, 03, [11](photos/2026-12-01-testfit-11-no-brush-side.jpg) | a slot with a metal pin in the back panel, just under the channel's floor: unread |
| 04, 05 | nothing in view stops the uncut brush along the wipe; the handle hangs free |
| [08](photos/2026-12-01-testfit-08-screw-pills.jpg), 07, 09 | brass shows through both screw pills at once, the part resting on the lip |
| all | the wall's thickness can't be read: the lip is hidden inside the slot |

## The front end, past the chute's forward wall (owner, 2026-12-01, open)

The part sits in a recess in the lip, below the lip on both sides: "the assembly sits just below the datum". Asked for:

- The deck "simply a rectangle", flat on top, with "some change to account for the wall below it as well as the recess".
- A gusset between the deck and the screw wall, on the chute's outside face, "as wide and tall as both walls allow".
- The screw wall carried "past the corner and perhaps even wrap around with the gusset depending on the space and how it meets the deck".
- The gap for the forward wall: its width, ~3 to 3.5 (owner, 2026-11-30, "hard to measure"), plus slip.
- A reference, "not something to fully mimic": b7662e9, with a beam over the slot at the front end only.
- Next: model the chute from what is known (lip, recess, forward wall) and seat the part on it before changing the front end.

Built, 2026-12-01 (owner: "The deck should raise to the height of the wall. The deck should be slotted near the chute lip that cuts through it. Optionally, me might have a mounded portion of the deck that arches up, a little like a mountain pushed up by a fault line, at the part of the deck going over that front wall."):

| | Built | Whose |
|---|---|---|
| Deck | one flat rectangle, its top at the chute's main edge, 3.1 over the cut-out's floor (was 2.0); 32.9 x 11.7, its chute-side edge at the front jaw's chute face (was 2.0 in from the slot) | owner; 3.1 is the photo read; the edge at the jaw's face the agent's, pencil, so the mound lands on deck all the way across |
| Slot for the forward wall | 4.0 wide at the front end, through the deck, open to the chute side | owner; 4.0 is the wall's 3.5 and 0.5 slip, pencil |
| Mound | a ridge over the slot the deck's whole width, to the front jaw's chute face (owner), crown 4.4: 0.3 clear of the wall's top, 1.0 thick, ramped at 45° both ways, and at 45° down over the screw wall from the lip's line (owner, 2026-12-01: "stop where the screw wall begins, or taper down ... to match the other sides"; taper chosen) | owner's option, built; the numbers the agent's, pencil |
| Gusset | upright against the screw wall, on the forward wall's outside face, across the lip's line (the orientation of 1dccb77): a triangle, its long edge from the deck's top at the chute-side edge (the front jaw's chute face) down to the screw wall's bottom; 6.0 across, 21.8 tall (measured on the built wiper, 2026-12-12), 2.0 along the lip (owner, 2026-12-01: thin everything for consistency; was 3.8 like the screw wall); its face whole against the forward wall's outside face, no cut-back (owner: "There should be no gap between any surface of the chute, near the datum and the part") | owner: "Locate the point on the top of the deck, at the furthest forward edge (closest to ptfe tube in X) ... trace an edge down to the bottom of the screw wall". The flat plate (7ecb605) and the 6-deep wall (33c3c37) were misreadings |
| Screw wall | carried 6.0 past the front end outside the lip's line (owner: "past the datum, past the vertical corner's edge"), its whole height, 18.7 below the floor (16.0 until 2026-12-04) | whole height the agent's reading of "the bottom of the screw wall", pencil; was 6 |

Axes: the model's are the printer's (Frame, above). The owner's X and Y are the printer's.

Screw wall, gusset, mound and front jaw are one shape round the post, as the jaws are round the lip. Near the datum the part's walls lie on the chute's on all three planes; the only openings are the slots for the lip and the forward wall, and their slip (0.3 gusset to forward wall, 0.2 front end to forward wall, 0.3 mound to its top). Supports and print orientation are set aside for now (owner): the gusset's face is a flat overhang on the part's end as printed, nothing holds it up yet. With `with_mound=false` nothing joins it to the front jaw.

Flagged: the screw wall and gusset now reach 6.0 past the front end and 18.7 below the cut-out's floor, into room outside the chute that is unread. `shop build` flags that face: a flat overhang, 5.3 unsupported.

The mound's crown, 4.4, is 0.6 under the tube's top and 2.0 under the ears' tops; it lies past the tube's end, 7 from the nearer recorded wipe line (model Y 7.2, machine Y374). Flagged: the nozzle's diagonal into the wipe is unread against it.

## The chute stand-in (agent, 2026-12-01, every number pencil)

![the part seated on the chute stand-in](out/seated.png)

`chute_standin()` in `model.scad`, drawn from what is known and nothing else. `part="chute"` builds it alone; `with_chute=true` adds it to the assembly.

| Piece | Drawn | From |
|---|---|---|
| Lip the jaws pinch | 3.6 thick, its outer face against the back jaw | owner, dial calipers: "a little over 3.5 mm" |
| Cut-out the part rests in | floor at the model's Z -3.1, 3.1 below the main edge, 20.4 long, the 20.0 part midway | photo reads (Datum session) |
| Forward wall, the post its corner | 3.5 thick, to the main edge, its outer face in line with the lip's, run 26 into the chute | owner: "~3 to 3.5mm (hard to measure)"; the run is drawn, not read |
| Lip past the step | to the main edge, 10 drawn | photo read |
| Inserts | 4.8 and 14.8 past the post's cut-out side, 3.9 below the floor | photo reads |

Not drawn, unknown: the lip's corner radii, anything outside the chute past the forward wall, the chute's other walls, the slit in the lip, the slot with the metal pin.

What seating the part on it shows (agent's read):

| | |
|---|---|
| Forward wall | clears: 0.2 to the part's front end, 0.3 to the gusset past it and to the mound over it, the screw wall passing outside it |
| Deck against the main edge | interim part: the deck's top was 2.0, the main edge 3.1. Now the deck's top is at the main edge |
| Slot's closed end | the published fillet on the back jaw's side (0.3 across, 0.5 down) meets a lip drawn square-cornered: the part rides up to 0.5 high, or 0.3 off the jaw, unless the lip's corner is rounded. Flagged |
| Screws | an M3 at each insert passes its pill with the part on the floor, at the pill's top end: the travel left is upward only, which is the way the part slides. Along the lip the inserts read 0.4 off the pills' centres, all of the pill's 0.4 side play |

## The datum (owner, 2026-12-01)

"the front, right edge of the chute, at the same vertical height as the main edge of both edges of the chute (i.e. not the
level of any hypothetical cutout in the lip)."

Heights are read up from that edge, the model's Z 0. The slot's closed end rests on the recess floor, 3.1 below it (a photo
read), the one offset between them. The one reading that has to be right: the nozzle tip above
that edge. `out/wipe_overlay.png` draws the edge as a white line and the tip as a band.

## What stands highest (owner, 2026-12-01)

"The lip over the chute must NOT be higher than the ptfe tube or the brush bristles. That is the whole function of this
part: the top most 'sticky-outy' bits are the bits that do the wiping --the ptfe tube, the brush."

Owner, 2026-12-03, on a tube clip running the tube's length: "a fundamental flaw, not a mistake we should repeat. We MUST have
the crown of the ptfe tube clear of the spring and holder. it MUST be positioned so that the nozzle can wipe on the ptfe tube
along and not the model." The tube is held at its ends only; its ears stand off the nozzle's line.

Heights above the chute lip's top, the part resting on it (its lowest setting). The three top rows are measured on the built meshes, 2026-12-12 (the brush's, the spring cartridge's and the tube's tops, datum Z + 3.1, the recess floor); the mound's 4.4 and the deck's 3.1 were re-read on the built wiper the same way. The rows from the brush channel down are the 2026-12-01 design's and have not been remeasured since the brush moved onto its cradle:

| | mm |
|---|---|
| Bristle tips | 6.8 |
| Tube ears' tops, full discs | 6.15 |
| Tube's top | 4.8 |
| The mound over the forward wall's slot, past the tube's end | 4.4 |
| Deck over the lip, at the chute's main edge | 3.1 |
| The brush channel's bed-side wall | 1.3 |
| The spring's root on the front jaw's chute face | -7.2 |
| Brush channel's far wall | -10.4 |

The spring, its ears and the tube are the published ones raised 3.55 up the front jaw's chute face (`rise`, as built); the W's section is
unchanged, its root grows from the same face. The ears are full 6.7 discs, 2.3 round the M2 hole, standing 1.4 over the tube's top (owner, 2026-12-01: full rings).
Agent's estimate, pencil: the nozzle passes 3 or more from either ear on every recorded wipe line; the toolhead's
silicone boot likely brushes the ear tops (boot underside 1.7 over the tip, a photo read, against the ears' 1.4).
The reading that settles it: how far the tip stands below the boot. 2.4 or more clears; 1.9 or less rubs.

The nozzle height, 2026-12-01: a photo read, pencil, scaled on the 10.05 screw spacing at the wipe spot. The tip stands
about 6.0 above the lip's top, the stock comb's teeth tips 6.4, the toolhead's silicone boot underside 7.7. It can't be
measured, so the part sets it by touch, as Creality's stock wiper does: it rests on the lip at the lowest setting (tube top
5.0), slides up to 6 mm by touch until the tube rubs the cold nozzle lightly, then the screws are tightened. At the photo
read, expect about 1 mm up. The bristles ride up with it: at the photo read the part stands 1.5 up, tips at 8.5, about 0.8
over the boot's underside at 7.7. The bristles will brush the boot; flagged for the owner.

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

- Sliced 2026-12-01 in ASA with the saved K2 Plus settings (0.20 Strength, borrowed from k2-spool-holder-mount): 52 min, 10.8 g, wiper and wall gauge together (the 7.0 slot's part, as printed: 54 min, 11.1 g). The published part was run in PETG at 100 % infill.
- Three parts and a fin (owner, 2026-12-03: the tilted print's fins went to spaghetti and the jaw end printed rough; "model it and just try it"). The mount and the brush cartridge print as installed, feet on the bed: the mount's deck is a 4.0 bridge over the lip's slot and the mound's ceiling a 4.0 bridge over the forward wall's slot (`shop build` flags both, rung 1, unprinted); the brush cartridge's lips overhang 0.85 past their chamfers. The spring cartridge prints on its end, its ear fin beside it. The tilted pose and its three fins are gone; they are in git before this change.
- The brush cartridge (owner, 2026-12-03: "a reverse dovetail ... wrapping its arms around", as the spring cartridge does; tool-less): the cradle, two full-height ears flaring out to the screw wall's ends, and an arm at each end in a dovetail notch in the wall's outer face, the spring's section (`dt_*`) turned to face out. It slides down from above and stands on a 2.0 floor left under each notch: the nozzle's push down lands there, the wipe's pull and the brush's lean on the dovetails. Off, the screws are in the open. The screw wall is carried 1.5 past X 20 so the notch there leaves 1.8 beside the pill (pencil: the room beside the chute is unread). One gauge proves both cartridges' dovetail: `part-gauge-dovetail.scad`, a socket and a key.
- Overhangs: the published part's tube ears exist only at each end, so the upper one starts in mid-air (the W spring's inner
  hairpin and the deck over the slot run the full length here, so they need none). It prints bare, with no support under it
  (owner, 2026-12-01, in The test fit on the chute): a flat shelf 2.0 thick, about 3.4 out from the wall behind the tube and
  7.2 across, 19 mm2 with nothing under it. Drips and defects there are expected. `shop build` flags it: 3.2 and 2.8
  unsupported, one end free.
- The cradle's lips lean 45° in the tilted pose: no corbels or fins under them (removed 2026-12-02). The cartridge's M2 pilot is round again (was a teardrop). At the jaw the cradle's walls flare out to just outside the screws' countersinks (X 1.5 and 18.5 at the jaw's face, back into the walls 8 out), 3.5 tall from the underside: any taller covers the countersink's foot at the pills' low end (owner, 2026-12-03, asked at about half the cradle). Hard outside edges are rounded 1.0: the cradle's long edges, the screw wall's outer corners, the deck's top edges; the lips' inner top edges 0.6.
- Left: `shop build` flags the two self-tapped pills, 6 long now: each has a flat ceiling 3 out in print. A roof there would
  take away the face the screw bites; raised with the owner. Orca said "floating cantilever" of the props before the deck (not re-sliced
  since).
- The spring cartridge (owner, 2026-12-01: the spring and tube holder a separate part, after the Bambu stock spring): the spring, its ears and the tube where they were, on a 2.5 plate against the front jaw's chute face, with a 1.3 step to installed Z -10 over the root's fillet. It wraps the jaw (owner, 2026-12-03: "the spring go around that piece, as if it is the big, wide dovetail and the joint can use the full width"): an arm at each end slides down a dovetail notch in the jaw's end, a 1.6 web across the jaw's face ties them the jaw's whole height (0.8 clear of the W), and the cartridge's rim lands on a 2.5 seat across the jaw's foot, on the mount (installed Z -16 to -13.5); the whole cartridge stands 0.2 off the jaw. The nozzle's push down on the tube lands on the seat; the wipe's pull off the face lands on the dovetails. No pins, no screw: friction holds it up. The arms lie inside the jaw's 20, flush with its ends, because the forward wall stands 0.2 off the X 0 end (the agent's call, owner's yes 2026-12-03). Section at installed Z -14, from above, chute side up: [out/cartridge-dovetail-section.png](out/cartridge-dovetail-section.png). It prints on its end beside the wiper, the spring's whole section in every layer; `shop build` says it may tip (20 tall on a 6 foot): brim. The one-piece part is tag `k2-nozzle-wiper-one-piece`. 5.6 cm3 wiper, 2.1 cm3 cartridge.
- The cartridge's X 20 arm on its end, rung 3: its slanted face, the face the dovetail bears on, is its underside, lowest at the free tip, so it starts in mid-air (first print 2026-12-03: malformed, it would not hold). Three 1.0 fins across the arm stand a 0.2 gap over the X 0 arm and touch the slanted face at three ribs each; the face bridges about 6 between them. A one-layer brim, 5 wide, 0.1 off the foot, only outside the foot's hull, so none runs into the W's slots (owner, 2026-12-03); Orca's own brim off. `part-spring.scad` prints the spring cartridge alone: `out/k2-nozzle-wiper_spring.3mf`, objects `spring-cartridge` (fins included: they stand on the part, and Orca refuses a separate object with an empty first layer) and `brim-spring`. 2.86 g ASA, 35 min. The X 0 arm, on the bed, prints whole.
- Hardware: two M3 countersunk machine screws for the chute's inserts, x 6 (x 8 if the inserts run deep); the stock button heads would stand proud under the brush. Two M2 x 8 self-tapping or one M2 x 20 for the tube. The cartridge needs none.
- 7.4 cm3 with the lips 2.0 thick and 1.25 over, the fins gone and the mound tapered over the screw wall (owner, 2026-12-01). 7.5 cm3 with the cradle's walls, its floor and the gusset all 2.0 (owner, 2026-12-01: thin everything for consistency; were 4.5, 2.5 and 3.8). The cradle is now 15.0 wide, centred on the head's slot, so in print its bed-side wall stands 2.5 off the bed on the back jaw: `shop build` flags a 40.4 flat overhang there, left while the print orientation is reworked (owner). 9.5 cm3 with the gusset from the deck's edge to the screw wall's bottom (9.0 with the deck at the main edge, the slotted front end and its mound; 8.5 with the 2.0 deck and the 3 x 3 gusset; 8.0 before that), fins included; the part as used 7.8 (7.9 with the spring at the published height; 8.2 with a keeper bar standing proud of the jaw; 7.9 with one wall and a rail; 6.2 with the brush across the wipe in a boxed trough; the published part: 4.3).

- Spring test plate (owner, 2026-12-03: both on one plate), `part-gauge-springs.scad`: two spring cartridges that slide along the lip onto one rail, and the mount between the jaw's ends carrying it. The rail is a ridge on a deeper seat, leaning 45° toward the jaw, undercut on that side only: the cartridge's lip sits under the lean, its back against the jaw's face. A dovetail undercut both ways starts a lip in mid-air on the mount or on A. Every part prints bare. A: a flat S in the tube's plane, printed on its back, both ears standing up from it; the tube on an M2 at each end. B: the early curve (one 0.9 leaf, one R6 bend) on its end; the tube in a trough the whole length, 60° each side of the bottom at the middle, rising on a parabola whose slope runs from flat to 45° (owner) to a clip that wraps 115° over the last 3 at the top end; the bed end a full ring 3 long, closed by a 1.0 wall with an M2 hole (screw optional), so it cannot pop out (owner); the tube 19 long; B has a one-layer brim outside its foot's hull. The crown is clear of both between the ears. 5.73 g ASA, 46 min. Rail clearance 0.2, the clip's snap 0.28 on a 4.0 tube, the S's stiffness: pencil.

- The flat spring in the main build (owner, 2026-12-04: the curved spring B failed in print; the flat style "is the winner", "very, very springy though (maybe too springy) but we can play with that at another time"). The mount carries the rail; the front jaw's end notches are gone, so the jaw beside the self-tapped pills is whole again. The spring prints on its back, ears up, no brim (a fin under its lip since, Supports): 1.16 cm3. The mount 3.72 cm3. The W cartridge's notes below are history.
- The brush cartridge on two 45° end rails (owner, 2026-12-04: B, both rails kept, "cut the middle"): a shelf and rail at the screw wall's foot beyond each of the cradle's walls, a hook block over each; the shelf and rail are cut through the whole cartridge, so it slides on from the X 21.5 end over the right rail to the left. The wall's notches and the ears are gone. The cradle has no floor for its first 10 from the wall (the cut), and on the bed its near end and blocks start 2.7 up: a fin holds it (Supports). Mount 4.53 cm3.
- The brush shelf runs the screw wall's whole length, under the cradle too (owner, 2026-12-04); the rails stop at the cradle's walls. The head rests on the shelf's top for its first 10, then on the cradle's floor, flush with it: both 0.5 higher than before, so the bristle tips stand 2.5 over the tube (2.9 with the 7.4 head). Lowering the shelf 0.5 on both sides would bring that back to 2.0. Mount 4.90 cm3.
- The foot 2.5 lower on both sides, installed Z -18.5 (owner, 2026-12-04: "lower the bottom plates for both sides", the room below the foot confirmed): the brush rail now runs the screw wall's whole length, and the head rests right on its top, installed Z -14.0, so the tips are back at 2.0 over the tube. Under the cradle the cartridge holds by its lip under the rail's lean; past the cradle's walls, by its full hook band. On the spring side the rail block drops 2.4 and the S takes a fourth bar (`s_bars`, was 3): 4.0 of travel, a longer spring. The S's top bar, ears and tube stand where they were. Mount 5.46 cm3, spring 1.58 cm3.
- Open (owner, 2026-12-04): the flat spring gives down and away from the chute plate, but its back sits 0.2 off the jaw's face, so a push toward the plate has no give except down the tube's round crown.
- The flat spring turned round, two options (owner, 2026-12-04: both, to see the difference), `spring_style` in `model.scad`; the main plate keeps `jaw`. Both put the S on the rail block's far side, 5.4 clear of the jaw behind it, so it can give toward the plate. `lean`: the ears lean back in, tube axis 8.0 out from the jaw's root line (was 11.0), its ear 0.4 off the deck's trim. `up`: the ears in the S's own slab, cut to its 4.0 (a 0.98 ring round the M2, `up_ear_w`, pencil), tube axis 11.5, over the S. Both lie on the S's far face, flat: `part-spring-ab.scad`, `out/k2-nozzle-wiper_spring-ab.3mf` (`spring-lean`, `spring-up`). Not yet made.
- The tube at the Spec's crown (owner, 2026-12-05: "do it"): the main plate's spring is now `lean`, its ears leaning in to Y 3.5, over the front jaw. The deck and the jaw's top give way: a channel round the tube's run, deeper round each ear disc, open to the slot face at the ears, so the tube and ears drop 2.5 below the lowest setting (`tube_travel`, agent's guess, pencil) at 0.3 clear. The A/B plate now holds `spring-lean-3.5` and `spring-lean-5.5` (the band's chute-side edge); the notch fits both. `up` stays in the code, off the plate: it cannot reach the band. Mount 5.17 cm3, spring 1.66 cm3.
- The foot and both seats 3.0 lower (owner, 2026-12-09: "Lower the seat and lower the seat on the opposite side to match"; 2026-12-08: tips 5.0 over the tube "too high for sure"): `tips_over_tube` back to 2.0, as on the bare mount. The foot at installed Z -18.7, both seats' tops -16.2, the head's rest -14.2. The spring is as it was; its rail block is 5.2 tall again, 3.2 over the groove (2.2 and 0.2 since 2026-12-07). Mount 5.36 cm3, spring 1.64 cm3.

## Supports

Each cartridge hooks under its rail's 45° lean by a lip, and on the plate each lip started in mid-air: Orca's "floating regions" (2026-12-05). One breakaway fin under each, part of its cartridge's object, 0.2 clear of the lip and touching it only at one-layer ribs that fill the gap. `with_supports=false` builds the parts as used; every fit test seats those. The mount's overhangs are in Print.

| Overhang | Rung | Held by |
|---|---|---|
| Brush cartridge: the hook lip, 3.7 wide from its face on the screw wall to the groove, 27.5 long, 2.7 up | 3 | one fin under its middle, 1.0 narrowing to 0.6, 2.5 tall, 26.3 long, seven ribs; no foot |
| Brush cartridge: the band's underside past the groove, 2.4 out from the base plate | 1 | bare; `shop build` flags 2.3, one end free |
| Brush cartridge: the groove's roof, 3.4 across, and the lips 0.85 past their chamfers | 1 | bare |
| Spring: the hook lip, a 45° wedge that starts from an edge at the block's foot face, 5.7 up | 3 | one fin on the bed 0.35 outside that face, 1.0 thick, leaning in at 45° over the groove's mouth to a top 0.2 under the tip; five ribs onto the wedge's first 0.5; a 1.6 foot outside |
| Spring: the rest of the groove, 45° | 1 | bare |

Fins: 58 mm3 on the brush cartridge (4.73 to 4.78 cm3), 121 on the spring (1.66 to 1.78). The plate slices clean: 13.04 g, 53 min (12.84 g, 52 min with the floats). The spring's ribs touch the face that bears on the rail's lean, at its tip: file the nubs flush.

## The rail gauge (2026-12-06)

![the hook slice seated on the rail slice, as used](out/gauge-dovetail-seated.png)

Did the old gauge match the model? No. `part-gauge-dovetail.scad`, `part-gauge-dovetails.scad` and `plates/k2-wiper-dovetail-test.plate` gauge the end-notch dovetail of 2026-12-03 (`dt_*`), which neither cartridge has used since 2026-12-04: both ride a 45° rail. No gauge of the rail existed.

`part-gauge-dovetail.scad` is now the rail's gauge: a 12 slice of the mount (screw wall, shelf, rail) and a 12 slice of the brush cartridge (hook band, lip, base plate), each cut from `wiper()` and `brush_cartridge()` themselves at X -1, so the lip, the rail and the 0.2 clearances are the model's and follow it. The comparison gauge and its plate are left as they were, history.

| Piece | Pose | Stands on |
|---|---|---|
| `rail-slice-upright` | as the mount prints, feet on the bed | its foot |
| `hook-slice` | turned 45° about the across-the-slide axis, the slide rising | its foot's low end edge, two fins, one brim |
| `rail-slice-tilted` | the same turn | its foot's low end edge, two fins, one brim |

The turn is about the axis across the slide, not along it: turned about the slide's own axis the lip either starts as an island its whole length or carries the rest of the part on a flat ceiling. Turned this way each layer of the lip stands on the one below from the low end up, and the layers cross the lip's neck and the rail's foot at 45°.

Overhangs in the tilted pose (print stage):

| Face | Angle | Rung | Held by |
|---|---|---|---|
| Foot's underside, lip's and band's underside, groove's roof, the low end face | 45° | 1 | bare |
| Rail's undercut flank, the groove's two leaning walls | 30° past upright | 1 | bare |
| Hook: the lip's low end edge, 3.7 long, 1.6 up, an island for its first 7 layers | starts from an edge | 3 | the lip fin, three ribs |
| Hook: the band's low end edge past the groove, 2.5 long, joined to the base plate at one end | starts from an edge | 3 | the same fin, two ribs |
| Each tilted piece, 13.1 and 14.5 tall on a line: tipping | | 3 | a fin under the foot's underside, 2.6 out from the bed edge; the rail, with no lip fin, a second 6.0 out |
| Flat overhangs | none | | |

The upright rail slice's flank is the mount's: 45°, bare, printed clean on 2026-12-05.

Props, all pencil:

| | |
|---|---|
| Fin | 1.6 thick (four lines; the 1.0 footless one left the bed), 0.6 at its top, 1.4, 1.8 and 5.2 tall |
| Gap | 0.2 under the part; ribs 0.5 x 0.6, cut 0.03 short of it |
| Brim | modelled, one sheet per piece under its fins: 5 wider all round, 0.4 thick (two layers), 0.1 off the part's foot |
| Bed edge | sunk 0.3 and cut off: a 0.6 flat on the foot's low end edge. Orca refuses a part whose first layer is a bare edge. Not on the lip or the rail |
| Tip rule | hook 13.1 tall over props 6.1 wide, 2.1; tilted rail 14.5 over 6.8, 2.1 |
| Volume | hook 0.78 cm3 and props 0.19; tilted rail 0.77 and props 0.26; upright rail 0.77 |

Sliced alone (`plates/k2-wiper-rail-gauge.plate`, ASA, 0.20 Strength, Orca's outer brim): 3.12 g, 25 min, no warnings.

Proves: whether the hook slides on the rail and holds at 0.2, printed upright and printed tilted; whether the tilted pose, its fins and brims print. Does not prove: the 27.5 slide's length, the brush head's slot, the mount on the chute, the spring.

Bridges: asked for at 25 mm/s with thick bridges on. Not applied: `shop slice` takes its settings whole from a saved Orca project, and none here carries them (every one reads 50, off). The tilted pieces have no bridge; the mount's deck does. A project saved from Orca with the two set is the way in.

## The confidence plate (owner, 2026-12-06)

`plates/k2-wiper-confidence.plate`: the mount, the brush cartridge twice, the rail gauge. 19.37 g, 1 h 13 min, no Orca warnings. `plates/k2-wiper-confidence-lean.plate` drops the upright cartridge: 14.44 g, 1 h 1 min.

| Object | Pose | Supports |
|---|---|---|
| `nozzle-wiper` | as installed, as on 2026-12-05, when it printed clean; its rail's foot is 3.0 wide on the shelf, not turned | none |
| `brush-cartridge-tilted` | the gauge hook's turn, its X 21.5 end low; 24.0 tall | four fins on one brim: lip, the cradle's low edge, two under the cradle; 0.95 cm3 |
| `brush-cartridge-upright` | as installed, as on 2026-12-05 | a block under the whole lip, 3.0 x 26.3 x 2.5, ten ribs across it, on a brim; 0.35 cm3 |
| gauge | above | above |

The tilted cartridge's overhangs beyond the gauge's:

| Face | Rung | Held by |
|---|---|---|
| The cradle's low long edge past the base plate, 22.6 long, 2.9 up, rounded 1.0 | 3 | a fin under it, eight ribs |
| The high wall's lip over the head's slot: its inner lower edge, 40 long, starts 1.9 out from the wall and joins it three layers on | 1 | bare; Orca does not flag it |
| The chamfer under that lip, 0.7 flat | 1 | bare |
| Tipping: 24.0 tall on a line | 3 | fins 5.6 and 9.6 out from the bed edge, 4.8 and 8.8 tall: props 11.5 wide, 2.1 |

Spacing: each pair stands apart by at least the taller one's height (30 or more), so one that tips cannot reach a neighbour; the two cartridges are the outermost. No brim is shared across objects.

Not on it: the spring cartridge. Its lip still starts from an edge on a 1.0 fin with a 1.6 foot, the scheme that left the bed. The main plate (`out/k2-nozzle-wiper_scad.3mf`) still draws the footless fin under the brush lip; it is not the one to print.

## Files

- `out/k2-nozzle-wiper_scad.3mf`: three objects: `nozzle-wiper`, `brush-cartridge`, `spring-cartridge` (the flat spring, on its back).
- `out/k2-nozzle-wiper_s-print.3mf`: the bare mount's tube holder alone, from `part-s-print.scad`; sliced as `plates/out/k2-wiper-tube-holder.gcode`.
- `out/k2-nozzle-wiper_spring.3mf`: the flat spring alone, from `part-spring.scad`.
- `out/k2-nozzle-wiper_spring-ab.3mf`: the turned springs, `lean` and `up`, from `part-spring-ab.scad`.
- `out/k2-nozzle-wiper_gauge-dovetail.3mf`: the rail gauge: `rail-slice-upright`, `hook-slice`, `rail-slice-tilted`, `hook-props`, `rail-props`. Prints first.
- `out/k2-nozzle-wiper_brush-tilted.3mf`, `_brush-upright.3mf`, `_mount.3mf`: the confidence plate's parts, each alone.
- `plates/out/k2-wiper-confidence.gcode`, `k2-wiper-confidence-lean.gcode`, `k2-wiper-rail-gauge.gcode`: sliced, not printed.
- `out/k2-nozzle-wiper_gauge-wall.3mf`: the wall gauge alone, from `part-gauge-wall.scad` (owner, 2026-12-01: its own model, off the main part's views).

## Datum session, 2026-12-01 (in progress)

- Datum: the right side of the small square post on the chute's front wall (owner: "Post's right side"; the chute's outer front-right edge).
- X: the needle in the cold nozzle was walked onto the post's right side by photo-guided steps; at **X159.2** neither the owner's photo nor the agent's read could tell which way a 0.1 step should go.
- **Pen, 2026-12-01: the datum corner is X159.2, Y366.8** (owner, asked whether to call it pen: "Yes, pen"). The reads beside it stay pencil.
- Y: in progress, by steps from the owner's photos ("an iterative method analagous to gradient descent ... Make your best guess"). Step 1, agent's read, pencil: in the photo that looks square at the insert face, scaled on the 10.05 insert spacing, the nozzle's axis at Y374 stood 7.2 from the post's cut-out side and 9.8 from the block's outer end. Head moved to **Y366.8**, aiming the nozzle's axis at the post's cut-out side. Unproven: that the photo's left-to-right is machine Y. The agent reads it so (the bed lies to the photo's left, and the purge point X133 is then inside the chute); the lines above assumed it was X. The next photo settles it: if the nozzle has not moved along the lip, it is X.
- Y, step 2, agent's read of the owner's next photo, pencil: the nozzle moved along the lip, so the photo's left-to-right is machine Y. At **Y366.8** the nozzle's axis reads 0.3 before the post's cut-out side and the needle's tip 0.5 past it; the agent cannot tell which way a further step should go.  Same photo: the block's outer end about 2.3 before the nozzle (Y364.5); insert centres 4.8 and 14.8 past the post's cut-out side; cut-out length 20.9 (20.4 by the earlier read); tip about 1.9 above the post's top. The stock wipe line Y374 is then 7.2 into the cut-out and Y378 11.2, near its middle. `wipe_overlay.py`'s anchor along the lip moved to match (Y374 at model X 7.1, was 10); its anchor across the lip is unchanged and does not yet use X159.2.
- Klipper limits Y to 352 until `SET_LIMITS MAXY=400`; the head reaches Y374 after it.
- Photo reads, agent, pencil (±1, scaled on the 10.05 screw spacing; the X read from the same photos was off by ~5, so trust them loosely): cut-out depth below the main edge 3.1-3.2; cut-out length post to step ~20.4 (the part is 20.0: a snug slip, flagged); insert centres ~3.9 below the cut-out floor; nozzle tip ~2 above the main edge, ~5 above the cut-out floor.

## The stock wipe on the installed wiper (2026-12-08)

The PTFE-tube and brass-brush wiper is installed. `BOX_NOZZLE_CLEAN` ran twice, cold, then twice as a 10 mm/s replay
of its recorded path (`stock-wipe-slow-replay.gcode`; Y past 352 needs `SET_LIMITS MAXY=400`, then `RESTORE_LIMITS`).
The owner filmed both replays.

- Owner: "the circles are in the wrong spot"; "the brush is too high for sure", rubbing the bottom of the hot end (not the
  nozzle), which would wear it over time. The tube could move slightly left; less important.
- The stock order is circles first (centred X166.5 then X163.5, Y374, radius 4, so X159–171 by Y370–378), then three
  swings X160 to 133 along Y378. That scrubs the brush before the tube scrapes. The owner wants tube first, then brush.
- Next test only after: the brush dropped (a mount change), and a stored routine that wipes on the tube, then brushes,
  with the circles moved onto the bristles.
- The camera's WebRTC stream (port 8000) stalls at DTLS even after a `webrtc_local` restart; stills run 0.5 fps. Video is
  the owner's phone for now.

### Brush lowered, wipe reordered (2026-12-08)

![the owner's photos after the replay: bristle tips up at the hotend body and fan duct](photos/2026-12-08-brush-too-high-front.jpg)

- The owner's video (one file, both slow replays) and two photos: the bristle tips reach the hotend body and the fan duct beside it,
  well above the nozzle tip. The circles ran between the tube and the bristles, mostly on neither.
- Brush: `tips_over_tube` 5.0 to 2.0 (`part-bare.scad`), the owner's floor ("at LEAST 2mm higher", 2026-12-01). The rail,
  shelf and holder drop 3.0; the tilted cartridge rides it unchanged. Reprint the mount only, from
  `out/k2-nozzle-wiper_bare-print.3mf` (the S on that plate is unchanged). The shelf's foot is now Z -21.8.
- Routine: `../k2-plus-mods/wipe_tube_brush.cfg`, macro `WIPE_TUBE_BRUSH [SPEED=mm/s]`, 10 mm/s by default. Three swings
  X138 to 158 across the tube on Y374, 378, 376, then along the bristles, two circles of radius 3 centred X174 and X188 on
  Y376.8, a last pass, and off the far end to Y345. Brush and tube positions are the model's, pencil.

![the routine's path, top view](out/wipe_tube_brush_path.png)

| If it is off | What a millimetre does |
|---|---|
| Brush X | the circles slide along a 32 strip with 4 to spare at each end: nothing |
| Brush Y | the strip is 8 wide, the circles 6: 1 off keeps the nozzle on the bristles |
| Bristle height | 2.0 over the crown, still on the hotend body: trim the bristles; under the nozzle tip: a shim under the head |

Next test (owner's rule): reprint the mount, fit it, install the cfg, run `WIPE_TUBE_BRUSH` cold and watched.

### Open wiper branches (agent's read, 2026-12-12; nothing landed, none deleted)

The model on main is the bare mount with the 45 degree rail cleat and the S spring cartridge; these branches all predate it. A "park" is the agent's reading, the owner's to confirm. `uv run pytest projects/k2-nozzle-wiper` passes (77) on main.

- `claude/brush-head-holder-design-304890` (2 WIP commits, 2026-12-01): park; a lipped cradle for the brush head sunk 2.8 into the back jaw, marked "not for main", tests not updated, superseded by the rail cleat holder.
- `claude/k2-wiper-wedge-clamp` (2 commits, 2026-12-01): park; adds `part-wedge-clamp.scad` and a test, the brush wedged against the bed-side wall under a separate clamp on two M2 screws, a concept never wired into the model.
- `claude/pickup-17961053669c184905-c54174` (1 WIP commit, 2026-11-30): park; straight-stem props with 45 degree wedge caps in `model.scad`, not a closed solid (29 bodies), props since dropped from the bare mount's print poses.
- `claude/noz-wiper-spring-reprint-16ba86` (1 commit, 2026-12-03): park; the front jaw as the end-notch dovetail with the cartridge's arms wrapping it, which neither cartridge has used since 2026-12-04's move to the 45 degree rail; no revert, per the owner's lean to the dovetail cartridge.
- `wiper-s-dovetail` (1 commit, 2026-12-07): park, never land; the owner rejected it ("completely counteracts the spring functionality"), kept as a record.
- `claude/k2-wiper-corner-wrap`, `claude/k2-wiper-holes-slots-e98c75`, `claude/wiper-print-poses`: already in main, nothing to land; the branch names are stale and can go on the owner's word.
