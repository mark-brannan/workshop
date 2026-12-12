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

## Gravity vents (drawn 2026-12-10 in pencil, not printed)

Wanted: "Vents that open and close without the owner present" (2026-11-29); gravity-closed vents "that would
open when there was sufficient positive pressure" (owner, 2026-12-09). Drawn in `../k2-rear-exhaust/model.scad`
(2026-12-10); its dimensions, fits and computed opening pressure are in that project's README, under Drawn.

| Question | State |
|---|---|
| Where they go | inside each outlet bracket: a balanced lid with a counterweight (owner, 2026-12-09, below) |
| What holds the flap shut against the outside fan | settled 2026-11-30: the outside fan is off while the chamber is held hot |
| What switches the outside fan | smart plug or relay, not chosen |
| Flap size, weight, seat angle | drawn, pencil: level lid on a cone hinge, 65° stop, opens at 7.3 Pa bare down to 4.6 Pa with six M3 screws (computed) |

Done when a flap is drawn, printed, opens with the rear fans on and drops shut with them off.

- 2026-12-09 (owner): "a flat lid, with a counterweight that rests on a small lip inside the bracket...the flow of
  exhaust needs to go up and out, ultimately." Of three concept drawings (flat lid on the outlet's mouth, leaning
  flap, balanced lid with a counterweight inside the outlet): "Yes, C is the basic idea", C being the balanced lid.
- 2026-12-09 (owner): "in any of the cases, we could probably stop the flap with a small lip"; the worry is "how
  we're going to build or model the axel that the flap pivots on, how it seals against the 3d part, and how we will
  assemble it."
- 2026-12-09 (owner): "I want to aim for a very low Pa to trigger the lid, I think...we might have to bring it back
  to some real world numbers or measurements, but I think easily tripped is best given the length of our hose run.
  This is just part of the long view, I don't want it to unduly influence how we build this design at the early
  stage, just that I want an option to easily adjust the design of the system for a different target pressure".
- Drawn in chat only, not in the model (agent, 2026-12-09): a 1 mm lid inside each outlet, level, on a knife ridge
  in two V saddles 8 from the panel-side wall; lips under the long side and over the tail; a stop short of upright;
  a steel weight under the tail. Computed, not measured: 10.5 Pa with no weight, less about 1.5 Pa per gram at a
  5.5 arm. The lid is lowered through the mouth tail first; no fasteners.

- Drawn in the model (agent, 2026-12-10), changed from the chat drawing: the knife 9 from the panel-side wall, not 8
  (the saddles sat in the bracket screws' bores); the seat a 45° corbel with the lid's edge chamfered to it, not a flat
  lip (the bracket prints mouth down with no flat roof); the weight M3 screws driven up into a bar under the tail; the
  lid 15.4 above the bracket's foot, so its tail swings clear of the screw corbels, which leaves the open lid 16.5
  above the mouth.
- 2026-12-10: the knife and its saddles replaced in the model by a cone hinge with a roof over each cone, after a breath
  blew the printed lid out of its saddles (owner: "Yes, model it"). Pencil, not printed.

## Proposed, not decided

| Piece | Proposal | Stands on |
|---|---|---|
| Vent | one gravity flap at the duct outlet in place of both slide gates: rear fans on open it, off lets it drop | the rear fan staying off during heated prints (measured below) and the outside fan not pulling it open (open, below) |
| Outside fan | switched, so it is off while the chamber is held hot and on for the purge | the owner's note that it would need a relay on its power |
| End-of-print purge | heaters off, outside fan on, rear fans on for a set time, then both off | the job's end g-code reaching the outside fan's switch; how is unread |
| Chute | a lid on the bin with the last segment passing through it; a flap at the chute's foot is the owner's alternative | a dead end passes no air and has nothing to jam |
| Servo gate | only if the flap leaks | adds wiring, firmware and a position switch |

## Design session (2026-11-30)

The lines below are the owner's unless marked.

- 2026-11-30: the outside fan is switched off while the chamber is held hot and on for the purge, by a
  smart plug or a relay. Plain gravity lids then need no latch.
- 2026-11-30: the new shell holds to the back panel by magnets pressed into open pockets after the print,
  plus the two chute screws. The back panel stays on.
- 2026-11-30: concept 1 (`out/rear-exhaust-concept-1a.png`): the answer was "Change the shape"; what to
  change is not yet said. Concept 1 is one shell printed standing up on the 311 mm footprint, lower corners
  cut at 45 degrees; one chamber over both ports; a chimney at each port (x = +-105) that keeps the 63.0 x 48.0
  outlet and its height (y 80); a 45 degree scoop under each chimney; the chute as a closed tube built into the
  face, ending in the section the printed ball adapter already takes; a gravity lid in a cassette that drops
  into each chimney from the top, its swing inside the cassette (agent's proposal).
- 2026-11-30, on concept 1: "The original was too boxy, yes. I prefer the rounded/circular shape of all the
  originals. I'm not tied to the existing ball adapter that we printed, or any particular design for where it
  connects to the existing chute opening. A shorter, simpler chute design and connection might be better". The
  2D profile view was confusing on how the chute works and whether it goes to the side.
- Concept 2 (`out/rear-exhaust-concept-2.png`, agent's drawings, none chosen): A, a round dome over each port
  as in 1503481, the chute leaning 15 mm into the gap between them and running to the lower edge; B, one pill
  over both ports with the chute straight down inside it; C, the domes of A with a 60 mm spout ending in a
  round collar, the printed segments hanging from there. The lid cassette is a frame that hangs on the outlet's
  rim and a lid with two pins printed on its back edge, dropped into open slots in the frame: no screws.
- Whether the chute goes to the side (agent, from the meshes): the chute hole spans x 18 to 64 and a 101 mm
  dome over the right port starts at x 54.4, so a straight drop meets the dome by about 10 mm; 1503481's cover
  jogs to x 0 to 48.5 for that. The risers (x 73.5 to 136.5) are clear of a straight drop.
- 2026-11-30, on concept 2: "B is preferred. I dont want dome-like structures. Keep in mind that we want to
  print...flat? On at least one side right? It would seem like a simple design if this was all one piece that
  could print flat on its back. There might be other alternatives however."
- Concept 3 (`out/rear-exhaust-concept-3.png`, agent's drawings, neither chosen): shape B with no domes, 56 deep.
  B1 prints with its outer face on the bed and its open side up, so the shell has no ceiling: a flat face, a
  stadium outline with a bump over the chute hole, magnet pockets open on the rim, and the chute as two ribs
  the printer's panel closes. B2 prints with the seal face on the bed, so the outer face is a 45 degree roof.
  In both, an outlet lying flat on the bed would need a ceiling, so each outlet is its own sleeve printed on
  end, carrying the lid, dropped into a notch from the open side; the chute's round collar likewise.
- Pencil (agent): the panel is solid between the two fan grilles. If it is open there, B1's chute needs a flat
  cover plate of its own: one more part, no reprint of the shell.
- 2026-12-09 (agent; from the manual's inside view, 1193116's page and Creality's rear picture, not seen on the
  printer): it is open there. A third grille sits midway between the two: the chamber heater's intake. It opens
  into the plenum like the other two, as the owner expected on 2026-11-30. The chute's path between the ribs
  crosses that grille's right fifth (x 18 to 40 of a field about 80 across); whether that wants a plate is open.
  Numbers: [dimensions/](dimensions/README.md).
- 2026-11-30, on concept 3: the shell prints with the flat face of B1 on the bed ("what I was calling back I
  meant what we see when facing the back, i.e. the flat face of B1"). "I would still consider printing it as
  one piece and using snap off fin supports or something simple for the rectangular overhang. There may be
  alternatives, it's a minor point right now and we could defer to later design session."
- 2026-11-30: "for now I would assume the panel is solid between the fan grills (or, indeed, even if there are
  any holes there I expect that they open into the same chamber/space as the other fans)"; the owner will
  double check.
- 2026-11-30, asked: "Could we design a mechanism to easily switch between chute open and chute/chamber closed?
  Or a small area at the bottom of the pill shape where waste material from a few print jobs at a time can
  collect, with a trap door or sliding door closed to retain heat?"
- Drawn in answer (`out/rear-exhaust-concept-3-door.png`, agent's proposal, not accepted yet): one flat door
  at the chute's foot, slid in through the flat face on grooves in the two chute ribs. In, the foot is a closed
  pocket of about 200 cm3 (46 x 53 x 81, from the mesh numbers); pulled, the chute runs through to the collar.
  Its grooves stand upright in the print, so they need no support. Waste per job is unmeasured.
- 2026-11-30: "Yes, slide door, but I see the need for a slight depression before waste meets the door."
  The owner's sketch:

  ```
  ____    ____ ( bottom of pill)
      \  /       (small recess, rounded? smoothed?)
      ----        (door)
  ```

  Read as (agent): the door sits a little below the pill's bottom line, at the foot of a short recess that
  narrows to it. Drawn first with smoothed 45 degree sides (agent's default). With the flat face on the bed
  the recess's sides stand upright in the print, so any slope prints without support.
- 2026-11-30, drawn to scale (agent, not accepted yet): `../k2-rear-exhaust/`, shell B1 with the door 10 below the
  pill's bottom line and the recess narrowing 1.4 a side to a 42 throat. Found while drawing: with the ribs
  straight down from the chute hole, the right rib stands 2.9 to 5.3 inside the right port's edge, if that
  opening is the mesh's 90 circle.
- 2026-11-30, on the drawing: "I'm also concerned now to see those fins on either side of an internal channel
  blocking the airflow inside. I think we want to allow all air on the inside of the plenum to be able to freely
  circulate...no ?" Agent: yes. With the door shut the chute and the plenum are the same chamber-side air, so a
  sealed rib buys nothing; the ribs only steer waste. Not drawn yet: ribs as louvres, upright slats that let
  air cross and shed waste inward. What the recirc designs intend is unread: Printables refused the fetch (403).
- 2026-11-30: "Yes, louvres. The size of a purge piece needs no measure, only an estimate. I would estimate no
  more than 15mm diameter on the high end (and probably less than 10mm on average). Anything larger is likely to
  be a major clog that needed manual intervention regardless of the chute dimensions". Drawn (agent, not
  accepted yet): each rib as eight overlapping slats, 4 gap, below the chute hole.

Read from the 1503481 meshes this session (agent): the parts sit in assembly coordinates. Each duct spans
z 23 to 79 and y -50.6 to 80; the chute cover runs from y 74 down the body's face to y -50.6. So in the model
+y is up, the chute hole is on the top edge and the purge falls down the face between the ports. The gates are
rotary discs with four spokes and a tab, turned by hand, not slides.

Sized, not measured (agent): a lid holds 12 Pa per mm of PETG lying flat; the stack pull of a 50 C chamber over
0.3 m of riser is about 0.4 Pa.

## The conflict to settle first

Settled 2026-11-30 by the first line above; kept for the reasoning.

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
| How does a job's end g-code switch the outside fan? | Moonraker has no power device (2026-11-30: `/machine/device_power/devices` 404, no `[power]` section). Either a relay on a free Klipper `output_pin` (free pin unchecked) or a networked plug the end macro calls (untested) | how the purge is triggered |
| Which way does the chute's +y point on the printer, and does the mesh match the printer? | one look at the back of the printer, no calipers (owner, 2026-11-29) | whether the mesh numbers below can be used as they stand |
| What the risers slide over | two upward rectangular openings on the back assembly; the risers have an enlarged outer edge for the last inch or two and no clip: the 4 in tube carries part of their weight by suspension and the risers and Y rest on the square vent brackets (owner, 2026-11-30). In 1503481's `exhaust-lh-duct.3mf` the outlet is a rectangle 59.3 x 44.3 inside and 63.0 x 48.0 outside (1.85 wall), at x = -105, straight for at least 16 mm; the printed one may differ. The riser's inside size is pencil (owner, 2026-11-30: "no need to get hung up on that point"); the design keeps the printed outlet's outside size, so the risers that slide over it today still do. Still open: what the square vent brackets are | the outlets the new back cover must keep or reproduce, and whether the cover must reach the brackets |

## Read from 1503481's main body mesh (2026-11-30)

From `exhaust-main-body.3mf`, sliced; these are the model's numbers, not the printer's (the owner doubts the fit).
Mesh frame: x across, y toward the chute, z through the body (z -2 is probably the seal face; unconfirmed).

| Feature | Value (mm) |
|---|---|
| Overall | 311.2 x 137.2 x 29 (z -2 to 27) |
| Opening to the fans | stadium 300 x 90 |
| Port centres | (+-105, 0): 210 apart, 90 across each |
| Centre screws | 4.1 hole in an 11.2 boss, at each port centre |
| Seal groove | 2.5 wide, a ring around the opening, z -2 to 2.5 |
| Chute opening | 46 x 42, x 17.5 to 63.5; y 43 to 85 at the panel face, leaning down to y 31 to 73 at the outer face (read again 2026-12-07) |
| Chute screw ears | 3.6 at (15.0, 67.1) and (66.0, 67.1): 51.0 apart, centred on x 40.5 |
| Top rim | four 36 x 30 tabs around each port at z 26.5, probably the gate rails |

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

## Screw points on the back panel (2026-12-06)

Asked (owner, 2026-12-06): look again for points a screw could take on the back, beyond the magnets and the two chute
screws; the old Exhaust Manager had a screw at the centre of each round vent, which needed the back off or a fastener
on the other side ("if I recall correctly").

Read from 1503481's meshes (agent; picture `out/rear-exhaust-1503481-centre-boss.png`): the screw main body has an
11.2 boss at each port centre with a blind 4.1 hole, 8 deep, open toward the panel: an M3 heat-insert seat (a guess),
so the screw came from inside the printer through the panel. The magnet main body keeps the boss but closes that hole
and adds a pin about 2.7 across and 3 long toward the panel at each centre: it only locates. Its twelve 6 x 2 magnets
sit round the rim, with the two chute screws.

Read from other makers' pages (agent, by a research sub-agent; pages and photos not seen by the owner):

| Point | What is there | Used by | Source |
|---|---|---|---|
| Centre of each round grille | a small hole punched in the steel panel; the grille is the panel's own perforations, a plastic fan housing behind; size unread | 1232105: 2.5 x 15 wood screws from inside, back off. 1117526: 4 x 15 self-tapper from outside, through an access hole in its duct | [1232105](https://www.printables.com/model/1232105), [1117526](https://www.printables.com/model/1117526) |
| The grille's own perforations | small holes in the panel | 1193116: M2 x 6 through them into 1.5 holes tapped in the printed part | [1193116](https://www.printables.com/model/1193116) |
| Back-panel perimeter screws | about 12 to 14 (a count from one photo); H2.0 and H2.5 keys take the panel off; two at the top are M3, shared by a bracket with 22 long M3 | 1232105 (top two), 1107705 and 1144308 (bottom left and bottom middle) | [Creality wiki](https://wiki.creality.com/en/k2-flagship-series/k2-plus/replace-mainboard), [1144308](https://www.printables.com/model/1144308), [1107705](https://www.printables.com/model/1107705) |
| Chute screws | two, beside the chute hole | most chute mods | as above |
| Rear fans' own screws | 80 mm fans in plastic housings behind the panel | none: not reachable from outside | 1193116 photos |

Still unread: the centre hole's size, and what a screw from outside bites behind it (the fan housing, by the photos).

## Mounts (2026-12-07)

- 2026-12-07: "let's use 6mm magnets to start" (owner); 1503481's magnet body has fifteen 6 mm, in small ears just outside the rim at the panel face (mesh, agent).
- 2026-12-07: no screws for now; "I'd like the option to perhaps have screws in the center of the fans the way we did with the other version. Deferrable" (owner).
- 2026-12-07, on the outlets: "I do not think it is necessary for the mounts for the outlets need to be so far back. I do not like the design" (owner, of the proud hoods at 29 and 48.4); keep "the flat back that we intended to print the shell on".
- 2026-12-07: "then we need inserts for them to mount on that are the 52/48 on one end, and the narrower dimension on the other. I want to stay with the assumption that we WILL find a way to make the shell thinner yet accomodate the right size of mounts. The mounts do not have to mate with the shell at exactly the same depth, they can use a transition piece of some kind" (owner).
- 2026-12-07, on the flared outlet inserts: "These are excessively bulky and have more transitional surfaces that we actually need. I want a simple flattened, rectangular/squareish bracket that can sit on top of the shell and be screwed on. The tapers and widening shapes are over-engineered and look pointless" (owner).
