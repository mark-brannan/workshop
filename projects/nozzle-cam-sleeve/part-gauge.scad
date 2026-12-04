// Bore gauge for the nozzle camera sleeve: three short rings, bores 0.2, 0.4 and 0.6 mm over the head.
// Slide the 5.5 mm head into each; the one that slips freely without rattling sets bore_clear in model.scad.
// parts: gauge-bore-0p2, gauge-bore-0p4, gauge-bore-0p6
/* [Camera head] */
head_d = 5.5;        // mm (pencil: to be calipered)
od = 11;             // mm
h = 8;               // mm
$fn = 96;
for (i = [0 : 2])
    translate([(i - 1) * (od + 3), 0, 0])
        difference() {
            cylinder(d = od, h = h);
            translate([0, 0, -1]) cylinder(d = head_d + 0.2 * (i + 1), h = h + 2);
        }
