# K2 Plus rear exhaust: requirements

Not a design yet. What the owner asked for, what is measured, and what has to be found out
before a model is drawn. Lines without a name are the agent's reading or proposal.

## As it sits (owner, 2026-11-29)

- Printables 1503481 "K2 Plus Exhaust Manager" (Apok84) on the back: a plenum over both rear ports with two
  manual slide gates. Gates closed: the chamber heater draws chamber air. Gates open: air goes to the duct.
  The gates are held with duct tape and the assembly has gaps at its seams.
- Both rear exhaust fans are in place. The seal groove against the back panel is believed sealed.
- Two "up" risers sit on the plenum by gravity, lift off easily, and join 4 in ducting that runs out of the
  workshop. They stay as they are.
- A 120 V fan at the outside end of the duct runs all the time, for a small draw against the duct's friction.
- The purge chute has no cover or flap. It runs 8-10 in of printed segments to an open bin
  (`../printer-chute-transition`, friction fit poor, taped).

## Wanted (owner, 2026-11-29)

- Vents that open and close without the owner present.
- Less exhaust and heat escaping through the chute and the seams.
- A purge of fumes and particles through the outside vent at the end of a print.
- If the vents are redesigned, everything on the back is redesigned with them, except the two risers.
- The chute and the plenum fit each other; today's joint is awkward.

## Proposed, not decided

| Piece | Proposal | Stands on |
|---|---|---|
| Vent | one gravity flap at the duct outlet in place of both slide gates: rear fans on open it, off lets it drop | the rear fan staying off during heated prints (measured below) and the outside fan not pulling it open (open, below) |
| Outside fan | switched, so it is off while the chamber is held hot and on for the purge | the owner's note that it would need a relay on its power |
| End-of-print purge | heaters off, outside fan on, rear fans on for a set time, then both off | the job's end g-code reaching the outside fan's switch; how is unread |
| Chute | a lid on the bin with the last segment passing through it; a flap at the chute's foot is the owner's alternative | a dead end passes no air and has nothing to jam |
| Servo gate | only if the flap leaks | adds wiring, firmware and a position switch |

## The conflict to settle first

The outside fan runs all the time and a flap opens in the direction that fan pulls. A flap that only
gravity holds shut would sit cracked open through a heated print. Either the outside fan is switched off
while the chamber is hot, or the flap is weighted to hold against that draw and still open for the rear fans.
Neither pressure is measured.

## Sized, not measured (2026-11-29)

The owner has an anemometer and a manometer and asked for an estimate before any flow or pressure test.

| Quantity | Estimate | Basis |
|---|---|---|
| What holds a gravity flap shut | 0 to 10 Pa for 0.8 mm PETG: 10 lying flat, near 0 hanging, set by the seat's angle; 12 Pa per mm of thickness, whatever the area | density x g x thickness |
| Rear fans' push | 30 to 50 Pa stalled, perhaps 10 to 25 at flow | typical 80 mm axial fan; this fan's datasheet is unread |
| Outside fan's pull on a shut flap | its whole stall pressure, since no flow means no duct loss: tens of Pa for a duct booster, hundreds for a mixed-flow fan | the fan's model is unknown |
| Duct loss at 50 m3/h in 100 mm duct | 0.6 Pa/m smooth; 2 to 3 Pa/m for flexible duct (a guessed factor of 4); about 2 Pa a bend; scales with flow squared | 1.8 m/s, Re 11,800, friction factor 0.03 |
| Purge | 4.6 chamber volumes clear 99%: about 0.5 m3 of air, under 3 min even at 10 m3/h | chamber taken as 0.1 m3, well mixed |

What the sizes say: the outside fan out-pulls a gravity flap by 3 to 30 times, so an always-on fan with a
plain flap fails without a test. With the outside fan switched off the flap has nothing to hold against and
the rear fans open it with room to spare. The purge is minutes at any likely flow. No flow or pressure test
changes these; the outside fan's label would firm up the one wide range.

## Measured

| Fact | Value | Source |
|---|---|---|
| Rear fan with the chamber target set by `M141` at 50 or 55 | 0% in all 395 logged rows above 35 C, up to 50 C | `out/2026-11-16-cold-abs.csv`, `out/2026-11-16-abs-hold.csv` |
| Rear fan with the target set by `SET_HEATER_TEMPERATURE`, or a slicer chamber of 35 | 100% | 15 Nov log; 22 Nov ASA-CF print |
| Gates closed against the run before | about 3 C on the bed at 30 min, almost nothing on the chamber; the earlier run's gate state was not recorded | `README.md`, 15 Nov |
| Chamber while the bed holds the chamber heater off | 13.4 to 27.2 C in 49 min, no fan moving chamber air | `out/2026-11-16-cold-abs.csv` |
| Chamber with the heater and its fan at 30% | 27.2 to 50.0 C in 39 min | same |
| Wall meter, chamber heater alone at full power, chamber 47 C, bed off, heater fan 30% then 100% then 30% | no result: the meter jumped about and no number can be tied to a fan step (owner, 2026-11-29). The steps were called on a timer in chat, and the heater's half-power soft start fell inside one. What stands: 22 W with everything off, 33 W with the rear fan alone | 2026-11-29 04:20 to 04:24; fan set by `SET_PTC_FAN_SPEED` (`printer-notes.md`, Fans) |

## To find out

| Question | How | Changes |
|---|---|---|
| Does the chamber heater make more heat with its fan above 30%? | wall meter at 30% and at 100%, heater alone, printer idle; one step per ask, the printer showing the heater steady at full power first, the owner answering with one number in their own time | whether a config change beats any printed part for heat-up |
| What do the chute and seams leak? | one 20 min chamber-heater-alone run with them taped shut, against 15 Nov's 16.1 to 31.4 C | whether sealing is for fumes only or for heat too |
| What is the outside fan? | read its label | firms up its pull; a manometer reading is worth it only if the fan must stay on all the time |
| Can a job's end g-code switch a mains plug from this printer? | read the printer's Moonraker config for a power device | how the purge is triggered |
| Rear port centres, centre-screw and chute-ear positions | read from 1503481's main body mesh, which fits this printer; no calipers (owner, 2026-11-29) | the new cover's outline |
| Riser socket | read from 1232105's `pipe_straight` file, not yet downloaded | where the risers drop on |

## Read so far (2026-11-29)

- Printed, by the job names still on the printer: 1503481's main body (screw version, PLA), LH duct, LH gate and
  chute cover; a magnet-embedded main body in ABS (the owner's magnet print went badly); 1232105's back
  attachment, straight pipe and top holder bracket; a 100 mm Y (`ventilation-y-100mm`, the 1467713 remix).
  So the risers are 1232105's straight pipes into the 100 mm Y.
- 1503481's main body is a flat stadium 311.2 x 137.2 x 29 mm (the mesh): a round four-spoke grille with a
  centre hole at each end, and a chute box with two screw ears on one long side. Port centres, hole sizes
  and ear spacing are not read yet.
- The owner has the screw version and doubts its fit. The whole back cover and everything on the back
  plate and the chute's screws is open to redesign, fastened by magnets, screws or anything else (owner, 2026-11-29).

## Sources read (2026-11-29)

| Model | Fits | Source files, licence |
|---|---|---|
| Printables 1503481, Exhaust Manager (Apok84) | remix of 1193116; groove for 3 mm seal cord; has a "Chute Closeout" | 3MF only, CC BY-NC-SA |
| Printables 1193116, Chamber Heater Recirc Mod (zemlin) | removes the left rear fan, U-turn duct to the heater's intake | CC BY-NC-SA |
| Printables 1555867, segmented chute connector (Zeyrox) | made for 1193116, not for 1503481 | one file, CC BY-NC-ND |
| Printables 1467713, 100 mm duct remix (Alice Wright) | the risers of 1232105 | Fusion file, CC BY-SA |
| Printables 1232105, Compact ventilation (Robertoooo) | stock rear grilles, 75 mm pipe | FreeCAD parametric, CC BY |

A new plenum or chute here is drawn from calipers, not remixed: this repo is public, 1555867 forbids
derivatives and 1503481 has no editable source.
