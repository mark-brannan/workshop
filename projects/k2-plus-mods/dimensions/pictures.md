# K2 Plus: read off the pictures (2026-12-09)

Everything here is pencil: read off Creality's pictures and one third-party sketch, none of it off the printer.
Frame for the back panel: seen from behind, origin at the centre of the middle fan grille, x right, y up, mm.

Sources. They are Creality's and a third party's pictures, so they are not in this repo:

| Short name | File | What it is |
|---|---|---|
| photo | `creality-photo-rear-with-cfs.webp` | Creality's product picture of the back, 900 x 1399 px, CFS on top. Marketing; may be a render of a pre-production design |
| sketch | `fusion-sketch-rear-ports-and-chute.webp` | photo of a screen: a third-party CAD sketch, three circles and a rectangle, with printed dimensions |
| manual | `manual-fig-front-and-rear-labelled.png`, `manual-fig-spool-holder-rear.jpg` | the manual's line drawings, three-quarter views |
| exploded | `creality-parts-exploded-view.jpg` | Creality's spare-parts exploded view |
| manual PDF | `k2-plus-manual-3725486.pdf` | "Pinter size 495*515*640mm" (Equipment Specifications) |

## Headlines

| Feature | Value (mm) | ± | Source picture | Method |
|---|---|---|---|---|
| Chute exit as pictured (black rectangle), size | 39.7 wide x 32.8 tall | 0.8 | photo | edge crossings to 0.1 px, scale a (scale b: 40.2 x 33.3) |
| Chute exit as pictured, x | 17.3 to 56.9 | 0.5, 1.1 | photo | same |
| Chute exit as pictured, y | 52.2 to 85.0 | 1.0, 1.5 | photo | same |
| Chute rectangle as sketched, size | 46.00 x 42.00 | printed | sketch | read |
| Chute rectangle as sketched, x | 17.5 to 63.5 | 0.2 | sketch | not dimensioned; read against the sketch's 5 mm grid |
| Chute rectangle as sketched, y | 43.40 to 85.40 | printed | sketch | 43.40 + 42.00 |
| Fastening points beside the chute, sketched | (15.0, 67.05) and (66.0, 67.05), 50.95 apart | x 0.2 | sketch | 50.95 and 23.65 printed; x from the grid |
| Features beside the chute, pictured | notches at (14.5, 64.7) and (59.7, 66.1), 45.2 apart | 1.7 | photo | 2 px dark lines, 10 to 14 mm long, 2.8 outside each edge |
| Screw left of the chute, pictured | (-0.5, 63.6) | 1.5 | photo | centroid; the manual drawing shows a dot in the same place |
| Outer grilles, centre to centre | 207.70 | printed | sketch | read. The mesh (1503481) has 210 |
| Same, by the photo alone | 210.8 by the 495 width; 206.5 by the 640 height | 3 | photo | 302.5 px between fitted centres; cannot tell 207.7 from 210 |
| Left grille to middle, middle to right | 105.7, 102.0 | 1.0, 1.2 | photo | circle fits; scale a fixes only their sum |
| Grille, perforated field | Ø 79.7, 79.9, 78.5 (left, middle, right) | 1.5 | photo | circle through the outermost holes (scale b: 80.8, 81.1, 79.7) |
| Circle as sketched | Ø 90.00 | printed | sketch | printed for the middle one; the other two read 89.5 to 89.7 off the grid |
| Dark back panel | 437.4 wide x 579.6 tall; corners about R8 | 7, 9; 2 | photo | edge crossings (scale b: 443.9 x 588.2) |
| Dark back panel, edges | x -219.5 to 217.9; y -296.9 to 282.6 | 3.5, 4.7 | photo | same |
| Body outline | 487.8 wide; 644.1 top to feet, 628.8 top to body | 9, 11 | photo | scale a. Published: 495 and 640 |

## Where the pictures agree and disagree

| Question | Mesh 1503481 (prior) | Sketch | Photo | Manual drawing |
|---|---|---|---|---|
| Chute left edge, x | 17.5 | 17.5 | 17.3 ± 0.5 | |
| Chute top edge, y | 85 | 85.40 | 85.0 ± 1.5 | |
| Chute right edge, x | 63.5 | 63.5 | 56.9 ± 1.1 | |
| Chute bottom edge, y | 43 | 43.40 | 52.2 ± 1.0 | |
| Chute width over one grille pitch | 0.44 | 0.443 | 0.382 | 0.43 ± 0.03 |
| Chute width over height | 1.10 | 1.095 | 1.21 | 1.12 ± 0.11 |
| Fastening beside the chute | screws (15.0, 67.1), (66.0, 67.1) | points (15.0, 67.05), (66.0, 67.05) | notches (14.5, 64.7), (59.7, 66.1); no screw heads there | a tab each side at mid height |
| Screw at about (0, 64) | not in the mesh numbers | not drawn | yes | yes, a dot |
| Outer grilles apart | 210 | 207.70 | 206.5 to 210.8 | |
| Middle grille midway | yes (ports at ±105) | yes, to 0.1 | no: 105.7 left, 102.0 right | looks even; too coarse to say |
| Grille Ø over one pitch | 0.86 (90 port) | 0.867 | 0.77 (holes) | 0.86 ± 0.04, drawn as radial slots |

- The sketch's rectangle and points match the mesh to 0.1 mm, so the sketch is the same numbers again, not a second witness. Its 207.70 is the one place it differs from the mesh (210).
- The photo's chute shares the sketch's top-left corner; its right edge is 6.6 further in and its bottom edge 8.8 higher. The features beside it move in with it (45.2 apart against 50.95). Either the picture shows an earlier or different chute, or the black rectangle is the mouth inside a 46 x 42 opening. The manual drawing's proportions sit nearer the sketch. The pictures cannot settle it.
- The photo's grille is round holes in a field about 80 across; the manual draws radial slots about 90 across. A Ø90 port covers either.
- The left and right grilles sit 3.7 ± 1.0 apart from symmetric in the photo, while the panel screws are symmetric about the middle grille to about 1 (-149.0 and 148.3; -214.0 and 214.6; -149.3 and 148.2), so it is not the camera. Left 105 and right 102.7 would give both the mesh's 105 and the sketch's 207.70; that is a guess of the agent's.

## The CAD sketch

Every printed dimension:

| Printed | Spans |
|---|---|
| 207.70 | horizontal, centre point of the left circle to centre point of the right circle; a witness line drops from each centre |
| Ø90.00 | the middle circle, leader along a diameter through the origin |
| 46.00 | the rectangle's width, left edge to right edge |
| 42.00 | the rectangle's height, bottom edge to top edge |
| 43.40 | vertical, from the horizontal centreline through the circle centres up to the rectangle's bottom edge |
| 23.65 | vertical, from the rectangle's bottom edge up to the dashed line that carries the two points |
| 50.95 | horizontal, between the two small points, one either side of the rectangle; a witness line drops from each point |

Not dimensioned, and read here against the sketch's own grid (a line every 5 mm, labelled every 25):

| Feature | Value (mm) | ± | Source picture | Method |
|---|---|---|---|---|
| Rectangle, left and right edge, x | 17.5, 63.5 | 0.2 | sketch | interpolated between the grid lines either side, at two heights (17.52, 17.52; 63.49, 63.48) |
| Rectangle centreline (dashed), x | 40.5 | 0.2 | sketch | same |
| The two points, x | 15.0, 66.0 | 0.2 | sketch | dot centroids against the grid: 2.5 outside each edge, centred on the rectangle |
| Left and right circle centres, x | -103.9, 103.85 | 0.15 | sketch | same: the middle circle is at the midpoint |
| Left, middle, right circle Ø | 89.7, 89.7, 89.5 | 0.4 | sketch | edge crossings against the grid; all three drawn alike |
| Check of the method | 43.44, 85.38, 67.08 against the printed 43.40, 85.40, 67.05; width 45.97 against 46.00 | 0.05 | sketch | the grid reads the printed numbers back |

The sketch says nothing about depth, the panel, the screws' size, or what the circles are (port, fan or grille).

## The product photo

Scale, three ways:

| Feature | Value (mm) | ± | Source picture | Method |
|---|---|---|---|---|
| Scale a, used above | 0.6866 mm/px | 0.4% in itself | photo, sketch | 207.70 over 302.5 px between the fitted centres of the outer grilles |
| Scale b | 0.6968 mm/px (1.5% over a) | 1.5% | photo, manual PDF | 495 over 710.4 px, the body outline's width at the grille row. Which of 495 x 515 x 640 is the width is the agent's reading; not in `equipment.md` or `projects/k2-plus-mods/` |
| Height check | 0.6825 mm/px (0.6% under a) | 1.5% | photo, manual PDF | 640 over 937.7 px, top of the body to the bottom of the feet |

Scale b reads high for a known reason: the body's outline lies a corner chamfer's depth further from the camera than the panel. Take ± as the pixel error plus 1.5% of the distance from the origin.

Distortion:

| Feature | Value | ± | Source picture | Method |
|---|---|---|---|---|
| Left to middle, middle to right | 153.9 px, 148.6 px | 1.5 px | photo | not equal; see above |
| Verticals | panel 640.0 px wide at its top, 635.1 px 680 px lower | 0.2 px | photo | lean in 0.75 px per 100 px; corrected in every number |
| Straightness | panel sides straight to 0.1 px rms, top edge level to 0.1 px | | photo | line fits: no lens distortion to measure |

Screws, holes and fittings (scale a; scale b in the last column):

| Feature | Value (mm) | ± | Source picture | Method |
|---|---|---|---|---|
| Panel screw, top left | (-149.0, 275.6) | 4.7 | photo | centroid; b (-151.2, 279.7) |
| Panel screw, top right | (148.3, 275.7) | 4.7 | photo | centroid; b (150.5, 279.8) |
| Panel screw, upper left, inboard | (-153.7, 236.5) | 4.1 | photo | centroid; b (-156.0, 240.0) |
| Dimple, upper left (faint) | (-139.6, 251.3) | 4.8 | photo | centroid; b (-141.7, 255.0) |
| Panel screw, left edge, upper | (-214.0, 140.9) | 3.8 | photo | centroid; b (-217.2, 143.0) |
| Panel screw, right edge, upper | (214.6, 141.1) | 3.8 | photo | centroid; b (217.8, 143.2) |
| Left edge pair, upper | (-213.8, 85.8) | 3.8 | photo | centroid; b (-217.0, 87.1). Left edge only; the manual puts the spool holder's bracket here |
| Left edge pair, lower | (-213.7, 56.3) | 3.8 | photo | centroid; b (-216.8, 57.2). 29.5 below its partner |
| Screw left of the chute | (-0.5, 63.6) | 1.5 | photo | centroid; b (-0.5, 64.5) |
| Screw or hole below the middle grille | (-0.7, -149.2) | 2.8 | photo | centroid; b (-0.7, -151.4); the manual shows a dot there |
| Panel screw, left edge, lower | (-214.2, -155.5) | 3.8 | photo | centroid; b (-217.3, -157.8) |
| Panel screw, right edge, lower | (214.2, -155.5) | 3.8 | photo | centroid; b (217.4, -157.8) |
| Panel screw, bottom left | (-149.3, -290.3) | 4.9 | photo | centroid; b (-151.5, -294.6) |
| Panel screw, bottom right | (148.2, -290.6) | 4.9 | photo | centroid; b (150.4, -294.9) |
| Frame screw, left rim (on the silver frame) | (-225.8, 207.1) | 3.9 | photo | centroid; b (-229.2, 210.2) |
| Frame screw, right rim | (224.8, 167.4) | 3.9 | photo | centroid; b (228.2, 169.9) |
| Power module screw, above the switch | (164.7, -194.9) | 3.5 | photo | centroid; b (167.2, -197.8) |
| Power module screw, below the socket | (164.3, -252.0) | 4.3 | photo | centroid; b (166.7, -255.8) |
| Power switch, red rocker | 14.5 x 9.7 at x 157.5 to 172.0, y -214.7 to -205.1 | 3.5 | photo | red pixels' box |
| Power socket | about 26 x 19, centre (165.7, -239.3) | 5 | photo | outline of the recess; the plug hides the socket |
| RS-485 port | centre (-155.0, -233.1) | 5 | photo | a plug hides it; centre only |
| Ethernet port | 16.4 x 13.4 at x -163.7 to -147.3, y -277.4 to -264.0 | 4 | photo | edges off the 8x crop. An RJ45 face is about 16 x 13.5: scale a holds here to about 4% |
| Rating label | 77.9 x 47.4 at x -129.3 to -51.4, y -276.3 to -228.9 | 4 | photo | white border, 8x crop |
| PTFE tube joint | 35.5 wide at x -66.5 to -31.0, y 282.5 to 289.3 | 5 | photo | on the frame's top rim, above the panel |

The panel's own centreline is at x = -0.8 ± 0.5: the middle grille is on it.
The cord from the CFS crosses the right grille and the panel at about x = 125 to 130; nothing is hidden behind it but part of that grille.

## The manual's line drawings

- Rear, seen from behind: three round grilles in a row at mid height. The waste chute is a box up and to the right of the middle grille, between it and the right one, drawn with a diagonal across it and a small tab on each side at mid height. A dot sits just left of the box (the photo's screw), another below the middle grille (the photo's hole), and two small dots above the box that the photo does not show.
- Lower left: the Creality 485 cable port above the Ethernet port. Lower right: the power switch above the power socket, in one stadium-shaped module. Top rim, left of centre: the PTFE tube joint. All four match the photo.
- The spool holder hangs on the rear panel's left edge at about the chute's height and points sideways, past the side panel; the USB port and the RFID reader are high on that side panel. The photo's left-edge screw pair is at the same height.
- Front: two exhaust fans with the chamber heating fan between them. So behind, the outer grilles are the exhausts and the middle one is the heater's.
- Measurable: no. Three-quarter views at 120 dpi; one grille pitch is 34 px. Ratios come out to about ± 10%, which is the last column of the table above; good for order and side, not for a dimension.
- `manual-fig-toolhead-labelled.png` and `manual-fig-extruder-cover.png` show the toolhead (cutter, heat break fan, model fan, levelling sensor, hot end, nozzle camera) and its cover; nothing of the back.

The exploded view's third drawing shows the back with the panel off: a fan each side of a perforated box, a duct between the middle and the right fan where the chute is, mainboard and power supply below. Not to scale.

## Spare parts and part numbers

From `creality-parts-exploded-view.jpg`; each number read at 6x. No digit in doubt. No back panel, chute or exhaust fan is listed.

| English name | Chinese name | Number |
|---|---|---|
| K2 Plus Extruder Motor | K2 Plus挤出电机 | 4004100081 |
| K2 Plus material break detection module | K2 Plus断料检测模块 | 4001090035 |
| K2 Plus Nozzle Camera | K2 Plus喷嘴摄像头 | 4004010272 |
| K2 Plus Extruded Front Shell Kit | K2 Plus挤出前壳套件 | 4001020081 |
| K2 Plus Extrusion Gear Kit | K2 Plus挤出齿轮套件 | 4004120025 |
| K2 Plus Axial-tech Fan Kit | K2 Plus轴流风扇套件 | 4004110135 |
| K2 Plus throat cooling fan | K2 Plus喉管散热风扇 | 4004110136 |
| K2 Plus Strain Gauge | K2 Plus应变片 | 4001010038 |
| K2 Plus LED Light Kit | K2 Plus LED灯套件 | 4004010273 |
| K2 Plus Mouth Wipe Strips | K2 Plus擦嘴胶条 | 4004010266 |
| K2 Plus Ceramic Heater Kit | K2 Plus陶瓷加热头套件 | 4001030145 |
| K2 PLus integrated nozzle | K2 Plus一体化喷嘴 | 4008030073 |
| K2 Plus Model Fan Cooling Module | K2 Plus模型风扇散热模块 | 4004110137 |
| Display Kit | 显示屏套件 | 4001050089 |
| K2 Plus Cavity Camera | K2 Plus腔体摄像头 | 4004010260 |
| Heated bed kit | 热床板套件 | 4001040060 |
| K2 Plus Cutter Pusher | K2 Plus切刀推杆 | 4004160027 |
| K2 Plus PEI Frosted Platform Board | K2 Plus PEI磨砂平台板 | 4004090129 |
| K2 Plus Front Door Kit | K2 Plus前门套件 | 4004010268 |
| K2 Plus Top Glass Kit | K2 Plus顶板玻璃套件 | 4004010267 |
| General Tool Kit | 通用工具包 | 4006010067 |
| Teflon tube + pneumatic connector | 铁氟龙管+气动接头 | 4004010261 |
| Lower computer motherboard | 下位机主板 | 4002020077 |
| K2 Plus Motherboard Cooling Fan | K2 Plus主板散热风扇 | 4004110138 |
| Power Supply | 开关电源 | 4004170014 |
| USA Standard Power Cord | 美规电源线 | 3103120029 |
| UK Standard Power Cord | 英规电源线 | 3103120074 |
| CN Standard Power Cord | 国标电源线 | 3103120071 |

## Pictures

| File | Caption |
|---|---|
| `k2-plus-rear-photo-annotated.png` (not in this repo: it is Creality's picture) | Creality's rear product picture with every measured point numbered and the mm frame drawn on it. Red dashes: the sketch's and mesh's 46 x 42 chute and its two points, for comparison. |
| [`rear-panel-layout.png`](rear-panel-layout.png) | The back panel as measured off that picture: panel and body outline, grilles, chute exit, screws, switch, socket, ports and label, with a larger view of the grille row and chute. Scale a. |
| `rear_photo_measurements.json` | Every point in pixels and in mm at both scales. |

Scripts, in `scripts/`: `grilles.py` (circle fits), `photo_edges.py` and `measure_rear.py` (edges, screws, scales), `draw_rear.py` (both pictures), `rows.py` (the ± column), `sketch_grid.py` and `sketch_circles.py` (the sketch's grid), `manual_rear.py`, `numstrips.py` (part numbers at 6x). Run as `uv run --project <workshop> python -I <script> <args>`.
