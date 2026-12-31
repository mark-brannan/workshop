# Spool dry box (draft, not for cutting)

Purpose: keep the spool that feeds the K2 Plus dry, in a clear acrylic box round the old spool holder on its beam
beside the printer. Wanted (owner, 2026-11-29): custom-sized clear acrylic, solvent welded, in place of a food
container, with the reusable desiccant on hand; not on the HDPE sheet the printer slides on
([small-mods.md](../k2-plus-mods/small-mods.md#spool-dry-box)).

![one spool, or two](out/one-or-two-spools.png)

Everything is drawn from inputs at the top of `model.scad`. Most are guesses, so `out/spool-dry-box_scad.dxf` is a
picture of the cut sheet and nothing is cut from it until the tape numbers below are in.

## How it goes together

- The spool's weight stays on the holder. The box hangs round it on its own four wood screws, through spacers into the beam.
- Five panels are solvent welded: wall, bottom, top and two sides. The sixth, the door, lifts off for a spool change. It
  closes on a foam gasket; two draw latches hold it (bought, not drawn).
- The wall slides on over the spindle, holder already in place. A foam ring closes the hole round the spindle.
- The tube leaves through the top by an M10 push-fit with a nut.
- The wall goes on one way round: the screw holes are toward the beam face the holder is screwed to, as in the picture.
  In the cut sheet it is seen from the door side.

## One spool or two, 3 mm or 6 mm

| | Outside: out from the beam, deep, tall | Acrylic | On the spindle there is |
|---|---|---|---|
| **One spool, 3 mm** | 112 × 224 × 259, plus 15 of stand-off | 0.76 kg | fits, 20 to spare before the tip's flange |
| One spool, 6 mm | 115 × 230 × 265 | about 1.5 kg | fits, 17 to spare |
| Two spools, 3 mm | 164 × 224 × 259 | about 0.9 kg | no: 52 too short, so a new spindle |

- Computed from the inputs, so as good as the guesses in them. Acrylic taken as 1.19 g/cm³.
- 3 mm carries only itself here. 6 mm buys wider weld faces, and edges thick enough to take a screw.
- **The laser cannot cut the two big panels.** They are 224 × 259; Omtech lists the K40+ bed as
  [200 × 300](https://ca.omtech.com/products/40w-co2-laser-engraver-cutter-usb-032b-us), and this one is unmeasured. Any
  box round a 200 mm spool has this. The router or the plastics shop cuts those two; the laser can cut the other four.
- Laser-cut acrylic edges can craze when solvent touches them. The trade's cure is to
  [anneal at 80 °C, or scrape the edge](https://www.interstateplastics.com/acrylic-fabrication-machining-guide) first
  (borrowed, not tried here).

## Where the numbers come from

| Input | Value | Source | A wrong one costs |
|---|---|---|---|
| Spool across, wide | 202, 68 | the largest [Creality's CFS takes](https://wiki.creality.com/en/sparkx/cfs-lite/filament-compatibility-guide) | nothing up to there; a wider spool does not fit |
| Spool bore | 52 | one 1 kg ABS spool's listing | 1 mm of height for each 2 mm |
| Spindle tip from the beam's side | 118 | 613 − 495 in the [manual](../k2-plus-mods/dimensions/manual.md#spool-holder-and-ptfe-joint): reach past the printer's side, taken as reach from the beam (pencil) | a recut of four panels |
| Spindle axis behind the holder's screw face | 110 | scaled from the manual's plan view, coarse | the screw holes miss the beam |
| Spindle | 30 across | guess; the manual gives no spool-holder dimension | nothing: foam closes the hole |
| Spindle's tip flange | 45 | guess | the wall does not go on if it is over 50 |
| Holder's body on the beam's side | 15 thick, 60 tall | guess | longer or shorter spacers |
| Beam | 40 × 90 | guess | the screw holes miss it |
| Desiccant's space | 35 tall, under the spool | guess | the desiccant does not fit |
| Clearances | 8 round the spool and each side, 4 at the tip | pencil, generous | |

Fits: the wall over the spindle's flange is slip, 5 across; the screws are slip, 5 in the sheet for a 4 screw. Along
the screws the spacers' ends are the one clamp surface.

## Before it is cut

1. A photo of the holder on its beam, and of the tube's run with the printer in and out.
2. The beam's width and depth, and which face the holder is on.
3. The spindle: reach from the beam's side face, flange across, and how far its axis is behind the screw face.
4. The free space: 224 deep, 259 tall and 127 out from the beam, and past the door at least a spool's width to change one.
