# Onefinity dimensions: Foreman Pro (BB controller) and shared parts

Collected 2026-12-10. Every number in mm, the original in brackets.
Tags: **M** manufacturer-published (manual, drawing or a post by the `OnefinityCNC` staff account),
**C** community-measured (poster named), **NF** looked for, not found.
A "figure reading" was scaled off a drawing by the agent; its estimated error is given.
Every number here is pencil (AGENTS.md, Measurements and fits) until a reading on this shop's machine agrees; a fit that turns on one gets a gauge first.
The drawings themselves are Onefinity's and the forum posters'; they are linked, not copied here.

Shared parts, as far as the record says: the Foreman Pro is "a Journeyman with one X-50 rail and two Y-50 rails"
(C, 349iq2345, [t/29678](https://forum.onefinitycnc.com/t/dimensions-are-missing-for-elite-foreman/29678)), and PRO and Elite machines "come standard with the Z-20" (M, [t/24680](https://forum.onefinitycnc.com/t/what-size-spindle-mount-should-you-order-80mm-vs-65mm/24680)).
The PRO manual's own Foreman page is blank, so the Foreman footprint below comes from the Elite Foreman drawing and the QCW Foreman drawing; the Elite has different motors (closed loop) and a MASSO controller, so its end and motor overhangs may differ from the Pro's.

Sources, short names:
- **PRO manual** = Installation and Operation Instructions, Onefinity CNC PRO Series Models, REV 2.8.24, https://www.onefinitycnc.com/_files/ugd/1cee9f_668690d38360429ca183baacb1a274a3.pdf
- **Z-20 manual** = Installation and Operation Instructions, Z-20 Heavy Duty Slider (Nov 2023), https://www.onefinitycnc.com/_files/ugd/1cee9f_e4e90ffe709a40f096b690e5e28be43b.pdf
- **Elite manual** = Onefinity Elite Series REV 02.12.24, https://www.onefinitycnc.com/_files/ugd/1cee9f_11486493866543b388bd72ccac5c5b95.pdf
- **QCW Foreman** = QCW Frame, Foreman Version, https://www.onefinitycnc.com/_files/ugd/1cee9f_5eb23fafd30e45cea0a3f2af3f979c21.pdf
- **Fasteners** = "Common Bolt / Screw Types on the Onefinity", staff post, https://forum.onefinitycnc.com/t/common-bolt-screw-types-on-the-onefinity/3057

## 1. Z slider (Z-20), spindle mount, dust shoe

| Item | mm (original) | Tag | Source |
|---|---|---|---|
| Z-20 back plate height, "A" | 244.5 (9-5/8 in) | M | Z-20 manual p12 |
| Z-20 carriage height, "B" | 79.4 (3-1/8 in) | M | Z-20 manual p12 |
| Z-20 mounting-hole pitch along Z, "C" (the side columns of holes) | 22.2 (7/8 in) | M | Z-20 manual p12 |
| Same pitch, as a user felt it: "move the Z slider up a notch for the 22mm height gain" | 22 | C, ynot | https://forum.onefinitycnc.com/t/raising-z-slider/37835 |
| Gantry mounting positions on the Z-20: "5 mounting holes on bottom and 4 on the top" (Z-16: 3 and 3) | count | M | https://forum.onefinitycnc.com/t/z-20-vs-z-16-z-slider-physical-differences/22370 |
| "4 mounting positions" | count | M | Z-20 announcement, https://forum.onefinitycnc.com/t/introducing-the-z-20-heavy-duty-z-slider-november-2022/16622 |
| Z-20 to X gantry bolts | 4 x M5 socket head x 20 | M | Fasteners |
| Z-20 accessory mounting holes | "M5 thread pattern" | M | Fasteners |
| Laser attachment, 4 holes on front of Z slider | M5 x 12 low-head furniture bolt | M | Fasteners |
| Z-20 slider width (plate) | 139.98 [5.511 in] | M | Elite manual p20 |
| Z-20 slider width, "C" on the PRO gantry view | 139.7 (5-1/2 in) | M | PRO manual p15 |
| Z-20 plate width, figure reading | 138.9 (5.47 in), ±3 | figure reading | Z-20 manual p12 (scaled from A) |
| Distance between the two columns of gantry holes, centres, figure reading | 95 (3.74 in), ±3 | figure reading | Z-20 manual p12 |
| Holes per column | 10, count partly hidden behind the carriage in the drawing; staff photo shows 5 + 4 positions | figure reading | Z-20 manual p12 |
| Top of plate ("A" top line) to first hole centre, figure reading | 31 (1.22 in), ±3 | figure reading | Z-20 manual p12 |
| Two long slots near the plate's side edges: centre-to-centre, figure reading | 121 (4.75 in), ±3 | figure reading | Z-20 manual p12 |
| Same slots: length, figure reading | 193 (7.59 in), ±4 | figure reading | Z-20 manual p12 |
| Purpose of those slots | NF. Agent's guess: the Suckit arm rails ("Suckit Dust Boot Mount" is labelled there on p11) | NF | Z-20 manual p11 |
| 4 small holes on the Z-20 carriage face as drawn, spacing across x along Z, figure reading | 37.8 x 25.2 (1.49 x 0.99 in), ±3 each | figure reading | Z-20 manual p12 |
| Spindle mount face holes, 65 mm mount: A1 x B1 | 38 x 25, "+/- 1 mm"; "Using non-digital calipers it looks like" | C, TMToronto | https://forum.onefinitycnc.com/t/hole-pattern-for-65mm-spindle-mount/11211 |
| Spindle mount face holes, 80 mm mount | "looks to be 38 mm for both A1 and B1" | C, TMToronto | same |
| Those holes: thread and depth | M5, through the mount; "will accept 12mm of thread. Perhaps 10 mm to be on the safe side so the screws do not hit the router body" | C, TMToronto | same |
| Spindle mount face: 4 accessory holes (photo, arrowed) | count; thread per row above | M | Fasteners photo |
| Mount clamp bolts ("squeezing the mount together"), Z-20 Gen 2 | 2 x M5 x 30 | M | Fasteners |
| Spindle bore | 65 or 80 (named sizes) | M | t/24680 |
| Mount back face to bore centre, 65 and 80 mm mounts on Z-20 | 88.9 (3.5 in); "slight variation between the two at .045"" (1.14) | M | https://forum.onefinitycnc.com/t/stick-out-differences-between-the-65-and-80mm-mounts-on-the-z-20-z-slider/26454 |
| Back of slider mounting plate to 80 mm bore centre, Z-20 | 91.82 (3.615 in) | M, relayed by BuckeyeDennis ("Onefinity Support's final measurements"; "I confirmed those numbers") | https://forum.onefinitycnc.com/t/80-mm-spindle-bit-location/33068 |
| Back of slider mounting plate to 65 mm bore centre, Z-16 | 70.28 (2.767 in) | M, relayed by BuckeyeDennis | same |
| Offset Z-16 65 mm to Z-20 80 mm | 21.3 (.84 in) staff; 21.54 (.848 in) BuckeyeDennis | M / C | t/26454, t/33068 |
| Z-20 baseplate thicker than Z-16 by | 6.35 (1/4 in) | C, BuckeyeDennis | t/33068 |
| Z-20 protrudes beyond Z-16 | "approximately 3/4"" (19.05) | M | Z-20 manual p16 |
| 80 vs 65 mm mount centreline shift on Z-16 | "19/32", or about 15mm" (15.08); "I would not suggest using this to machine parts" | C, mchoonmaker | https://forum.onefinitycnc.com/t/cutting-area-location/1586 |
| Z-16 slider: vertical span of side holes | "136mm" | C, Chopski ("through the center of the bolt heads", "as close as I could get them") | https://forum.onefinitycnc.com/t/z-axis-mount-bolt-hole-spacings/1389 |
| Z-16 slider: horizontal span between hole columns | "92mm" | C, Chopski | same |
| Z-20 rods | 20 diameter | M | t/22370 |
| Z-20 ball screw | 16 dia, 10 pitch ("16/10") | M | t/22370 |
| Z-20 motor | NEMA 23, 75 tall (Z-16: 55) | M | t/22370 |
| Z-20 cutting distance | 158.75 (6-1/4 in) | M | Z-20 manual p12 |
| Z-20 total travel | 165 (6-1/2 in), "35mm increase over the standard Z slider" | M | t/16622 |
| Z-20 mounting position on the gantry | staff: "no issue raising it to the top most position. We recommend doing so for spindles, and the lowest for the makita router" | M | t/37835 |
| Crash in lower positions: on a Woodworker Pro X50 "all mounting positions except one caused a crash"; highest position leaves clearance to the X linear bearing at X home | "about 1/8 inch clearance" (3.2) | C, OhioMike | t/33068 |
| Suckit dust boot on Z-20 | needs the supplied arm spacers (longer thumb screw) | M | Z-20 manual p16 |
| Suckit router shield screw | #6-32 x 1/4 in button head | M | Fasteners |
| Dust shoe mounting points: positions and sizes | NF | NF | |
| Z plate (carriage) full hole drawing with hole diameters | NF | NF | |

## 2. Gantry, rails, rail ends, feet, footprint

| Item | mm (original) | Tag | Source |
|---|---|---|---|
| Rail shafts | 50 dia (X-50, Y-50) and 35 dia (X-35, Y-35), chrome-plated hollow steel | C, 349iq2345 (captioning a stock photo) | https://forum.onefinitycnc.com/t/are-y-axis-and-x-axis-perfect-90-degrees/18214 |
| Foreman rails | one X-50, two Y-50 | C, 349iq2345 | t/29678 |
| X and Y ball screws | 16 | M | PRO manual p15 |
| **Elite Foreman** overall, X (incl. X motor) | 1607.831 [63.300 in] | M | Elite manual p20 |
| Elite Foreman overall, Y | 1570.965 [61.849 in] | M | Elite manual p20 |
| Elite Foreman overall height | 587.863 [23.144 in] | M | Elite manual p20 |
| Elite Foreman, table to bottom of the gantry/slider as drawn | 186.548 [7.344 in] | M | Elite manual p20 |
| Elite Foreman cutting area | X 1220.8 (48-1/16 in), Y 1238.3 (48-3/4 in), "Z Axis (Gantry Clearance): 7 inches" (177.8) | M | Elite manual p17 |
| Foreman Pro (BB) dimension page | blank in the PRO manual (p18), both builds | NF | PRO manual |
| Foreman: "build an oversize (62 x 62) table and let the parts fall where they may" | 1575 x 1575 (62 x 62 in), Onefinity's Facebook advice as paraphrased | C, BobLaLonde | t/29678 |
| **QCW Foreman** frame overall, X | 1549.81 (61.016 in) | M | QCW Foreman p12 |
| QCW Foreman frame overall, Y | 1482.09 (58.35 in), "DOES NOT INCLUDE .25" THICK BOLT HEADS" (6.35) | M | QCW Foreman p12 |
| QCW Foreman: between the Y-foot block hole rows (front to back) | 1382.73 (54.438 in) | M | QCW Foreman p12 |
| QCW Foreman: block edge to first T-track | 48.64 (1.915 in) | M | QCW Foreman p12 |
| QCW Foreman: T-track spacings | 422.66 (16.640 in) x2 | M | QCW Foreman p12 |
| QCW Foreman: MDF span across | 1250.24 (49.222 in) | M | QCW Foreman p12 |
| QCW Foreman: MDF widths | sides 250.8 (9-7/8 in), centre x3 222.25 (8-3/4 in); length 1219.2 (48 in) | M | QCW Foreman p12 |
| QCW Foreman: MDF hole pitch along Y | 141.86 (5.585 in), 196.85 (7-3/4 in), 101.6 (4 in) | M | QCW Foreman p12 |
| QCW Foreman: MDF hole columns | 180.39 (7.102 in) apart; 20.93 (.824 in) from track | M | QCW Foreman p12 |
| QCW MDF hold-down holes | 6.35 (1/4 in) thru, counterbore 12.7 (1/2 in) x 9.53 (3/8 in) deep | M | QCW Foreman p12 |
| QCW frame height | 64.85 (2.553 in); 47.35 (1.864 in) to the second line | M | QCW Foreman p12 |
| **Y-rail foot on QCW block ("Detail B")**: hole spacing X x Y | 80.31 x 40.92 (3.162 x 1.611 in) | M | QCW Foreman p12 |
| Same: holes | 4x dia 5.00 (.197 in) x 14.99 (.590) deep, tapped M6x1.0-6H x 11.99 (.472) deep | M | QCW Foreman p12 |
| Y feet to QCW blocks | 16 x M6 x 22 | M | Fasteners |
| X rail to Y gantry blocks | 8 x M6 x 22 | M | Fasteners |
| **Y-rail foot (PRO Woodworker, "Detail A")**: foot width | 101.6 (4.000 in) | M | PRO manual p16 |
| Same: hole spacing X x Y | 80.34 x 40.92 (3.163 x 1.611 in) | M | PRO manual p16 |
| Same: hole centre to foot side edge; to foot end edge | 10.64 (.419 in); 8.74 (.344 in) | M | PRO manual p16 |
| Elite Woodworker/Journeyman Detail A (fractional) | 101.6 (4 in), 80.96 (3-3/16), 41.27 (1-5/8), 58.74 (2-5/16), 11.11 (7/16) | M | Elite manual p18-19 |
| Foot hole diameter (Y-rail foot, through) | NF; the QCW thread (M6) implies an M6 clearance | NF | |
| Y-50 foot: same pattern as Y-35? | NF directly. The QCW Foreman block (3.162 x 1.611) matches the Woodworker foot (3.163 x 1.611) to 0.001 in | NF | |
| PRO Woodworker footprint (for scale) | X 1118.84 (44.049) overall feet, 915.64 (36.049) between feet; Y 1129.61 (44.473), 1075.61 (42.347), 958.85 (37.750) between feet | M | PRO manual p16 |
| PRO Woodworker gantry: A, B, C, D | 1152.5 (45-3/8), 958.85 (37-3/4), 139.7 (5-1/2), D adjustable 103.98 (4-3/32) or 138.11 (5-7/16) | M | PRO manual p15 |
| Elite Journeyman | X 1525.59 (60-1/16), 1322.39 (52-1/16) between feet, 1608.14 (63-5/16) "NOT INCLUDING MOTOR WIRES"; Y 1165.22 (45-7/8) "NOT INCLUDING WIRES", 1076.33 (42-3/8), 958.85 (37-3/4); height 546.1 ("21.5" APROX.") | M | Elite manual p19 |
| Gen 1 Woodworker (X-35) | 1156.18 (45.519), 1123.80 (44.244), 921.99 (36.299); 965.2 (38.000), 1081.96 (42.597), 1135.96 (44.723) | M | t/35 |
| Gen 1 vs manual discrepancy: "A: 45 5/8" vs 45 3/8", B: 38 vs 37.75" | as quoted | C, cyberreefguru | t/1586 |
| Cutting area from rail bases (Gen 1 Woodworker, 65 mm router): 47.6 (1-7/8 in) in from inside of each Y-rail base; 31.75 (1-1/4 in) back from front of Y-rail base; 171.45 (6-3/4 in) at the back | as given | C, mitzpellic (beta tester) | t/1586 |
| Y blocks: measured 958.85 (37-3/4 in) between X blocks; 960.4 (37-13/16) between Y blocks | as given | C, rich.ingle | t/18214 |
| Drag chain to raceway bolts | M4-0.7 | M | Fasteners |
| Drag chain mount hole pattern, raceway section | NF | NF | |
| X rail and Y rail end plate drawings (holes, outline) | NF beyond the foot patterns above | NF | |
| Recommended table | "4' x 5'" (1219 x 1524), Woodworker/Journeyman context | M | PRO manual, assembly step 1 |
| Wasteboard | min 19.05 (3/4 in); "build up ... to a thickness of 2-1/2"- 3"" (63.5-76.2), leaving "approximately 3"" (76.2) gantry clearance | M | PRO manual p34 |

## 3. BB controller case (non-Elite)

| Item | mm (original) | Tag | Source |
|---|---|---|---|
| Case length (front to back, body) | 250.83 (9.875 in) | M | PRO manual p16 drawing |
| Width over the side flanges | 196.85 (7.750 in) | M | PRO manual p16 |
| **Flange hole spacing, across (side to side)** | **182.25 (7.175 in)** | M | PRO manual p16 |
| **Flange hole spacing, along the length** | **196.85 (7.750 in)** | M | PRO manual p16 |
| End of case to first flange hole centre | 25.4 (1.000 in), dimensioned from the front (e-stop) end in the drawing | M | PRO manual p16 |
| Flange holes per case | 4 (2 per flange) | M | PRO manual p16 |
| **Flange hole diameter** | not dimensioned (NF). Figure reading: drawn ring about 5.6-7.4 (0.22-0.29 in) outer; the agent would size for M5/#10 to 1/4 in, gauge first | NF / figure reading, ±1 | PRO manual p16 |
| Hole centre to flange outer edge, figure reading | 7.1 (0.28 in), ±1 | figure reading | PRO manual p16 |
| Flange width (outer edge to case wall), figure reading | 14 (0.56 in), ±1.5 | figure reading | PRO manual p16 |
| Height | 95.25 (3-3/4 in) "high (add 1-1/8" for emergency switch)" (28.6) | C, blaghislain | https://forum.onefinitycnc.com/t/dimensions-for-controller/585 |
| Width | 196.85 (7-3/4 in) | C, blaghislain (agrees with M) | t/585 |
| Length | 247.65 (9-3/4 in) "(add 0-1/4" for front on-off switch and add another 4" (approx) space to the back to connect accessories like joystick dongle or breakout board adapter)" (6.35; ~101.6) | C, blaghislain | t/585 |
| Length | 247.65 ("9 3/4 inches", tape measure) | C, MyersWoodshop | t/585 |
| Top: "the two holes on top are made to hold the laser add on control board" | positions NF | C, MyersWoodshop | t/585 |
| Stock Buildbotics enclosure, for contrast (not the Onefinity case): 190 over flanges, 159.7 body, 155 deep, keyhole slots | as drawn, mm | C (screenshot of buildbotics.com) | t/585 |

## 4. Touchscreens, probe, accessories

| Item | mm (original) | Tag | Source |
|---|---|---|---|
| 7 in screen outline and mounting holes | NF | NF | |
| 8 in screen (T0808A): panel inset cutout | 203.71 x 129.29 (8.020 x 5.090 in), corners 3.81 (.150 in) x 45° | C, Machinist | https://forum.onefinitycnc.com/t/dimensional-addendum-to-t0808a-user-manual/12753 |
| 10 in and 10.8 in screen outlines and holes | NF | NF | |
| VESA pattern on any Onefinity screen | NF ("what is needed even with the 10" monitor is the standard vesa bolt pattern", a user's wish, not a spec) | NF | https://forum.onefinitycnc.com/t/that-pesky-monitor-mount-solved/8338 |
| Touch screen mount hardware | 4 x M5 x 70 bolts, 4 x M5 nylon locking nuts | M | Fasteners |
| Screen on PRO Woodworker drawing: front Y foot to screen, as drawn | 142.88 (5.625 in) | M | PRO manual p16 |
| Screen power: 7 and 8 in, 12 V wall adapter; 10 in, USB-C 5 V 3 A | as stated | M | PRO manual, assembly |
| XYZ touch probe block | 63.5 x 63.5 x 19 | C, Tuvix72 | https://forum.onefinitycnc.com/t/dimensions-of-onefinity-3-axis-xyz-touch-probe/21219 |
| Touch probe official drawing | NF | NF | |
| Eazy-Z tool setter (Elite/MASSO accessory) base | 50.8 x 30.18 (2.000 x 1.188 in) | M | Eazy-Z manual p11 |
| Eazy-Z holes | 2 x dia 5.26 [5.250] (.207 in), 42.29 (1.665 in) apart | M | Eazy-Z manual p11 |
| Eazy-Z cap and height | cap dia 30.0 (1.181 in); height 36.32 (1.430 in); base 16.97 (.668 in) | M | Eazy-Z manual p11 |
| Stiffy (3rd X rail) bolts | 2 x M5-0.8 x 16 (ends), 2 x M6-1.0 x 14 (gantry), 2 x M6x6 | M | Fasteners |
| Stiffy drawing | NF (manual has a render only) | NF | X-50 Stiffy manual |
| Spoilboard / T-track table / torsion box | QCW Foreman rows in section 2; torsion box NF | M / NF | |
| Set screws, bearings in X50/X35 gantry blocks | M5 x 0.8 x 4, flat tip (McMaster 92605A227) | M | Fasteners |

## Not reached

Printables and MakerWorld model pages refuse scripted fetches; models drawn to fit (80 mm mount 247288, probe mount 324437, MakerWorld 1700412 that "recreates the mounting points on a onefinity CNC z-axis") were not read.
Reddit r/onefinity: one search, no measurements surfaced.
