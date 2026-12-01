// A sprung nozzle wiper for the K2 Plus: Paul Dryden's "K2 (STANDARD) Filament Wiper Mod", Printables 1739044 (CC BY-NC 4.0),
// with its spring and tube holder as published, the slot over the lip widened, and a brass brush trough behind the back jaw.
// The published mesh is two shells: ref_spring.stl (spring, tube ears, the front jaw's chute half) and ref_mount.stl (the rest).
// Installed: X along the lip and the tube, +Y the chute side, Z up, Z 0 the slot's closed end. Printed on its end, X up.
// parts: nozzle-wiper
/* [Mount] */
slot_w = 4.0;        // slot over the lip (published 3.0 was too narrow)
/* [Brush: head 10.5 wide, 7.4 thick, bristles 14 tall and 8 wide (owner, 2026-11-30)] */
brush_w = 11.0;      // trough across the head
brush_wall = 2.5;    // far wall, and the two end walls that close the trough into a box
brush_deep = 7;
base_t = 2.5;
end_t = 1.6;         // trough end walls: the head is cut to 16.5 or less to fit between them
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
// mid-air. Each gets a breakaway prop: a wall two lines thick standing on its twin below, stopping one layer short of it, widening
// at 45° under the two flat ones. Snap it off at the top, cut it at the foot. Outlines are (Y, Z), read from the published mesh.
prop_t = 0.9;        // two lines
prop_layer = 0.2;
prop_fuse = 0.05;    // into the twin it stands on
loop_path = [[10.575, 14.2], [10.575, 8.3], [10.85, 7.6], [11.45, 7.22], [12.15, 7.12], [12.85, 7.22], [13.42, 7.6], [13.72, 8.3], [13.72, 14.2]];   // down the middle of the 1.45 loop
ear_path = [[22.4, 8.95], [24.9, 9.1], [24.9, 13.2], [22.4, 13.4]];   // round the M2 hole, open toward the cradle
ear_top = [[21.95, 7.9], [24.25, 8.35], [25.45, 9.25], [25.45, 13.1], [24.6, 13.8], [23.5, 14.1], [22.4, 13.98], [21.95, 13.8]];   // the ear's underside, 0.3 in
wall_path = [[24.75, -6.75], [25.35, -5.2], [24.75, -3.65], [25.35, -2.1], [24.75, -0.55], [25.35, 0.5]];   // a zigzag on the lower end wall, which is 1.8 wide where the upper is 4
wall_top = [[24.3, -7.2], [27.7, -7.2], [27.7, 2.3], [27.3, 3.3], [26.4, 3.9], [25.6, 3.9], [25.6, 0.95], [24.3, 0.95]];   // the upper end wall's underside past the jaws, 0.3 in
recess = [23.2, 11.05];   // the tube's axis, as ref_tube: the head recess round it, 1.0 deep at each end
recess_r = 2.55;
module chain(pts, d) for (i = [0 : len(pts) - 2]) hull() { translate(pts[i]) circle(d = d, $fn = 24); translate(pts[i + 1]) circle(d = d, $fn = 24); }
// from gap under the feature's underside (X under) down to the twin's top (X foot); print Z is 20 - X. The top spreads to `top` over `reach`, a layer out per layer up.
module prop(under, foot, gap, path, top = [], reach = 0) {
    n = ceil(reach / prop_layer);
    translate([under + gap, 0, 0]) rotate([90, 0, 90]) {
        for (i = [0 : 1 : n - 1]) translate([0, 0, i * prop_layer]) linear_extrude(prop_layer + 0.01) intersection() { polygon(top); chain(path, prop_t + 2 * (reach - i * prop_layer)); }
        translate([0, 0, n * prop_layer]) linear_extrude(foot + prop_fuse - under - gap - n * prop_layer) chain(path, prop_t);
    }
}
module props() {
    prop(1.3, ref_len - 1.3, 0.25, wall_path, wall_top, 3.2);   // end wall: its underside is mid-layer at print Z 18.7, so the gap is a layer and a bit
    fins(2.0, ref_len - 2.0, 0.2, [[8.9, 22.0, 24.3], [10.05, 22.0, 25.4], [11.2, 22.0, 25.4], [12.35, 22.0, 25.4], [13.5, 22.35, 24.0]], 22.4, 24.75, 23.6);   // tube ear: five fins and a spine
    prop(3.0, ref_len - 3.0, 0.2, loop_path);                  // inner spring loop
}
// Breakaway fins: each [z, ya, yb] is a fin across Y at z, its head spanning ya..yb just inside the feature's underside; it narrows
// at 45° to its foot (y0..y1, inside the twin it stands on) and stops a layer short of the feature. A spine at ys ties them.
module fins(under, foot, gap, fs, y0, y1, ys) {
    translate([under + gap, 0, 0]) rotate([90, 0, 90]) {
        for (f = fs) let (a = max(y0, f[1]), b = min(y1, f[2]), d = max(a - f[1], f[2] - b, 0.01)) {
            hull() { translate([f[1], f[0] - prop_t / 2, 0]) cube([f[2] - f[1], prop_t, 0.01]); translate([a, f[0] - prop_t / 2, d]) cube([b - a, prop_t, 0.01]); }
            translate([a, f[0] - prop_t / 2, d]) cube([b - a, prop_t, foot + prop_fuse - under - gap - d]);
        }
        translate([ys - prop_t / 2, fs[0][0], 1.2]) cube([prop_t, fs[len(fs) - 1][0] - fs[0][0], foot + prop_fuse - under - gap - 1.2]);
    }
}
// The published ears have a 1.0 deep screw-head recess at each end; filled, so the heads sit proud and the bed side is flat.
// The fill is the ear's own section just inside the recess, so it keeps the ear's outline (the recess breaks out through its edge)
// and the published hole's centre.
module ear_section(x) projection(cut = true) translate([0, 0, -x]) rotate([-90, 0, 0]) rotate([0, 0, -90]) import("ref_spring.stl", convexity = 10);   // (Y, Z) at X = x
module recess_fill() for (e = [[0, 1.5], [ref_len - 1.0, ref_len - 1.5]]) translate([e[0], 0, 0]) rotate([90, 0, 90]) linear_extrude(1.0) intersection() { ear_section(e[1]); translate(recess) circle(r = recess_r + 0.05, $fn = 48); }
module published() { core(); recess_fill(); if (with_props) props(); }
module installed() translate([ref_len, -ref_front, -ref_top]) rotate([0, 0, 180]) rotate([90, 0, 0]) children();   // a turn, never a mirror

module tear(d) hull() { circle(d = d); translate([d / 2 * 1.414 - 0.01, 0]) square(0.01); }   // point toward +X, up in print
jaw_t = -ref_back - ref_slot + ref_front;   // the back jaw, 3.8
box_z0 = floor_z - base_t;
module trough() difference() {
    union() {
        // floor, far wall and end walls as one box; the back jaw carried down to its floor, and up 2 past the published jaw's
        // rounded foot so no seam is left across it
        translate([0, far_y, box_z0]) cube([ref_len, back_y - far_y + 0.5, base_t + brush_deep]);
        translate([0, back_y, box_z0]) cube([ref_len, jaw_t, ref_foot - ref_top - box_z0 + 2]);
    }
    // the trough: the end walls close it into a box; the upper one is a 3-sided bridge in print, 11 x 7
    translate([end_t, far_y + brush_wall, floor_z]) cube([ref_len - 2 * end_t, back_y - far_y - brush_wall, brush_deep + 1]);
    translate([ref_len / 2, far_y + brush_wall + 0.5, floor_z + brush_deep / 2]) rotate([90, 0, 0]) linear_extrude(brush_wall + 1.5) tear(pinch_tap);
}

module wiper() { installed() published(); trough(); }

// Print pose: X goes up.
translate([-9, 1.3, 0]) rotate([0, -90, 0]) wiper();
