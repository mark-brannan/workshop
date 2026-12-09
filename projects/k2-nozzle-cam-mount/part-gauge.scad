// Bore gauge for the nozzle camera tube: three short rings of the tube's own section (1.6 wall),
// bores 5.6, 5.8 and 6.0. Slide the 5.4 mm head into each; the one it slides in and out of by hand
// without rattling sets bore_clear in model.scad (now 0.4, the middle ring).
// parts: gauge-bore-5p6, gauge-bore-5p8, gauge-bore-6p0
/* [Camera head] */
head_d = 5.4;        // mm, endoscope head diameter (owner, calipered 2026-12-04, pen)
wall = 1.6;          // mm, as model.scad
h = 8;               // mm
gap = 3;             // mm between rings
$fn = 96;
clears = [0.2, 0.4, 0.6];
od = head_d + clears[2] + 2 * wall;
for (i = [0 : 2])
    translate([(i - 1) * (od + gap), 0, 0])
        difference() {
            cylinder(d = head_d + clears[i] + 2 * wall, h = h);
            translate([0, 0, -1]) cylinder(d = head_d + clears[i], h = h + 2);
        }
