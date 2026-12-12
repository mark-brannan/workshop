# Creality K2 Plus: what the user manual gives

Every value below carries one of two marks.

- **Printed**: the manual states it in text or as a dimension on a drawing.
- **Figure**: an agent's reading of a drawing in the manual, scaled from a printed dimension. Pencil, not pen. The drawings are small line art (about 2 mm per pixel), so a figure reading is good to about ±10 mm at best, and nothing says the drawings are to scale.

Pictures named below are crops of the manual's own figures. They are the publisher's, so they are not in this repo;
`pdftoppm -r 150` on the manual gives `page-NN.png`, and `pdfimages` the embedded pictures at their native size (pixel coordinates quoted below refer to those).

## The document

| | |
|---|---|
| Title | "Creality K2 Plus Manual" (ManualsLib's HTML rendering of Creality's K2 Plus user manual / quick guide) |
| Publisher of the content | Shenzhen Creality 3D Technology Co., Ltd. (address block, p. 20) |
| Publisher of this copy | ManualsLib ("Manualslib.com - Easy to Read Manuals", p. 1) |
| Source URL (link on p. 1) | https://www.manualslib.com/guide/3725486/creality-k2-plus-manual.html |
| Product page link (p. 1) | https://www.manualslib.com/products/Creality-K2-Plus-14404620.html |
| Version, revision, date | None printed anywhere. The only dating clue is "Creality Print 5.0 and higher" (p. 6). |
| This PDF | 21 A4 pages, made with wkhtmltopdf 0.12.4 on 2026-12-09; file `k2-plus-manual-3725486.pdf`, sha256 `1173f077…81b0a4` |
| Scope | Unboxing, accessory fitting, CFS hook-up, screen use, filament loading, slicing. No maintenance, no exploded views, no service dimensions. |

The manual says twice that accessories and screens are "for reference only". Pages 13 to 21 are touchscreen and slicer screenshots, the company address and ManualsLib links; they hold nothing dimensional.

## Specifications, as printed (pp. 5–6)

The table is headed "Parameters". Values are verbatim, the manual's typo included.

| Row | Value | Page |
|---|---|---|
| Model | K2 Plus | 5 |
| Print size | 350*350*350mm | 5 |
| Pinter size *(sic)* | 495*515*640mm | 5 |
| Single set net weight | 35kg | 5 |
| Supported filaments | PLA/ABS/PETG/PA-CF/PLA-CF/PET/ASA/PPA-CF | 6 |
| Extruder type | Proximal dual gear extruder | 6 |
| Printing speed | ≤600mm/s | 6 |
| Acceleration | ≤30000mm/s² | 6 |
| Nozzle diameter | 0.4mm | 6 |
| Nozzle temperature | ≤350℃ | 6 |
| Hotbed temperature | ≤120℃ | 6 |
| Chamber temperature | ≤60℃ | 6 |
| Rated voltage | 100-240V~, 50/60Hz | 6 |
| Screen | 4.3-inch color touch screen | 6 |
| Chamber camera | Yes | 6 |
| Nozzle camera | Yes | 6 |
| Power loss recovery | Yes | 6 |
| Automatic refilling | Yes | 6 |
| Lighting lamp | Yes | 6 |
| Air filter | Yes | 6 |
| Active chamber heating | Yes | 6 |
| Slicing software | Creality Print 5.0 and higher | 6 |
| Working mode | USB flash drive /Ethernet/Wi-Fi | 6 |
| Printing platform | Flexible printing plate | 6 |
| Leveling method | Automatic leveling | 6 |

Not in the table, and not anywhere in the manual: rated power or current, any fan's size, count, speed or airflow, heater wattage, noise, filament diameter, bed or plate size, Z travel.

## Every explicit dimension, count and size

All printed. This is the complete list; the manual has no others.

| Value | What it is | Page |
|---|---|---|
| 495 mm | Width across the front face ("Equipment Size" drawing) | 7 |
| 515 mm | Depth, front to back | 7 |
| 640 mm | Height | 7 |
| 613 mm | Plan view, door open 90°: extent across the machine from the spool holder's tip to the far side | 7 |
| 986 mm | Plan view, door open 150°: extent from the spool holder's tip to the open door's tip | 7 |
| 90°, 150° | The two door-open angles drawn | 7 |
| "at least a 10 cm gap between the machine and the wall" | Clearance | 7 |
| 350*350*350 mm | Print size | 5 |
| 35 kg | Net weight | 5 |
| 0.4 mm | Nozzle diameter | 6 |
| 4.3 inch | Screen | 6 |
| 4 | Hotbed locking screws, "indicated by the yellow label", removed with "the L-shaped wrench" | 8 |
| 2 (left and right) | Screw rod holders to remove | 7–8 |
| 2 | "Material rack screws" holding the spool holder to "the hole on the back of the machine" | 9 |
| 2 | "Buffer screws" holding the CFS filament buffer to the back | 10 |
| 4 | Holes in the buffer for PTFE tubes from CFS units ("any of the four holes") | 11 |
| 6-pin | Both plugs of the CFS-to-printer Creality 485 cable ("6-pin straight heads") | 11 |
| "about 30 minutes" | First-boot program | 13 |

Arithmetic on printed numbers (an agent's sums, not the manual's):

- 613 − 495 = **118 mm**: how far the spool holder stands out past the side of the body.
- (986 − 613) / sin 60° ≈ **431 mm**: the door's width, if the 150° drawing is true.

Absent: **no screw size, thread, length, tool size, hex key size or torque is printed anywhere.** The tools are named only ("Unboxing wrench", "Hexagonal Wrench", "Socket Spanner", "Screwdriver Bits Kit", p. 4). No PTFE tube diameter or length. No dimension of any kind for the waste chute, the rear grilles, the fans, the spool holder, the toolhead or any port.

Figure reading: the "640 mm" dimension line on p. 7 ends at the shell's lower edge, above the feet. Whether 640 includes the feet is not stated. The square-on drawings scale to about 632–637 mm for the shell alone and 655–675 mm with feet when the width is taken as 495, which leans the same way.

## Labelled parts

Names are the manual's. "Right" and "left" are as seen from the front unless said otherwise.

### Whole machine, front, door open (p. 5; `p05-front-open-door-labelled.png`)

| Name | Where the leader points |
|---|---|
| Screen | Top front, right-hand corner, on the top frame |
| Extruder | The toolhead on the gantry |
| Camera | Inside, upper right front corner |
| Nozzle Wiper | Inside at the back, on a horizontal strip left of centre, just under gantry height. A stepped box hangs directly below it (unlabelled) |
| Exhaust Fan*2 | The **left and right** of three square filter panels side by side on the inside of the back wall |
| Chamber Heating Fan | The **middle** panel of those three |
| Side Fan (right) | Right inner side wall, about mid-height |
| Side Fan (left) | Left inner side wall, about mid-height |

### Whole machine, rear three-quarter (p. 5; `p05-rear-three-quarter-labelled.png`)

| Name | Where the leader points |
|---|---|
| PTFE Tube Joint | Two points: the top edge of the rear panel, left of centre as seen from behind; and the fitting on the spool holder |
| USB Port | Right-hand side panel, upper part |
| RFID Identification | A small plate beside the USB port on the same side panel, on its rearward side |
| Spool Holder | Bracket at the rear corner nearest the right-hand side, at about mid-height; the spindle points straight out sideways from that side |
| Waste Chute | A small square cover with a diagonal line and two side lugs on the rear panel, directly above the gap between the middle and right-hand grilles as seen from behind |
| Power switch | Upper half of one module, low on the rear panel, right-hand side as seen from behind |
| Power Socket | Lower half of the same module |
| Creality 485 Cable Port | Low on the rear panel, left-hand side as seen from behind |
| Ethernet Port | Directly below the 485 port |

The three round grilles on the rear panel carry **no label** in the rear view. The manual names fans only from the inside.

### Toolhead (p. 5; `p05-toolhead-labelled.png`, `p05-extruder-cover.png`)

| Name | Where |
|---|---|
| Extrusion Assembly | The block at the top front, with the three-lobed window |
| Cutter | Left side, level with the bottom of the extrusion assembly |
| Leveling Sensor | The plate between the extrusion assembly and the hot end |
| Hot End | The finned heat sink and nozzle below it |
| Heat Break Fan | Small axial fan on the left of the hot end fins |
| Model Fan | Blower behind and below the heat break fan, on the left |
| Nozzle Camera | Underside, beside the nozzle; an inset marked "Extruder bottom" shows it |
| Extruder Cover | The front shell, drawn separately |

No toolhead dimension, weight, fan size or nozzle part number is given.

### Packing list and toolbox (p. 4; `p04-packing-list-toolbox.png`)

Packing list: 1 Printer, 2 Touch Screen, 3 Screen Base, 4 Spool Holder, 5 Filament, 6 PTFE Tube, 7 Tool Box, 8 Quick Guide, 9 After-sales services card.

Tool box: 1 Nozzle Cleaner, 2 Cutting Plier, 3 Scraper, 4 USB Flash Disk, 5 Screwdriver Bits Kit, 6 Universal Handle, 7 Hexagonal Wrench, 8 Socket Spanner, 9 Lubricating Grease, 10 Glue Stick, 11 Unboxing wrench.

### Named in the fitting steps (pp. 7–12)

| Name | Where | Page |
|---|---|---|
| Screw rod holder (left, right) | Shipping brackets on the Z screws, both sides inside | 7–8 |
| Hotbed locking screws (four) | At the bed's four Z corners, two each side, yellow labels | 8 |
| Camera cover | A round cap over the chamber camera's lens | 8 |
| Screen base, screen flex cable | Top front edge; the cable is under a sticker on the top frame | 8–9 |
| Material rack (= spool holder), material rack screws | Rear panel, at its edge nearest the right-hand side | 9 |
| Pneumatic joints (= PTFE tube joints) | One on the spool holder, one on the machine's rear top edge | 9–10 |
| Filament buffer, buffer screws | Rear panel, centre, above the grilles and the waste chute | 10 |
| Machine interface position f | The Creality 485 cable port, low on the rear | 11–12 |

## Waste chute, nozzle wiper

Everything the manual says or draws:

1. **Printed, p. 5:** the label "Waste Chute" on the rear view, pointing at the square cover described above. That is the only place the name appears as a label.
2. **Printed, p. 10:** a callout on the square-on rear drawing, pointing at the same square: **"Please do not block the waste chute!"** It sits in the CFS hook-up drawing, just below the filament buffer.
3. **Printed, p. 5:** the label "Nozzle Wiper" on the front view.
4. **Figure, p. 5:** a stepped rectangular box hangs directly below the nozzle wiper on the inside of the back wall. It has no label. An agent reads it as the chute's mouth inside the chamber; the manual does not say so.
5. **Printed, p. 15:** on Retract, "the extruder will automatically move to the left front to cut off the filament". This is the cutter position, not the chute.

The words "purge", "poop", "waste outlet" and "wiper" (other than the one label) do not appear. Nothing is said about how the chute works, what it is made of, how the cover opens, or how to clean it. No dimension.

Figure readings of the chute, all pencil:

| What | Reading | From |
|---|---|---|
| Rear cover, width × height | about 45 × 40 mm | p. 10 square-on rear, `img/im-010-024.png`, x 134–155, y 246–265 px at 2.13 mm/px |
| Rear cover, sideways position | centre about 37 mm right of the panel's centreline seen from behind (left, seen from the front) | same; centreline x = 127 px |
| Rear cover, height | centre about 245 mm below the shell's top edge; about 400–410 mm above the feet's underside | same; top y = 141, feet y ≈ 448 px |
| Rear cover against the grilles | its bottom edge is level with the grilles' top edge, and it sits over the gap between the middle and right-hand grille seen from behind | pp. 5, 10, 12 agree |
| Rear cover's shape | square, a diagonal line corner to corner (a flap or a slope), one small lug on each side at mid-height | pp. 5, 10 |
| Inside box under the wiper | about 40–50 mm wide, 60–70 mm tall, centre about 55–65 mm left of centre seen from the front | p. 5 front view; it is drawn in perspective, so this is loose |

The inside reading puts the box farther from the centreline than the rear cover (about 60 mm against 37 mm). The drawings cannot settle whether the chute really jogs sideways or the front view is simply not true.

## Rear panel: grilles, fans, ports

Printed facts are only the names in the label tables above, plus "Air filter: Yes" and "Active chamber heating: Yes" (p. 6). The manual never says which rear grille belongs to which fan. From the inside view the outer two panels are "Exhaust Fan*2" and the middle one is "Chamber Heating Fan"; matching those one-for-one to the three rear grilles is an inference.

Figure readings from the square-on rear drawing on p. 10 (`img/im-010-024.png`; scale 2.13 mm/px from the 495 mm width; "left" and "right" here are **as seen from behind**):

| Feature | Sideways, from the panel centreline | Height | Size |
|---|---|---|---|
| Left grille | about 107 mm left | centre about 310 mm below the shell top, about 340 mm above the feet's underside | about 90 mm across the drawn outer fins |
| Middle grille | on the centreline | same | same |
| Right grille | about 109 mm right | same | same (half hidden by a callout) |
| Grille pitch | about 108 mm centre to centre | | |
| Waste chute cover | about 37 mm right | centre about 245 mm below the shell top | about 45 × 40 mm |
| PTFE tube joint | about 80 mm left | on the top edge, about 20 mm below the shell top | |
| Power switch and socket module | about 165 mm right | centre about 120 mm above the feet's underside | about 32 × 66 mm |
| Creality 485 cable port | about 155 mm left | about 110 mm above the feet's underside | |
| Ethernet port | about 155 mm left | about 70 mm above the feet's underside | |
| CFS filament buffer (accessory) | centred, about 10 mm left | centre about 175 mm below the shell top, just above the chute cover | about 113 × 34 mm |

The rear panel is drawn as a separate plate inside a frame, with screw dots around its edge. Their count and positions are too coarse to read.

Side fans: named and pointed at on the two inner side walls (p. 5). Nothing else.

## Spool holder and PTFE joint

- **Printed, p. 9:** "align the material rack with the hole on the back of the machine and tighten it with two material rack screws". "Connect the two ends of the Teflon tube to the pneumatic joints on the material rack and the machine."
- **Printed, p. 14:** align the filament's chip with "the RFID recognition position of the machine body"; "Hang the filament on the spool holder"; "Thread the filaments into the Teflon tube and push gently until they cannot be pushed".
- **Printed, p. 15:** after retracting, "extract the filament from the Teflon tube behind the machine".
- **Printed, p. 10:** "Note: the 485 cable needs to be clamped at the Teflon tube joint" (CFS hook-up).
- **Printed, p. 7:** 613 mm overall with the holder fitted, so it adds 118 mm to the 495 mm width (the subtraction is an agent's).
- **Figure, p. 9:** the bracket is a flat plate with two screw holes one above the other, screwed to the rear panel at the edge nearest the right-hand side. The holder's body wraps round the corner and has three slots in it; the spindle points straight out from the right-hand side panel, square to it, with a flange at its tip (the front view on p. 5 shows it standing out to the right). A short arm on the bracket carries the PTFE fitting.
- **Figure, p. 7 plan** (`img/im-007-014.png`, 3.54 mm/px): the spindle's axis is about 110 mm forward of the rear face, and the spindle is about 30 mm across. The PTFE tube loops up and over behind the rear face to the joint on the rear top edge.
- **Figure, p. 14:** the RFID plate is on the right-hand side panel above the spool, so a spool on the holder faces it.

No spindle diameter, length, load rating or screw size is printed.

## Figures worth measuring from

"Square-on" means the drawing shows one face with no visible perspective on that face.

| Page | File | Shows | How square-on | Scale reference |
|---|---|---|---|---|
| 10 | `p10-rear-square-on-cfs-waste-chute-note.png` (4× enlargement of `img/im-010-024.png`, 266 × 492 px) | **Rear face**, a CFS on top: three grilles, waste chute cover, buffer, PTFE joint, 485 and Ethernet ports, power module | **Square-on. The best rear view in the manual.** Cables and two callouts cover part of the middle and right grilles and the chute's lower edge | Body width 232 px = 495 mm, so 2.13 mm/px native. Height reads 2% long against 640 if the feet are included |
| 7 | `p07-equipment-size-b.png` (2.5× of `img/im-007-014.png`, 347 × 501 px) | **Plan view** from above, twice: door at 90° and 150°, spool holder, PTFE loop | Square-on. Body reads 495 × 517 mm against the printed 495 × 515 | 613 mm and 986 mm printed; 3.54 mm/px native. Coarse |
| 5 | `p05-front-open-door-labelled.png`, detail `p05-front-detail-wiper-chute-filters.png` | **Front**, door open: toolhead, nozzle wiper, the box under it, three filter panels, side fans | Front frame square-on. **The inside is in perspective**: the back wall is drawn at about 0.8 of the front face's scale (three panels pitch 88 mm at front scale against 108 mm for the grilles outside). Do not scale the back wall from the front frame | Front frame 592 px = 495 mm in the 3× crop |
| 5 | `p05-rear-three-quarter-labelled.png`, detail `p05-rear-detail-chute-grilles.png` | Rear and right-hand side, every rear label, the clearest drawing of the chute cover | Three-quarter view. Good for what is where, not for measuring | none |
| 12 | `p12-multi-cfs-rear.png` | Rear with buffer and four CFS units; chute cover and all three grilles unobstructed | Nearly square-on but turned a few degrees (the right-hand side panel shows) | none; use only to check the p. 10 layout |
| 7 | `p07-equipment-size-a.png` | Front three-quarter with 495, 515, 640 mm dimension lines | Three-quarter | The printed dimensions themselves |
| 5 | `p05-toolhead-labelled.png`, `p05-extruder-cover.png` | Toolhead with cover off, and the cover | Three-quarter | none |
| 9 | `p09-spool-holder-install.png` | Spool holder bracket, its two screws, the corner it mounts on | Three-quarter | none |
| 10 | `p10-ptfe-tube-spool-holder-to-joint.png`, `p10-buffer-install-rear.png` | PTFE tube from spool holder to rear top joint; buffer going on above the chute | Three-quarter | none |
| 8 | `p08-hotbed-locking-screws.png`, `p08-screw-rod-holders.png` | Looking straight down into the chamber: gantry, bed, the four locking screws | Top view, square-on, but small and with the inside in perspective | none |
| 14–15 | `p14-p15-spool-holder-loading.png` | Spool on the holder, RFID plate, PTFE entry | Three-quarter | none |
| 2 | `p02-product-photo.png` | Product photograph, front three-quarter | Three-quarter | none |

Pictures extracted to `img/` from pp. 4, 5 and 12 lost their transparency and come out light-on-black; use the page crops for those.

## What the manual does not give

For a reference sheet, these still need a caliper or another source: every dimension of the waste chute and its rear opening; grille diameter, pitch and height; fan sizes; rear panel screw pattern; spool holder screw size and hole spacing; port positions; whether 640 mm includes the feet; toolhead envelope; rated power.
