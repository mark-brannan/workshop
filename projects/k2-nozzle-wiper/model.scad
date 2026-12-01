// A sprung nozzle wiper for the K2 Plus: Paul Dryden's "K2 (STANDARD) Filament Wiper Mod", Printables 1739044 (CC BY-NC 4.0),
// with its spring and tube holder as published, the slot over the lip widened, and a brass brush channel behind the back jaw.
// The published mesh is two shells: ref_spring.stl (spring, tube ears, the front jaw's chute half) and ref_mount.stl (the rest).
// Installed: X along the lip and the tube, toward the back of the chamber; +Y the chute side; Z up, Z 0 the slot's closed end.
// Printed on its end, the back-facing end (X 20) on the bed.
// parts: nozzle-wiper
/* [Nozzle] */
nozzle_z = 4.5;      // the nozzle tip above the lip's top at the lowest setting, the part resting on the lip. Pencil: the photo read of 2026-12-01 at the wipe spot puts it at 6.0 (stock comb teeth tips 6.4, boot underside 7.7); the part slides up to it
tube_press = 0.5;    // tube top = nozzle_z + tube_press: the spring takes it
/* [Mount] */
screw_slot_w = 3.45;   // the mount screws' pills, across: the stock K2 Plus wiper's slots (parts.md)
screw_travel = 6.0;    // up the lip the part may slide on its screws, set by touch. Resting on the lip the screws sit at the pills' top ends, on the published holes
screw_tap_w = 2.8;     // the front jaw's self-tapped holes, as published, drawn out the same
screw_cs_d = 6.5;      // countersink, as published
tap_wall = 0.9;        // two lines left between the self-tapped pills' ends and the front jaw's chute face
slot_w = 4.0;        // slot over the lip (published 3.0 was too narrow)
/* [Brush: head 40 long, 10.5 wide, 7.4 thick; bristles 32 long, 8 wide, 14 tall (owner, 2026-11-30). Head again, 2026-12-01: width 10.5, "varies by ~.3mm at least"; thickness ~7] */
// The head lies along the wipe and slides in from the open end; it is left uncut and stands out past the channel.
brush_head = [40, 10.5, 7.0];   // thickness: the thinner reading, so the tips stand at least 2 over the tube either way (7.4: 2.4)
bristles = [32, 8, 14];
chan = 20;           // channel length
head_slot = [11.0, 7.8];   // across the head, and its thickness: room for the 7.4 reading. Width: part-gauge-brush.scad tries three
lip = 1.0;           // over the head's shoulder, on the tall wall only
keeper_inset = 0;    // no pocket: the head's end butts the back jaw's flat face, clear of the screw heads; friction holds it (owner, 2026-12-01)
far_wall = 4.0;      // front side, where the nozzle comes in: a low wall against the head's side, its inner face sloped at 45°; the back wall stands as tall as the deck
base_t = 2.5;
tips_over_tube = 2.0;   // bristle tips above the tube's top: at least 2 (owner)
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
tube_top = nozzle_z + tube_press;
rise = tube_top - (ref_tube[0] - ref_top + tube_d / 2);   // the spring, ears and tube, raised off the published 1.2
ear_top = tube_top - 0.2;    // the ears are capped flat here: nothing but the tube and the bristles stands highest
floor_z = tube_top + tips_over_tube - bristles[2] - brush_head[2];   // head and bristles stand on it
lift_in = 0.02;      // the raised spring sits this far into the front jaw's face, so no face is shared
module lift() translate([0, rise, -lift_in]) children();   // published frame: +Y is installed up

module big(z0, z1) translate([-1, -50, z0]) cube([ref_len + 2, 100, z1 - z0]);
module ref_mount() import("ref_mount.stl", convexity = 10);

module spring_section(x) projection(cut = true) translate([0, 0, -x]) rotate([-90, 0, 0]) rotate([0, 0, -90]) import("ref_spring.stl", convexity = 10);   // (Y, Z) at X = x
// The published W's inner hairpin exists only in the 3 at each end; here the middle is the end's section drawn through, one solid W.
module spring() {
    difference() { import("ref_spring.stl", convexity = 10); translate([2.5, -50, -50]) cube([ref_len - 5, 100, 100]); }
    translate([2.45, 0, 0]) rotate([90, 0, 90]) linear_extrude(ref_len - 4.9) offset(delta = 0.01) spring_section(2.5);   // 0.01 proud, so no face is shared and the union closes
}
// The W slides up the front jaw's chute face by `rise`: its root still grows from that face, as published, and its section is
// unchanged. The jaw's half of the spring shell (published Z under 4.2, the chute face) stays where it was.
module core() {   // in the published frame, the slot widened by moving the back jaw
    intersection() { spring(); translate([-1, -50, -50]) cube([ref_len + 2, 100, 50 + ref_front + jaw_front + 0.001]); }   // 0.001 past the chute face: a cut on the face itself leaves loose faces
    lift() intersection() { spring(); translate([-1, -50, ref_front + jaw_front - 0.1]) cube([ref_len + 2, 100, 50]); }
    intersection() { ref_mount(); big(cut, 50); }
    translate([0, 0, cut]) scale([1, 1, (grow + 0.02) / 0.5]) translate([0, 0, -cut]) intersection() { ref_mount(); big(cut - 0.5, cut); }   // the end walls, drawn out across the wider slot
    translate([0, 0, -grow]) intersection() { ref_mount(); big(ref_back, cut); }
    for (p = screw_at) translate([p[0], p[1], ref_front + jaw_front - tap_wall - 0.1]) cylinder(d = screw_tap_w + 0.2, h = tap_wall + 0.1, $fn = 40);   // the published tap holes closed at the chute face
}
// The published tube ears exist only at each end, so on its end the upper one starts in mid-air: it gets breakaway fins.
prop_t = 0.9;        // two lines
prop_fuse = 0.05;    // into the twin it stands on
recess = [23.25, 11.13];  // the ears' M2 hole, from the published mesh
ear_r = 3.35;        // the ears drawn out to a full disc
ear_t = 2.0;         // as published
cap_pub = ear_top - rise + ref_top;   // the ears' cap, in the published frame before the lift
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
        for (f0 = fs) let (f = [f0[0], f0[1], min(f0[2], cap_pub - 0.5)], a = max(y0, f[1]), b = min(y1, f[2]), d = max(a - f[1], f[2] - b, 0.01)) {
            hull() { translate([f[1], f[0] - prop_t / 2, s > 0 ? 0 : -0.01]) cube([f[2] - f[1], prop_t, 0.01]); translate([a, f[0] - prop_t / 2, s > 0 ? d : -d - 0.01]) cube([b - a, prop_t, 0.01]); }
            translate([a, f[0] - prop_t / 2, s > 0 ? d : -run]) cube([b - a, prop_t, run - d]);
        }
        translate([ys - prop_t / 2, fs[0][0], s > 0 ? 1.2 : -run]) cube([prop_t, fs[len(fs) - 1][0] - fs[0][0], run - 1.2]);
    }
}
// The published ears are flat-topped, with a 1.0 deep screw-head recess at each end. Here each is a full disc round the M2 hole,
// for strength, with no recess: the heads sit proud and the bed side is flat. Each is capped flat 0.2 under the tube's top
// (ear_cap()), 0.7 over the M2 hole.
module ears() for (x = [0, ref_len - ear_t + 0.02]) translate([x, 0, 0]) rotate([90, 0, 90]) linear_extrude(ear_t - 0.02) translate(recess) difference() { circle(r = ear_r, $fn = 64); circle(d = 2.05, $fn = 48); }
module published() { core(); lift() ears(); if (with_props) lift() props(); }
module installed() translate([ref_len, -ref_front, -ref_top]) rotate([0, 0, 180]) rotate([90, 0, 0]) children();   // a turn, never a mirror

module tear(d) hull() { circle(d = d); translate([d / 2 * 1.414 - 0.01, 0]) square(0.01); }   // point toward +X, up in print
// The mount screws run in vertical pills, as on the stock wiper, not round holes. Published frame: the screw along Z, the pill
// along Y (installed Z).
screw_at = [[5, 17.75], [15, 17.75]];   // from the published mesh
cs_face = ref_back - grow;              // the back jaw's outer face, moved with it
module pill(w) hull() for (t = [0, -screw_travel]) translate([0, t]) circle(d = w);   // down from the hole: the part slides up
module screw_slots() for (p = screw_at) translate([p[0], p[1], 0]) {
    translate([0, 0, cs_face - 0.1]) linear_extrude(cut - cs_face + 0.1) pill(screw_slot_w);   // through the back jaw
    translate([0, 0, cut - 0.01]) linear_extrude(ref_front + jaw_front - tap_wall - cut + 0.01) pill(screw_tap_w);   // into the front jaw, blind: the spring's root stands on its chute face
    hull() for (t = [0, -screw_travel]) translate([0, t, cs_face - 0.1]) cylinder(d1 = screw_cs_d + 0.2, d2 = 0, h = (screw_cs_d + 0.2) / 2, $fn = 40);
}   // 40 facets: at 96 the cone lies almost on the published countersink's facets and the union does not close
jaw_t = -ref_back - ref_slot + ref_front;   // the back jaw, 3.8
jaw_front = 3.9;     // the front jaw, as published: its chute face at published Z 4.2
box_z0 = floor_z - base_t;
function slot_x_of(w) = (ref_len - w) / 2;
slot_x = slot_x_of(head_slot[0]);
// The tall wall, as tall as the deck for its whole length, is on the back side and lies on the bed in print (owner). The low wall is on
// the front side, under the nozzle's way in; it is uppermost in print and starts in mid-air over the head's slot. The head's end tucks
// into a pocket in the back jaw, which keeps its top edge down. Nothing else holds the head yet.
module trough(w = head_slot[0]) let (slot_x = slot_x_of(w)) difference() {
    union() {
        // the back jaw carried down to the floor, and up 2 past the published jaw's rounded foot so no seam is left across it
        translate([0, back_y, box_z0]) cube([ref_len, jaw_t, ref_foot - ref_top - box_z0 + 2]);
        translate([0, back_y - chan, box_z0]) cube([ref_len, chan + 0.5, base_t]);
        translate([ref_len - slot_x - lip, 0, 0]) rotate([90, 0, 90]) linear_extrude(slot_x + lip) polygon([[back_y + 0.3, box_z0 + 0.5], [back_y - chan + 0.02, box_z0 + 0.5], [back_y - chan + 0.02, deck_top + 1], [back_y + 0.3, deck_top + 1]]);   // above_deck() trims it level   // 0.02 short of the floor's end, so no face is shared
        translate([0, back_y + 0.3, 0]) rotate([90, 0, 0]) linear_extrude(chan + 0.28) polygon([[0, box_z0 + 0.5], [slot_x + 1, box_z0 + 0.5], [slot_x + 1, floor_z - 1], [slot_x + 0.95, floor_z - 1], [slot_x - 0.05 - far_wall, floor_z + far_wall], [0, floor_z + far_wall]]);   // its inner face a 45° slope up from the floor, 0.05 shy of the slot's edge so no edge is shared: on its end it holds itself up
    }
    translate([slot_x, back_y - chan - 1, floor_z]) cube([w, chan + 1, head_slot[1]]);
}

// The published jaws are tied only by an end wall at each end, one 2 tall and one 4, with the slot open to the top between them.
// Here one flat deck closes the slot over its whole length at the front jaw's published top, and nothing of the mount stands above
// it: on its end every layer of the mount stands on the one below, and the nozzle crosses one flat face.
deck_top = 1.3;      // the front jaw's top, as published: 0.1 above the tube's top
trim_to = 4.25;      // installed Y: the tall end wall reaches 4.0; the spring and ears lie past 4.3
module deck() translate([0, back_y, -0.01]) cube([ref_len, -back_y + 2.0, deck_top + 0.01]);   // into the front jaw's flat top, past its rounded edge
// The head's slot carried into the back jaw's face; its roof is the keeper, between the mount screws' countersinks.
module keeper_pocket() translate([slot_x, back_y - 0.1, floor_z]) cube([head_slot[0], keeper_inset + 0.1, head_slot[1]]);
module above_deck() translate([-1, -50, deck_top]) cube([ref_len + 2, 50 + trim_to, 10]);

module ear_cap() translate([-1, trim_to, ear_top]) cube([ref_len + 2, 50, 20]);
module wiper() difference() { union() { installed() published(); trough(); deck(); } above_deck(); ear_cap(); keeper_pocket(); installed() screw_slots(); }

// Stand-ins, as installed: the PTFE tube between its ears, and the brush (parts.md) in its channel, bristles up.
module tube_standin() installed() lift() translate([ear_t, ref_tube[0], ref_tube[1]]) rotate([0, 90, 0]) cylinder(d = tube_d, h = ref_len - 2 * ear_t);
module brush_standin(l = brush_head[0]) {   // on its back, its length along X from the origin, centred on Y
    color("#33373d") translate([0, -brush_head[1] / 2, 0]) cube([l, brush_head[1], brush_head[2]]);
    color("#c9a227") translate([max(0, (l - bristles[0]) / 2), -bristles[1] / 2, brush_head[2]]) cube([min(l, bristles[0]), bristles[1], bristles[2]]);
}
module brush_seated() translate([ref_len / 2, back_y + keeper_inset - 0.25, floor_z + 0.2]) rotate([0, 0, -90]) brush_standin();

// Print pose: the back-facing end on the bed, X pointing down. A turn, never a mirror.
if (part == "assembly") { color("#b9a8e0") wiper(); color("#f2f2f2") tube_standin(); brush_seated(); }
else if (part == "print") translate([9, 1.3, ref_len]) rotate([0, 90, 0]) wiper();
