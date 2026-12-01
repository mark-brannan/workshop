// A sprung nozzle wiper for the K2 Plus: Paul Dryden's "K2 (STANDARD) Filament Wiper Mod", Printables 1739044 (CC BY-NC 4.0),
// with its spring and tube holder as published, the slot over the lip widened, and a brass brush trough behind the back jaw.
// The published mesh is two shells: ref_spring.stl (spring, tube ears, the front jaw's chute half) and ref_mount.stl (the rest).
// Installed: X along the lip and the tube, +Y the chute side, Z up, Z 0 the slot's closed end. Printed on its end, X up.
// parts: nozzle-wiper
/* [Mount] */
slot_w = 4.0;        // slot over the lip (published 3.0 was too narrow)
/* [Brush: head 10.5 wide, 7.4 thick, bristles 14 tall and 8 wide (owner, 2026-11-30)] */
brush_w = 11.0;      // trough across the head
brush_wall = 2;
brush_deep = 7;
base_t = 2;
tips_over_tube = 0.7;   // bristle tips above the tube's top
pinch_tap = 2.8;     // M3 pinch screw, self-tapped
/* [Read from the published mesh, in its own frame] */
ref_len = 20;        // along the tube
ref_slot = 3.0;
ref_front = 0.3;     // slot's front face (Z)
ref_back = -6.5;     // back jaw's outer face (Z): what lies beyond it is the shelf the brush replaces
ref_top = 24;        // slot's closed end (Y)
ref_foot = 7;        // jaws' open end (Y)
ref_tube = [23.2, 11.05];   // tube axis (Y, Z)
tube_d = 4.0;
$fn = 96;

grow = slot_w - ref_slot;
cut = ref_front - ref_slot / 2;   // mid slot: the back jaw moves away from here
back_y = -(ref_front - ref_back) - grow;   // installed: the back jaw's outer face, the trough's near wall
far_y = back_y - brush_w - brush_wall;
floor_z = ref_tube[0] - ref_top + tube_d / 2 + tips_over_tube - 14 - 7.4;   // head and bristles stand on it

module big(z0, z1) translate([-1, -50, z0]) cube([ref_len + 2, 100, z1 - z0]);
module ref_mount() import("ref_mount.stl", convexity = 10);

module core() {   // in the published frame, the slot widened by moving the back jaw
    import("ref_spring.stl", convexity = 10);
    intersection() { ref_mount(); big(cut, 50); }
    translate([0, 0, cut]) scale([1, 1, (grow + 0.02) / 0.5]) translate([0, 0, -cut]) intersection() { ref_mount(); big(cut - 0.5, cut); }   // the end walls, drawn out across the wider slot
    translate([0, 0, -grow]) intersection() { ref_mount(); big(ref_back, cut); }
}
// The published part's inner spring loops, tube ears and end walls exist only at each end, so on its end the upper ones would start
// in mid-air. Each gets a thin hollow prop standing on its twin below, stopping one layer short of it: snap at the top, cut at the foot.
prop_gap = 0.2;
module at(x) projection(cut = true) translate([0, 0, x]) rotate([0, 90, 0]) core();   // the outline at one station along the tube
module outer2d() offset(delta = 0.25) offset(delta = -0.55) children();   // 0.3 clear of everything beside it; nothing under one line survives
module shell2d() difference() { outer2d() children(); offset(delta = -0.9) outer2d() children(); }
module prop(x0, x1) translate([x1 + 0.05, 0, 0]) rotate([0, -90, 0]) linear_extrude(x1 + 0.05 - x0 - prop_gap) shell2d() children();   // print Z is the far end of X: fused at x1, the gap at x0
module props() {
    prop(1.3, ref_len - 1.3) difference() { at(0.6); at(1.6); }   // end walls
    prop(2.0, ref_len - 2.0) difference() { at(1.6); at(2.5); }   // tube ears
    prop(3.0, ref_len - 3.0) difference() { at(2.5); at(ref_len / 2); }   // inner spring loops
}
module published() { core(); props(); }
module installed() translate([ref_len, -ref_front, -ref_top]) rotate([0, 0, 180]) rotate([90, 0, 0]) children();   // a turn, never a mirror

module tear(d) hull() { circle(d = d); translate([d / 2 * 1.414 - 0.01, 0]) square(0.01); }   // point toward +X, up in print
module trough() difference() {
    translate([0, 0, 0]) rotate([90, 0, 90]) linear_extrude(ref_len) {   // (Y, Z) profile run along X
        translate([back_y, floor_z - base_t]) square([-ref_back - ref_slot + ref_front, ref_foot - ref_top - floor_z + base_t + 0.01]);   // the back jaw carried down to the floor
        translate([far_y, floor_z - base_t]) square([back_y - far_y + 0.01, base_t]);
        translate([far_y, floor_z]) square([brush_wall, brush_deep]);
    }
    translate([ref_len / 2, far_y + brush_wall + 0.5, floor_z + brush_deep / 2]) rotate([90, 0, 0]) linear_extrude(brush_wall + 1.5) tear(pinch_tap);
}

module wiper() { installed() published(); trough(); }

// Print pose: X goes up.
translate([-9, 1.3, 0]) rotate([0, -90, 0]) wiper();
