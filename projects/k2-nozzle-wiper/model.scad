// A sprung nozzle wiper for the K2 Plus: Paul Dryden's "K2 (STANDARD) Filament Wiper Mod", Printables 1739044 (CC BY-NC 4.0),
// with its spring and tube holder as published, the slot over the lip widened, and a brass brush channel behind the back jaw.
// The published mesh is two shells: ref_spring.stl (spring, tube ears, the front jaw's chute half) and ref_mount.stl (the rest).
// Installed: X along the lip and the tube, toward the back of the chamber; +Y the chute side; Z up, Z 0 the slot's closed end.
// Printed on its end, the back-facing end (X 20) on the bed.
// parts: nozzle-wiper
/* [Mount] */
screw_slot_w = 3.45;   // the mount screws' pills, across: the stock K2 Plus wiper's slots (parts.md)
screw_travel = 2.0;    // up and down the lip the part may slide on its screws, centred on the published holes
screw_tap_w = 2.8;     // the front jaw's self-tapped holes, as published, drawn out the same
screw_cs_d = 6.5;      // countersink, as published
slot_w = 4.0;        // slot over the lip (published 3.0 was too narrow)
/* [Brush: head 40 long, 10.5 wide, 7.4 thick; bristles 32 long, 8 wide, 14 tall (owner, 2026-11-30)] */
// The head lies along the wipe, uncut, in a cradle: floor, both long sides and the far end, with a lip over its top edges all
// round, and its near end sunk into the back jaw as deep as the jaw allows.
brush_head = [40, 10.5, 7.4];
bristles = [32, 8, 14];
head_slot = [11.0, 7.8];   // across the head, and its thickness
side_wall = 2.0;     // the long sides: ~2 of room there (owner, 2026-12-01)
end_wall = 0;        // the far end is open: the head slides in from there (owner, 2026-12-01); ~3 of room there if a stop comes back
lip_t = 0.8;         // the lip over the head's top edges
lip_in = 1.0;        // over the long shoulders (1.25 each): 0.25 short of the bristles
end_lip_in = 0;      // no far lip: the far end is open
jaw_skin = 1.0;      // left between the jaw's pocket and the slot's face
base_t = 2.5;
tips_over_tube = 2.5;   // bristle tips above the tube's top: at least 2 (owner)
/* [Print] */
with_props = true;   // breakaway props under what starts in mid-air; false shows the part as it is used
part = "print";      // [print, assembly] assembly: as installed, with the tube and the brush it holds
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
floor_z = ref_tube[0] - ref_top + tube_d / 2 + tips_over_tube - bristles[2] - brush_head[2];   // head and bristles stand on it

module big(z0, z1) translate([-1, -50, z0]) cube([ref_len + 2, 100, z1 - z0]);
module ref_mount() import("ref_mount.stl", convexity = 10);

module spring_section(x) projection(cut = true) translate([0, 0, -x]) rotate([-90, 0, 0]) rotate([0, 0, -90]) import("ref_spring.stl", convexity = 10);   // (Y, Z) at X = x
// The published W's inner hairpin exists only in the 3 at each end; here the middle is the end's section drawn through, one solid W.
module spring() {
    difference() { import("ref_spring.stl", convexity = 10); translate([2.5, -50, -50]) cube([ref_len - 5, 100, 100]); }
    translate([2.45, 0, 0]) rotate([90, 0, 90]) linear_extrude(ref_len - 4.9) offset(delta = 0.01) spring_section(2.5);   // 0.01 proud, so no face is shared and the union closes
}
module core() {   // in the published frame, the slot widened by moving the back jaw
    spring();
    intersection() { ref_mount(); big(cut, 50); }
    translate([0, 0, cut]) scale([1, 1, (grow + 0.02) / 0.5]) translate([0, 0, -cut]) intersection() { ref_mount(); big(cut - 0.5, cut); }   // the end walls, drawn out across the wider slot
    translate([0, 0, -grow]) intersection() { ref_mount(); big(ref_back, cut); }
}
// The published tube ears exist only at each end, so on its end the upper one starts in mid-air: it gets breakaway fins.
prop_t = 0.9;        // two lines
prop_fuse = 0.05;    // into the twin it stands on
recess = [23.25, 11.13];  // the ears' M2 hole, from the published mesh
ear_r = 3.35;        // the ears drawn out to a full disc
ear_t = 2.0;         // as published
module props() {
    fins(ref_len - 2.0, 2.0, 0.2, [[8.2, 21.95, 24.55], [8.9, 21.3, 25.2], [10.05, 20.6, 25.9], [11.2, 20.4, 26.1], [12.35, 20.65, 25.85], [13.5, 21.45, 25.05], [14.0, 21.85, 24.65]], 22.4, 24.75, 23.6);   // tube ear: seven fins and a spine
}
// Breakaway fins: each [z, ya, yb] is a fin across Y at z, its head spanning ya..yb just inside the feature's underside; it narrows
// at 45° to its foot (y0..y1, inside the twin it stands on) and stops a layer short of the feature. A spine at ys ties them.
// It runs from under toward foot, either way along X.
module fins(under, foot, gap, fs, y0, y1, ys) {
    s = sign(foot - under);
    run = abs(foot - under) - gap + prop_fuse;
    translate([under + s * gap, 0, 0]) rotate([90, 0, 90]) {
        for (f = fs) let (a = max(y0, f[1]), b = min(y1, f[2]), d = max(a - f[1], f[2] - b, 0.01)) {
            hull() { translate([f[1], f[0] - prop_t / 2, s > 0 ? 0 : -0.01]) cube([f[2] - f[1], prop_t, 0.01]); translate([a, f[0] - prop_t / 2, s > 0 ? d : -d - 0.01]) cube([b - a, prop_t, 0.01]); }
            translate([a, f[0] - prop_t / 2, s > 0 ? d : -run]) cube([b - a, prop_t, run - d]);
        }
        translate([ys - prop_t / 2, fs[0][0], s > 0 ? 1.2 : -run]) cube([prop_t, fs[len(fs) - 1][0] - fs[0][0], run - 1.2]);
    }
}
// The published ears are flat-topped, with a 1.0 deep screw-head recess at each end. Here each is a full disc round the M2 hole,
// for strength, with no recess: the heads sit proud and the bed side is flat. The ears stand above the tube; the spring lets the
// nozzle ride over them.
module ears() for (x = [0, ref_len - ear_t + 0.02]) translate([x, 0, 0]) rotate([90, 0, 90]) linear_extrude(ear_t - 0.02) translate(recess) difference() { circle(r = ear_r, $fn = 64); circle(d = 2.05, $fn = 48); }
module published() { core(); ears(); if (with_props) props(); }
module installed() translate([ref_len, -ref_front, -ref_top]) rotate([0, 0, 180]) rotate([90, 0, 0]) children();   // a turn, never a mirror

module tear(d) hull() { circle(d = d); translate([d / 2 * 1.414 - 0.01, 0]) square(0.01); }   // point toward +X, up in print
// The mount screws run in vertical pills, as on the stock wiper, not round holes. Published frame: the screw along Z, the pill
// along Y (installed Z).
screw_at = [[5, 17.75], [15, 17.75]];   // from the published mesh
cs_face = ref_back - grow;              // the back jaw's outer face, moved with it
module pill(w) hull() for (s = [-1, 1]) translate([0, s * screw_travel / 2]) circle(d = w);
module screw_slots() for (p = screw_at) translate([p[0], p[1], 0]) {
    translate([0, 0, cs_face - 0.1]) linear_extrude(cut - cs_face + 0.1) pill(screw_slot_w);   // through the back jaw
    translate([0, 0, cut - 0.01]) linear_extrude(ref_front + 4.4 - cut) pill(screw_tap_w);       // into the front jaw, through its face at 4.2
    hull() for (s = [-1, 1]) translate([0, s * screw_travel / 2, cs_face - 0.1]) cylinder(d1 = screw_cs_d + 0.2, d2 = 0, h = (screw_cs_d + 0.2) / 2, $fn = 40);
}   // 40 facets: at 96 the cone lies almost on the published countersink's facets and the union does not close
jaw_t = -ref_back - ref_slot + ref_front;   // the back jaw, 3.8
keeper_inset = jaw_t - jaw_skin;            // the head's end, this far into the back jaw: 2.8
chan = brush_head[0] + 0.4 - keeper_inset;  // the head's slot in front of the jaw's face; 0.4 end play
box_z0 = floor_z - base_t;
slot_x = (ref_len - head_slot[0]) / 2;
cradle_top = floor_z + head_slot[1] + lip_t;
// The cradle: floor, a wall each long side with a lip over the head's top edges, the far end open for the head to slide in,
// and the head's near end in a pocket in the back jaw, whose roof is the lip across that end. Held by friction.
module trough() difference() {
    union() {
        // the back jaw carried down to the floor, and up 2 past the published jaw's rounded foot so no seam is left across it
        translate([0, back_y, box_z0]) cube([ref_len, jaw_t, ref_foot - ref_top - box_z0 + 2]);
        translate([slot_x - side_wall, back_y - chan - end_wall, box_z0]) cube([head_slot[0] + 2 * side_wall, chan + end_wall + 0.3, cradle_top - box_z0]);
    }
    translate([slot_x, back_y - chan - 1, floor_z]) cube([head_slot[0], chan + 1.5, head_slot[1]]);   // the head, run out the far end
    translate([slot_x + lip_in, back_y - chan - 1, floor_z]) cube([head_slot[0] - 2 * lip_in, chan + 1.01, 20]);   // the bristles' way out, between the lips
}
// The published jaws are tied only by an end wall at each end, one 2 tall and one 4, with the slot open to the top between them.
// Here one flat deck closes the slot over its whole length at the front jaw's published top, and nothing of the mount stands above
// it: on its end every layer of the mount stands on the one below, and the nozzle crosses one flat face.
deck_top = 1.3;      // the front jaw's top, as published: 0.1 above the tube's top
trim_to = 4.25;      // installed Y: the tall end wall reaches 4.0; the spring and ears lie past 4.3
module deck() translate([0, back_y, -0.01]) cube([ref_len, -back_y + 2.0, deck_top + 0.01]);   // into the front jaw's flat top, past its rounded edge
// The head's slot carried into the back jaw's face; its roof is the keeper, between the mount screws' countersinks.
module keeper_pocket() translate([slot_x, back_y - 0.1, floor_z]) cube([head_slot[0], keeper_inset + 0.1, head_slot[1]]);   // its roof is the fourth lip
module above_deck() translate([-1, -50, deck_top]) cube([ref_len + 2, 50 + trim_to, 10]);

module wiper() difference() { union() { installed() published(); trough(); deck(); } above_deck(); keeper_pocket(); installed() screw_slots(); }

// Stand-ins, as installed: the PTFE tube between its ears, and the brush (parts.md) in its channel, bristles up.
module tube_standin() installed() translate([ear_t, ref_tube[0], ref_tube[1]]) rotate([0, 90, 0]) cylinder(d = tube_d, h = ref_len - 2 * ear_t);
module brush_standin(l = brush_head[0]) {   // on its back, its length along X from the origin, centred on Y
    color("#33373d") translate([0, -brush_head[1] / 2, 0]) cube([l, brush_head[1], brush_head[2]]);
    color("#c9a227") translate([max(0, (l - bristles[0]) / 2), -bristles[1] / 2, brush_head[2]]) cube([min(l, bristles[0]), bristles[1], bristles[2]]);
}
module brush_seated() translate([ref_len / 2, back_y + keeper_inset - 0.25, floor_z + 0.2]) rotate([0, 0, -90]) brush_standin();

// Print pose: the back-facing end on the bed, X pointing down. A turn, never a mirror.
if (part == "assembly") { color("#b9a8e0") wiper(); color("#f2f2f2") tube_standin(); brush_seated(); }
else translate([9, 1.3, ref_len]) rotate([0, 90, 0]) wiper();
