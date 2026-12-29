# Creality K2 Plus: dimensions

What is known about the size and shape of the printer itself, gathered so a part can be drawn to fit it.
Most of it is second-hand: read off Creality's manual and pictures, and off parts other people drew to fit the printer.
A second-hand number is pencil (see [Measurements and fits](../../../AGENTS.md#measurements-and-fits)); it moves to pen
only when a reading on the printer agrees. Millimetres throughout.

Gathered 2026-12-09. The waste chute and the back panel are the most worked; the rest is as the sources gave it.

## Sources

| Short name | What it is | Kind of witness | Detail |
|---|---|---|---|
| owner | Readings on this shop's printer, with calipers or by eye | first-hand | [`parts.md`](../../../parts.md), the `k2-*` project READMEs |
| manual | Creality K2 Plus user manual (ManualsLib copy 3725486, 21 pages) | prints overall sizes only; its drawings are read at about ±10 | [manual.md](manual.md) |
| photo | Creality's product picture of the back, square-on, CFS on top | read to about ±1 near the middle, ±7 at the panel's edges; a marketing picture, perhaps of a pre-production design | [pictures.md](pictures.md) |
| 1503481 | Printables 1503481, an exhaust manager: its main body's mesh | a part drawn to fit; also the source of the chute cover on this printer today | [k2-rear-exhaust](../../k2-rear-exhaust/README.md), [rear-exhaust.md](../rear-exhaust.md) |
| sketch | A photo of a CAD sketch: three circles and the chute rectangle, dimensioned | matches 1503481's chute to 0.1, so it is the same numbers again, not a second witness; whose sketch it is was not said | [pictures.md](pictures.md) |
| 1413532 | Printables 1413532, a waste chute replacement, by Bumbonen223 (CC0) | a part drawn to fit, inside the chamber and through the panel | [waste-chute-1413532.md](waste-chute-1413532.md) |
| 1193116 | Printables 1193116, a chamber heater recirculation mod, by zemlin (CC BY-NC-SA 4.0), STEP files | a part drawn to fit the outside of the back panel and two of its fans | [recirc-mod-1193116.md](recirc-mod-1193116.md) |

The manual, the pictures and the model files are their owners'; they are not in this repo. The plots here are this
shop's drawings, and those of 1413532's mesh are of a public-domain file.

## Back panel

Frame, the same as [k2-rear-exhaust](../../k2-rear-exhaust/README.md) uses: seen from behind the printer, origin at the
centre of the middle round grille, x to the right, y up, z out from the panel.

![back panel as read off Creality's picture](rear-panel-layout.png)

| Feature | Value | From | Weight |
|---|---|---|---|
| Round grilles | three in a row on y 0; the middle one on the machine's centre line | photo, manual | sure |
| Which fan is behind each | outer two: exhaust fans; middle: the chamber heater's intake fan | manual's inside view ("Exhaust Fan*2", "Chamber Heating Fan"); 1193116's page | sure |
| Outer grilles, centre to centre | 207.70 (sketch), 208.0 (1193116, two ports 104.0 apart), 210 (1503481) | three drawn-to-fit parts | pencil: 209 ± 1.5 |
| Middle grille midway between them | yes by every model; the photo reads 105.7 left, 102.0 right (± 1.2) | photo against the models | open |
| Grille, the perforated field | Ø 80 ± 1.5, round holes | photo | pencil |
| Port circle others draw round each grille | Ø 90 | 1503481, 1193116, sketch | an upper bound those authors chose |
| Holes that take an M2 screw | 41.5 from a grille's centre, on the horizontal and the vertical through it; six used by 1193116 on the left and middle grilles | 1193116 ("existing fan-grill holes") | pencil |
| Screw left of the chute | (-0.5, 63.6) ± 1.5 | photo; a dot in the manual's drawing | pencil |
| Dark back panel | 437 x 580 (± 7, 9), x -220 to 218, y -297 to 283, corners about R8 | photo | pencil |
| Fan line above the feet | about 329 (a Creality figure, ± 5 to 10); about 340 (manual drawing) | [k2-plus-rear-feed](../../k2-plus-rear-feed/README.md), manual | pencil |
| Panel edge screws, switch, socket, ports, label, PTFE joint | positions in the picture above and in [pictures.md](pictures.md) | photo | pencil, ± 2 to 5 |
| Exhaust fan behind the left grille | 80 square, holes on 71.5; its seat about 34 inside the panel | 1193116's spacer | pencil |
| Heater intake fan behind the middle grille | 90 class, holes on 82.5; about 6.5 inside the panel | 1193116's spacer | pencil |
| Panel sheet thickness | no reading anywhere | | |

## Waste chute: where it leaves the back panel

Five witnesses, in the frame above. 1503481 and the sketch count as one.

| | 1503481 and sketch | 1413532 | 1193116 | photo | manual drawing |
|---|---|---|---|---|---|
| What it shows | the hole its body leaves for the chute | the nose that goes through the panel | a hood that sits on the panel round the exit | a black rectangle | a small cover |
| Left edge, x | 17.5 | | 20.5 inside, 18.5 outside | 17.3 ± 0.5 | |
| Right edge, x | 63.5 | | 60.5 inside, 62.5 outside | 56.9 ± 1.1 | |
| Centre, x | 40.5 | | 40.5 | 37.1 | about 37 |
| Bottom edge, y | 43.4 | | 44.25 inside, 41.4 outside | 52.2 ± 1.0 | |
| Top edge, y | 85.4 | | 84.25 inside, 86.25 outside | 85.0 ± 1.5 | |
| Width | 46.0 | 44.9 outside, 40.9 inside | 40.0 inside, 44.0 outside | 39.7 ± 0.8 | about 45 |
| Height | 42.0 | 41.0 outside, 36 to 39 inside | 40.0 inside, 44.8 outside | 32.8 ± 0.8 | about 40 |
| Fastening beside it | two points 50.95 apart at (15.0, 67.05) and (66.0, 67.05), M3 | none on the panel | none there | a notch each side at (14.5, 64.7) and (59.7, 66.1); no screw heads | a tab each side |

![1413532's nose against the 46 x 42 opening](exit-panel-face.png)

What the table supports:

| Feature | Working number | Why | Weight |
|---|---|---|---|
| Hole in the steel | 46 wide x 42 tall, x 17.5 to 63.5, y 43.4 to 85.4 | 1503481 draws it; 1413532's nose (44.9 x 41.0) needs at least that and fits it 0.55 clear each side; 1193116's hood is centred on the same x 40.5 with its floor at the same height | pencil, three parts agreeing |
| Clear way through it | about 40 wide, 33 to 39 tall | 1413532's passage 40.9 x 36 to 39; 1193116's hood 40 x 40; the photo's rectangle 39.7 x 32.8 | pencil |
| Top-left corner | (17.4, 85.2) | 1503481 and the photo agree to 0.4 | pencil, the best-held point |
| The photo's narrower, shorter rectangle | not settled | It may be the chute's mouth inside the hole, though it shares the hole's left edge where a wall would stand; or the picture shows an earlier chute. This reading is the agent's | open |
| Two M3 screws beside it | (15.0, 67.05) and (66.0, 67.05) | one witness (1503481); the two other parts neither use nor foul them; the photo shows notches 45 apart, not screw heads 51 apart | pencil, one witness |
| Whether the stock exit stands out of the panel | about flush | 1193116's hood floor starts at the panel face | pencil, weak |

The chute cover on this shop's printer (printed, from 1503481's files) is 44.76 wide inside, x 18.12 to 62.88, inside
top y 84.2: it fits the printer, and its numbers are 1503481's again.

## Waste chute: inside the machine

No source holds the stock chute itself. What follows is 1413532's replacement, which bolts where the stock one does and
carries the stock wiper, set beside the owner's readings of the stock chute.

![side profile of 1413532's chute](exit-profile-xz.png)

| Feature | 1413532 (mesh) | Owner, on the stock chute | Agree |
|---|---|---|---|
| Wall where the wiper pinches it | 3.8 | "a little over 3.5 mm" | yes |
| Wall to the side of that | 2.6 | 2.5 | yes |
| Forward wall | 2.6 | "~3 to 3.5mm (hard to measure)" | no |
| Wiper screws | two, 10.0 apart, in Ø 3.6 holes | slots 6.6 inside to inside, "~13.5" outside: about 10.05 centre to centre (derived); read direct "~9.5 but I'm less confident" | yes |
| Rim notch for the wiper | 21.0 long, 3.1 deep | wiper face 20.4 inside its wings, 21.7 outside | near; which face it takes is open |
| Hopper mouth, inside | 47.8 x 39.8 | | |
| Throat through the hopper's rear wall | 40.0 x 36.0 | | |
| Floor | 2.0 thick, falling 29.5°; 56.7 of drop in 100 of depth | | |
| Closed duct behind the wall | 40.9 inside, 44.9 outside, walls 2.0 | | |
| Mounting flange | 64.8 x 40.8 x 3.3; four slots 3.2 x 5.0 on a 55.6 x 23.2 rectangle | | |
| Mounting face to the panel's inside face | 42.2 or 45.5, by which flange face seats | | |
| Hopper rim above the nose's foot | 92.4 | | |
| Hopper's front face ahead of the panel's inside face | 99.3 | | |
| Overall, hopper front to nose tip | 104.25 | | |

Tied to the back-panel frame, if the nose's foot rests on the hole's bottom edge (y 43.4): the hopper's rim stands about
y 136, and the purge falls about 92 before it leaves the panel. Derived, pencil.

Also inside:

- The stock chute crosses the heater intake fan's top edge from 11.5 right of that fan's centre, and covers the fan's
  top-right screw; at the panel's inside face it is no lower than about y 41 (1193116's spacer notch and page).
- The chute's front right corner at its main top edge is at machine X159.2, Y366.8: pen, the one first-hand position
  ([k2-nozzle-wiper](../../k2-nozzle-wiper/README.md)).
- The stock nozzle wiper and the chute's walls: [`parts.md`](../../../parts.md), Tools.

Sections along the passage: [exit-stations-yz.png](exit-stations-yz.png), [exit-plan-xy.png](exit-plan-xy.png). The
replacement's magnet trough and bin: [trough-sections.png](trough-sections.png), [bin-sections.png](bin-sections.png).

## Whole machine

| Feature | Value | From |
|---|---|---|
| Printer size | 495 x 515 x 640 (width, depth, height) | manual, printed |
| Print size | 350 x 350 x 350 | manual, printed |
| Weight | 35 kg | manual, printed |
| Across with the spool holder fitted | 613, so the holder stands out 118 | manual, printed; the 118 derived |
| Across with the door open 150° | 986 | manual, printed |
| Room to the wall | at least 100 | manual, printed |
| Nozzle, bed, chamber | up to 350, 120, 60 °C | manual, printed |
| Body as pictured | 488 wide, 644 top to feet, 629 top to body | photo: 1.5% under the printed width, 0.6% over the height |

Labelled parts and the fitting steps: [manual.md](manual.md). Creality's spare-part numbers, 28 of them:
[pictures.md](pictures.md). No back panel, chute or exhaust fan is on that list.

## Where this shop's own records disagree with these

| Record | Says | These sources say |
|---|---|---|
| [k2-rear-exhaust](../../k2-rear-exhaust/README.md), [rear-exhaust.md](../rear-exhaust.md) | two ports at x ±105, the panel between them taken as solid | three grilles; the middle one, at that frame's origin, is the chamber heater's intake |
| the same | ports Ø 90, "the mesh's guess" | perforated field Ø 80; Ø 90 is what two other authors drew round it |
| the same | ports 210 apart | 207.7 to 210 |
| the same | chute hole 46 x 42 from one mesh, "unchecked on the printer" | two more parts agree; Creality's picture does not |

## What a reading on the printer would settle

Listed. Calipers come out only if the printed shell does not fit, and then for the first two rows; the rest wait for a
part that needs them. Each says what a millimetre of error does.
One page to print, with where the jaws go and blanks for those two: [caliper-sheet.pdf](caliper-sheet.pdf), drawn by `caliper_sheet.py`.

[![the five readings, lettered on the panel, with blanks for the first two](caliper-sheet.png)](caliper-sheet.pdf)

The [exhaust shell](../../k2-rear-exhaust/README.md) is printed (2026-12-17); no record here has it held to the panel yet. It tests the first two rows by
itself: its screw holes are 3.6 for an M3, so they take heads 50.4 to 51.6 apart. Calipers follow only if it does not fit.

| Reading | Settles | A millimetre off |
|---|---|---|
| The chute hole's four edges from the middle grille's centre | the hole against the photo's rectangle; the top corners a shell must clear | at the top corners, an edge to sand; at the sides, a rib that fouls the cover |
| The two screws beside the chute: are they there, and how far apart | the one-witness 50.95 | a shell that hangs on them is a reprint; a gauge shows it sooner |
| The grille's perforated field across, and one centre to the next | Ø 80 against Ø 90; 104 against 105 | nothing for a shell that covers Ø 90; a magnet or screw placed off a grille's centre moves with it |
| The panel's sheet thickness | anything that clips to an edge of the hole | a clip that will not seat |
| The stock chute's mouth and depth in the chamber | whether 1413532's 47.8 x 39.8 and 29.5° are the stock chute's | a part that hangs in the chute; none is drawn yet |

## Not found in any source

- The stock chute's own passage: section, slope, length.
- The chamber heater's outlet.
- The panel's sheet thickness, and the grille's hole pattern.
- The exhaust fans' datasheet.
- A part number for the back panel, the chute or an exhaust fan.
