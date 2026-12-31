# Tool caddy

Purpose: a small desktop caddy holding the bench's small drivers, in three zones.

Prototype, not designed. Numbers are owner-stated, not calipered here; zone spacings are "for now".

## Zones

| Zone | Holds | Count | Size | Pitch | Orientation |
|---|---|---|---|---|---|
| A: precision drivers | very small screwdrivers | open tray, no slots | 85 long x 50 wide, flat and open for now; in front of B | n/a | lying flat |
| B: hex socket drivers | small hex socket drivers | 7 | 110 tall/long | 15 c-c, all posts the same diameter | handle down, on a post |
| F: thin metal drivers | thin metal screwdrivers, 120 long | 14, as drawn (pencil; count to confirm) | handle 87 long x Ø5.2; swivel on one end just under Ø12 | 6 c-c | 45°, swivel at the base, tip up and back; in the front row right of D |
| E: calipers | cheap digital calipers, 150 mm | 1 | 240 (9.45") x 78 (jaw 3.07"): jaw 45 toward the user and 31 behind the beam, beam ~16 wide; zone ~84 deep | n/a | flat, head left, display up |
| C: long drivers | assorted screwdrivers | 9, a 3 x 3 grid | ~155 long | 25 c-c both ways | tip down |

## Zone B: post

| Item | Value | Note |
|---|---|---|
| Driver handle opening | 10 dia, circular, in the bottom | |
| Post diameter | 9.9, fixed, same for all 7 | your "very slightly under 10"; not below it |
| Post height | up to 50, probably ~25 | start at 25 |

## Zone C: holes

| Item | Value | Note |
|---|---|---|
| Widest handle diameter | 18 | 25 c-c leaves a 7 mm wall between |
| Shaft diameter | just under 3; use 3 | tip-down hole |
| Length | ~155 | |

## Zone F: clips and risers

Drivers lie at 45° in a vertical plane, swivel end down at the front, tip up and back. Distances along the driver from the swivel end.

| Part | Along driver | Along deck | Height above swivel axis | Bore | Clip length |
|---|---|---|---|---|---|
| Footboard | 0 | 0 | face at 45° the other way (square to the drivers), swivels butt against it | n/a | n/a |
| Riser 1 | 20 | 14.1 | 14.1 | 5.5 | 5, variable |
| Riser 2 | 72 | 50.9 | 50.9 | 4.5 | 2 |
| Tip | 120 | 84.9 | 84.9 | | |

The owner's clip diameters, 5 at 20 mm and 4 at 72 mm, are read as the driver's own diameter at each clip (pencil). Each bore is that plus 0.5 (`f_neck`, `f_bore_play` in `model.scad`): a loose slip fit, open at the top, so a driver lifts straight out and only its weight holds it. The widest handle, 5.2, still passes the 5.5 bore; it does not pass the 4.5 bore, so that riser fits only if the handle is narrower at 72 mm.

At 6 c-c the bores leave a web of 0.5 mm between neighbours at riser 1, about one line width, and 1.5 mm at riser 2. A driver a millimetre thicker than drawn at either riser is a reprint of the caddy; a millimetre thinner only rattles. A gauge of the two risers comes first. Both riser walls are drawn 3 thick; the stated clip lengths are not drawn.

## Layout (plan view from the user's seat, not to scale)

Front row: A tray (short end toward the user), the calipers (head left), then B's 7 posts in one row along X at the front, past the beam's right end. Behind B: S, wire snips nose down, hung by the shoulders (40 wide, 45 from the tip, where the recurve begins): one smooth swept wall, a single cross-section (round top, 3 fillet each side at the base) run along one tangent-smooth curve: a back wall across the pair, easing from vertical at the shoulders out to its foot on the base, curling forward at each end through a round web into a short thumb (9 long, 4 thick, rising 15 deg toward the inside, round-nosed, full height to the floor); seen from above ⊂ ⊃ joined at the back, 10 inside, 3 wall, 12 tall, no floor between, top edge fully round; pair 2 wider than the shoulders; tips hang 3 above the base. Known: and W, strippers nose down in a ring of the same swept wall as the snips (round top, base fillets, lean easing out to the foot), 8 x 32 inside, long side along X in the snips' plane so both pairs of handles face the same way, side by side 82.5 centre to centre (handle spans: snips ~85, strippers ~60, 10 between), 52 tall, wrapping jaws 6 thick, 20 wide at the tip widening to 30 at 50 up (handles stand ~120 above, 60 wide, 12 thick). Both clear of C and E. Back row: F (thin drivers, 45 deg) behind the tray; C (9 long drivers) with its footboard just behind the caliper beam; V, a vase box for rulers and long tools, on the right in the space left. Base 452 x 192.

C supports: a half-circle cradle (13 dia) at 30 along the driver, and a U-slot clip for the 3 mm shaft (open at the top, 4 above the axis) at 91 along the driver, above the footboard. The cradle is narrower than the 18 handles; confirm what it holds.

Caliper outline traced from the vendor photo (9.45" long, jaw 3.07"); the jaw lies 45 mm to the front of the beam and 31 mm behind.

## Open

- Caliper jaw side (front vs back of the beam) is my pick from the photo's orientation; a different pose is a turn, not a mirror.
- F: footprint is ~85 deep from the footboard to the tip's reach, plus the swivel's radius.
- F: all Ø12 swivels at 6 c-c collide unless they alternate ends or stagger in height. Confirm how they stand, the driver's diameter at 72 mm and how many.
- Post and shaft fit allowances (printed holes run undersize; gauge first).
