# Vent saddle shoulders: options, side by side

Written 2026-12-10 for the session working on the vent hinge (keeping the lid in place in a gust). It covers one feature, the saddle at each side wall: what it does, how it prints, and four ways forward. Nothing here has been drawn into `model.scad`; the options are for weighing.

Agent's draft. Where these notes quote the owner, the words are verbatim.

## What the saddle is

The gravity vent's lid has no axle. A 2 mm knife under the lid rests in a V saddle on each side wall, 9 mm in from the front wall. When the fans push, the lid swings open until its underside lands on the saddle's **low shoulder**, the stop at 65°. Code: `vent_seats()` in `model.scad`; parameters `vent_knife`, `vent_saddle` (3.4), `vent_relief`, `vent_open`.

![where: the left saddle, the bracket on the bed](saddle-where.png)

The saddle is a flat shelf about 2 mm thick, standing 3.4 mm straight out from the side wall:

![the shelf, cut across the side wall, as printed](saddle-shelf-section.png)

Its underside (as printed) holds both working faces: the V the knife sits in, and the stop face.

![the V and the stop face, cut 1.7 mm out from the wall](saddle-v-section.png)

## The print problem

- Measured on the model: the bracket prints mouth down. Each shelf's underside starts in mid-air, a 2.6 x 0.2 mm patch 26.8 mm up from the bed. `tests/test_hanging.py::test_rear_exhaust_test_plate_starts_nothing_in_mid_air` is red on these two patches.
- Printed 2026-12-10 (ASA, plate `probe-holder-exhaust-test-asa`). Owner: "it works but is a little rough. There are other problems not related to print quality that make it so this might need to be changed for better functionality."
- Why the roughness matters: the rough patch is on the V's sides and the stop face. Those are the surfaces the knife slides along when it falls back into its seat. A droopy strand there is a place for it to snag.

## The options

![A, B and the first C, cut across the wall](saddle-options-abc.png)

- **A. Bare, as now.** Nothing changes. It works, and it is rough on the faces the knife uses.
- **B. One breakaway fin under each shelf.** A thin 45° fin from the side wall, a 0.2 mm gap off the shelf and touching it only at small ribs, snapped off after the print. The V and the stop face stay exactly as drawn; they just print clean. Bracket only. The owner is holding this one in reserve.
- **C. A solid 45° support under the shelf, the lid's corners clipped to clear it.** As first sketched, the solid fills the V where the knife rests, so the knife has nothing to bear on (red area in the V section above). That sketch does not work. C2 is the form that does.
- **C2. A 45° ramp at each wall, and the knife's ends tapered to match** (the owner's idea). The V keeps its floor away from the wall. Toward the wall, its floor rises up a 45° ramp. Each end of the knife is tapered at 45°, and the lid's end is stepped in to clear the ramp. When centred, about 0.3 mm of gap separates the taper from the ramp.

![C2, in use, end-on at one wall (concept, not to scale)](saddle-option-c2.png)

  - **Side to side:** the two ramps make a funnel. A lid that lands off-centre meets one ramp and slides back to the middle. A 45° slope wedges tight only if the plastic grips harder than about 0.6 on 1. Plastic on plastic is roughly 0.3 to 0.5 (pencil: typical figures, not measured here), so it should slide, not jam.
  - **Front to back:** the V already does this job, and the ramp adds nothing to it. What C2 adds is that the V's faces, tilted toward the wall, print at about 35° off vertical (computed for a 45°-sloped V face on a 45° ramp). They come out clean with no fin to snap off.
  - **Stop face:** on the ramp it tilts too, to about 45° off vertical (computed), which prints just about bare. The lid's tapered end lands on it at 65°.
  - **Risk:** if the tapers rest on the ramps all the time, the lid rubs on them every time it swings. That adds friction at the pivot and raises the opening pressure (8.8 Pa bare today). The 0.3 mm gap is there so the ramps guide a lid that has wandered and never carry it. The gap's size is pencil and wants a gauge.
  - **Parts:** the bracket and the lid (a lid reprint, 3.7 g; two lids per vent-lid 3MF).

## Side by side

Pencil throughout: no option has been printed except A.

| | A bare | B fin | C2 ramp + taper |
|---|---|---|---|
| Print, the V and stop faces | rough (printed) | clean, once the fin is off | clean, no fin |
| `test_hanging` | red, unless the two patches are accepted in the test | green | green |
| Recentres side to side | no: the 0.4 mm wall gaps only limit how far the lid wanders | no | **yes** |
| Recentres front to back | the V, rough faces | the V, clean faces | the V, clean faces |
| Risk of catching on the way back in | highest: strands on the V | low | low, if the gap holds |
| Added friction at the pivot | none | none | none with the gap; rubbing without it |
| Parts that change | none | bracket | bracket and lid |
| Extra work after the print | none | two snaps, flush the stubs | none |
| Dependence on the hinge redesign | none | survives most redesigns: it only follows the shelf | it *is* a hinge change: settle it together |

## Holistically

- The hinge session decides what the knife and the stop become. If the pivot moves, the knife changes shape, or the stop moves off the saddle (for example onto the tail, the counterweight bar or the front-wall lip), this shoulder changes or goes away. A and B cost nothing to drop. C2 is wasted unless the knife survives.
- C2 helps with the gust problem in its own right. A lid lifted by a gust and dropped off-centre is steered back, and a lid that comes down clean in the V is less likely to sit cocked. It does not stop the lift. A retainer would: a small cap over each knife end, letting it rise only about 1 mm. That is the hinge session's ground, and a cap sits well with C2 (the cap bounds the rise; the ramp and V steer the fall).
- Agent's recommendation: carry **C2 into the hinge design** if the knife-in-V pivot stays. It is the only option that adds side-to-side recentring, and it fixes the print with no fin. If the pivot changes, **B** is the fallback for whatever shelf remains. Leave **A** only if the knife and saddle are about to be replaced outright.

## Questions for the hinge session

1. Does the knife-in-V pivot stay? (C2 depends on it.)
2. Is the stop staying on the saddle at 65°, or moving?
3. Is a retainer cap over the knife ends planned? If so, its underside and C2's ramp should be drawn together.
4. What fit does the lid get side to side? C2's 0.3 mm centred gap is pencil, and a gauge of one saddle and a lid stub would prove it.

## Answers from the hinge session, 2026-12-10

Agent's record of what was drawn in `model.scad`, on the owner's "Yes, model it" (2026-12-10). Pencil, nothing printed.

1. No. The knife and both saddles are replaced by a cone point under each end of the lid, in a groove in a boss on each side wall. A, B and C2 fall away with the shelf.
2. The stop moved off the saddle: a strip up each side wall that the open lid's top lands on, still at 65°.
3. Yes, in another form: the roof over each cone, 0.3 above it, is the retainer.
4. The cones centre the lid side to side; the lid's narrow part keeps 0.4 from each boss. Still pencil; the test plate and one lid prove it.

Model: opus · Effort: medium
