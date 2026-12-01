// A rigid nozzle wiper for the K2 Plus: a PTFE tube and a strip of brass brush in one line along the printer's lip.
// Modelled as it sits on the printer: X along the lip, Y out from the lip's front face, Z up, Z 0 the lip's top edge.
// Printed on its end, X up, so every wall is an extrusion and nothing overhangs.
// parts: nozzle-wiper
/* [Mount, pencil: the published K2 part with the slot widened] */
slot_w = 4.0;        // slot over the lip (published 3.0 was too narrow)
jaw = 4.0;           // back jaw thickness
drop = 17;           // jaw depth below the lip's top
screw_x = [5, 15];   // two mount screws along the lip
screw_z = -6.2;      // below the lip's top
screw_clear = 3.6;   // through the back jaw
screw_tap = 2.8;     // self-tapped into the front block
/* [Tube, pencil] */
tube_d = 4.0;
tube_y = 11;         // tube axis out from the lip's front face
tube_z = -0.3;       // tube axis above the lip's top: the one number that sets the wipe
tube_len = 18;       // channel length; a 16 to 18 tube
clip_wall = 1.4;
clip_open = 70;      // degrees each side of the top left open
m2_clear = 2.4;
/* [Brush trough, pencil] */
brush_len = 12;      // along the lip
brush_w = 10;        // across the handle
brush_deep = 10;
pinch_tap = 2.8;     // M3 pinch screw, self-tapped
/* [Body] */
tail = 3;            // body past the first screw end
head = 22;           // back jaw and rail end here
block_y = 16;
rail_y = 2.5;
rail_z = 2;
$fn = 64;

module tear(d) hull() { circle(d = d); translate([d / 2 * 1.414 - 0.01, 0]) square(0.01); }   // point toward +X, up in print
module hole_y(d, y0, y1, x, z) translate([x, y1, z]) rotate([90, 0, 0]) linear_extrude(y1 - y0) tear(d);

module front_profile() {   // drawn in (Y, Z)
    translate([0, -drop]) square([block_y, drop - 1]);
    translate([0, -drop]) square([rail_y, drop + rail_z]);
}
module clip_profile(solid) difference() {
    translate([tube_y, tube_z]) circle(d = tube_d + 2 * clip_wall);
    if (!solid) translate([tube_y, tube_z]) {
        circle(d = tube_d);
        polygon([[0, 0], [-10 * sin(clip_open), 10 * cos(clip_open)], [-10, 10], [10, 10], [10 * sin(clip_open), 10 * cos(clip_open)]]);
    }
}
module along_x(x0, x1) translate([x0, 0, 0]) rotate([90, 0, 90]) linear_extrude(x1 - x0) children();   // (Y, Z) profile run along X

module wiper() difference() {
    union() {
        along_x(-tail, head) front_profile();
        difference() {   // tube clip, its channel open at the far end
            along_x(-tail, head - 2) union() { clip_profile(true); }
            translate([-tail + 5, 0, 0]) along_x(0, head) hull() { translate([tube_y, tube_z]) circle(d = tube_d); }
            translate([-tail + 5, 0, 0]) along_x(0, head) translate([tube_y, tube_z])
                polygon([[0, 0], [-10 * sin(clip_open), 10 * cos(clip_open)], [-10, 10], [10, 10], [10 * sin(clip_open), 10 * cos(clip_open)]]);
        }
        along_x(-tail, head) translate([-slot_w - jaw, -drop]) square([jaw, drop + rail_z]);   // back jaw
        // the two rests on the lip's top; the far one closes over the slot as a 45 degree roof
        translate([-tail, -slot_w - jaw, 0]) cube([tail + 1.3, slot_w + jaw + rail_y, rail_z]);
        difference() {
            translate([18.7, -slot_w - jaw, 0]) cube([head - 18.7, slot_w + jaw + rail_y, rail_z]);
            translate([0, 0, -1]) linear_extrude(rail_z + 2)
                polygon([[18.69, -slot_w], [18.69, 0], [18.7 + slot_w / 2, -slot_w / 2]]);
        }
        translate([head, 0, -drop]) cube([brush_len, block_y, drop - 4]);   // brush trough block
    }
    for (x = screw_x) {
        hole_y(screw_clear, -slot_w - jaw - 1, 0.01, x, screw_z);
        hole_y(screw_tap, 0, 8, x, screw_z);
        translate([x, -slot_w - jaw - 0.01, screw_z]) rotate([-90, 0, 0]) cylinder(d1 = 6.5, d2 = screw_clear, h = 1.5);
    }
    translate([-tail - 1, tube_y, tube_z]) rotate([0, 90, 0]) cylinder(d = m2_clear, h = 7);   // M2 into the tube's bore
    translate([head, (block_y - brush_w) / 2, -4 - brush_deep]) cube([brush_len + 1, brush_w, brush_deep + 1]);   // trough, open above and at the end
    hole_y(pinch_tap, block_y - (block_y - brush_w) / 2 - 0.5, block_y + 1, head + brush_len / 2, -4 - brush_deep / 2);
}

// Print pose: a turn, never a mirror. X goes up, the tail end on the bed.
translate([-drop / 2 + 1, -block_y / 2 + (slot_w + jaw) / 2, tail]) rotate([0, -90, 0]) wiper();
