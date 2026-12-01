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
/* [Print] */
with_props = true;   // breakaway props under what starts in mid-air; false shows the part as it is used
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
// The published part's inner spring loops, tube ears and end walls exist only at each end, so on its end the upper ones start in
// mid-air. Each gets a breakaway prop: straight stems two lines thick standing on its twin below, stopping one layer short of it,
// topped by a 45° wedge clipped to the feature's underside. Snap it off at the top, cut it at the foot. Outlines are (Y, Z), read
// from the published mesh.
prop_t = 0.9;        // two lines
prop_layer = 0.2;
prop_fuse = 0.05;    // into the twin it stands on
loop_stems = [[10.575, 8.0], [10.575, 14.0], [13.72, 8.0], [13.72, 14.0]];   // under the loop's two legs, the bend left to bridge its 1.45
loop_top = [[9.85, 7.0], [14.45, 7.0], [14.45, 14.2], [9.85, 14.2]];
ear_stems = [[23.7, 8.4], [23.7, 13.6]];   // across the ear, under its M2 hole
ear_top = [[21.95, 7.9], [24.25, 8.35], [25.45, 9.25], [25.45, 13.1], [24.6, 13.8], [23.5, 14.1], [22.4, 13.98], [21.95, 13.8]];   // the ear's underside, 0.3 in
wall_stems = [[25.05, -6.75], [25.05, 0.5]];   // on the lower end wall's centre line, which is 1.8 wide where the upper is 4
wall_top = [[24.3, -7.2], [27.7, -7.2], [27.7, 2.3], [27.3, 3.3], [26.4, 3.9], [25.6, 3.9], [25.6, 0.95], [24.3, 0.95]];   // the upper end wall's underside past the jaws, 0.3 in
recess = [23.2, 11.05];   // the tube's axis, as ref_tube: the head recess round it, 1.0 deep at each end
recess_r = 2.55;
module stems(pts) for (i = [0 : 2 : len(pts) - 1]) hull() { translate(pts[i]) circle(d = prop_t, $fn = 16); translate(pts[i + 1]) circle(d = prop_t, $fn = 16); }
// from gap under the feature's underside (X under) down to the twin's top (X foot); print Z is 20 - X. The top spreads to `top` over `reach`, a layer out per layer up.
module prop(under, foot, gap, pts, top, reach = 0) {
    translate([under + gap, 0, 0]) rotate([90, 0, 90]) {
        if (reach > 0) intersection() {   // the 45° wedge, one hull per stem
            linear_extrude(reach + 0.01) polygon(top);
            for (i = [0 : 2 : len(pts) - 1]) hull() {
                linear_extrude(0.01) offset(r = reach) stems([pts[i], pts[i + 1]]);
                translate([0, 0, reach]) linear_extrude(0.01) stems([pts[i], pts[i + 1]]);
            }
        }
        translate([0, 0, reach]) linear_extrude(foot + prop_fuse - under - gap - reach) stems(pts);
    }
}
module props() {
    prop(1.3, ref_len - 1.3, 0.25, wall_stems, wall_top, 2.6);   // end wall: its underside is mid-layer at print Z 18.7, so the gap is a layer and a bit
    prop(2.0, ref_len - 2.0, 0.2, ear_stems, ear_top, 1.5);      // tube ear
    prop(3.0, ref_len - 3.0, 0.2, loop_stems, loop_top);         // inner spring loop
    // the lower ear's screw-head recess opens onto the bed, its ceiling at print Z 1.0: a puck on the bed under it, held by one first-layer tab
    translate([ref_len - 1.0 + 0.2, 0, 0]) rotate([90, 0, 90]) linear_extrude(1.0 - 0.2) translate(recess) circle(r = recess_r - 0.3, $fn = 48);
    translate([ref_len - prop_layer, 0, 0]) rotate([90, 0, 90]) linear_extrude(prop_layer) translate(recess) rotate(-90) translate([recess_r - 0.6, -prop_t / 2]) square([1.2, prop_t]);
}
module published() { core(); if (with_props) props(); }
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
