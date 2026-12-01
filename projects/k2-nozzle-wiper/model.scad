// A sprung nozzle wiper for the K2 Plus. Along the wipe: the chute, a short PTFE tube on a leaf spring, the chute's lip, a brass brush.
// Modelled as it sits on the printer: X along the lip and the tube, Y across it (the wipe; +Y is the chute side, the brush is at -Y),
// Z up, Z 0 the lip's top edge. Printed on its end, X up: every wall is an extrusion, and the spring bends within its layers.
// parts: nozzle-wiper
/* [Mount, pencil: the published K2 part with the slot widened] */
slot_w = 4.0;        // slot over the lip (published 3.0 was too narrow)
jaw = 4.0;           // back jaw thickness
drop = 17;           // back jaw depth below the lip's top
screw_x = [5, 15];   // two mount screws along the lip
screw_z = -6.2;      // below the lip's top
screw_clear = 3.6;   // through the back jaw
screw_tap = 2.8;     // self-tapped into the front jaw
front = 6;           // front jaw thickness
/* [Tube, pencil: where the published part holds it] */
tube_d = 4.0;
tube_y = 11;         // tube axis out from the lip's front face
tube_z = -0.3;       // tube axis above the lip's top, unloaded
clip_wall = 1.4;
clip_open = 76;      // degrees each side of the top left open
m2_clear = 2.4;
/* [Spring] */
spring_t = 0.9;      // two lines; one wide leaf, full length of the part. Give goes with 1 / thickness cubed
spring_r = 6;        // the one bend
/* [Brush: head 10.5 wide, 7.4 thick, bristles 14 tall and 8 wide (owner, 2026-11-30)] */
brush_w = 11.0;      // trough across the head
brush_wall = 2;
brush_deep = 7;
tips_over_tube = 0.7;   // bristle tips above the tube's top
pinch_tap = 2.8;     // M3 pinch screw, self-tapped
/* [Body] */
tail = 3;            // body before the first rest
head = 22;           // body ends here: 25 long
rest_y = 2.5;
rest_z = 3;          // the one rest on the lip's top, at the tail end, clear of the wipe line
base_t = 2;
$fn = 96;

floor_z = tube_z + tube_d / 2 + tips_over_tube - 14 - 7.4;   // trough floor: head and bristles stand on it
back_y = -slot_w - jaw;   // the back jaw's outer face: the trough's near wall
far_y = back_y - brush_w - brush_wall;
arm_z = tube_z - tube_d / 2 - clip_wall + spring_t / 2 - 0.3;   // the leaf's upper end, under the clip
bend_y = tube_y + 1;

module tear(d) hull() { circle(d = d); translate([d / 2 * 1.414 - 0.01, 0]) square(0.01); }   // point toward +X, up in print
module hole_y(d, y0, y1, x, z) translate([x, y1, z]) rotate([90, 0, 0]) linear_extrude(y1 - y0) tear(d);
module along_x(x0, x1) translate([x0, 0, 0]) rotate([90, 0, 90]) linear_extrude(x1 - x0) children();   // (Y, Z) profile run along X
module mouth() translate([tube_y, tube_z])
    polygon([[0, 0], [-10 * sin(clip_open), 10 * cos(clip_open)], [-10, 10], [10, 10], [10 * sin(clip_open), 10 * cos(clip_open)]]);

module fixed_profile() {   // drawn in (Y, Z): front jaw; back jaw, and behind it the brush trough
    translate([0, floor_z]) square([front, -floor_z]);
    translate([back_y, floor_z - base_t]) square([jaw, -(floor_z - base_t)]);
    translate([far_y, floor_z - base_t]) square([back_y - far_y + 0.01, base_t]);
    translate([far_y, floor_z]) square([brush_wall, brush_deep]);
}
module spring_profile() {   // one leaf: out from the jaw, round one wide bend, back to the tube
    low_z = arm_z - 2 * spring_r;
    translate([front - 0.01, low_z - spring_t / 2]) square([bend_y - front + 0.01, spring_t]);
    polygon([[front - 0.01, low_z - spring_t / 2 - 2.5], [front + 2.5, low_z - spring_t / 2], [front + 2.5, low_z + spring_t / 2], [front - 0.01, low_z + spring_t / 2 + 2.5]]);   // root, eased both sides
    translate([bend_y, arm_z - spring_r]) intersection() {
        difference() { circle(r = spring_r + spring_t / 2); circle(r = spring_r - spring_t / 2); }
        translate([-0.3, -spring_r - spring_t]) square(2 * (spring_r + spring_t));
    }
    translate([tube_y - 1.5, arm_z - spring_t / 2]) square([bend_y - tube_y + 1.5, spring_t]);
}

module wiper() difference() {
    union() {
        along_x(-tail, head) { fixed_profile(); spring_profile(); }
        difference() {   // tube clip; solid for the first 5 as the ear the M2 passes through
            along_x(-tail, head) translate([tube_y, tube_z]) circle(d = tube_d + 2 * clip_wall);
            along_x(-tail + 5, head + 1) { translate([tube_y, tube_z]) circle(d = tube_d); mouth(); }
        }
        translate([-tail, back_y, 0]) cube([tail + 1.3, rest_y - back_y, rest_z]);   // the rest, on the bed in print
    }
    for (x = screw_x) {
        hole_y(screw_clear, -slot_w - jaw - 1, 0.01, x, screw_z);
        hole_y(screw_tap, 0, front - 0.6, x, screw_z);
        translate([x, -slot_w - jaw - 0.01, screw_z]) rotate([-90, 0, 0]) cylinder(d1 = 6.5, d2 = screw_clear, h = 1.5);
    }
    translate([-tail - 1, tube_y, tube_z]) rotate([0, 90, 0]) cylinder(d = m2_clear, h = 7);   // M2 into the tube's bore
    hole_y(pinch_tap, far_y - 1, far_y + brush_wall + 0.5, (head - tail) / 2, floor_z + brush_deep / 2);
}

// Print pose: a turn, never a mirror. X goes up, the tail end on the bed.
translate([-9, 1.3, tail]) rotate([0, -90, 0]) wiper();
