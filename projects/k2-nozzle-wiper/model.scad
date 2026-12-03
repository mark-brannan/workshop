// A sprung nozzle wiper for the K2 Plus: Paul Dryden's "K2 (STANDARD) Filament Wiper Mod", Printables 1739044 (CC BY-NC 4.0),
// with its spring and tube holder as published, the slot over the lip widened, and a brass brush channel behind the back jaw.
// The published mesh is two shells: ref_spring.stl (spring, tube ears, the front jaw's chute half) and ref_mount.stl (the rest).
// Installed: X along the lip and the tube, toward the back of the chamber; +Y the chute side; Z up, Z 0 the slot's closed end.
// Printed tilted 45° about X: the cradle's open end on the bed, the chute end up (owner, 2026-12-02).
// parts: nozzle-wiper, spring-cartridge, fin-ear, fin-middle, fin-front-end, fin-back-end
/* [Nozzle] */
nozzle_z = 4.5;      // the nozzle tip above the lip's top at the lowest setting, the part resting on the lip. Pencil: the photo read of 2026-12-01 at the wipe spot puts it at 6.0 (stock comb teeth tips 6.4, boot underside 7.7); the part slides up to it
tube_press = 0.5;    // tube top = nozzle_z + tube_press: the spring takes it
/* [Mount] */
screw_slot_w = 3.8;    // the mount screws' pills, across: the stock K2 Plus wiper's slots are 3.45 (parts.md); 0.35 more, as printed holes run small
screw_travel = 5.0;    // the pills' length of travel: screw axes from 4.0 to 9.0 below the slot's closed end (owner, 2026-12-02: shortened from 7.5, top end kept). Best guess with the tube on the nozzle: 7.0 ± 0.9 (README)
pill_up = 2.25;        // the pills run this far above the published holes
screw_tap_w = 2.8;     // the front jaw's self-tapped holes, as published, drawn out the same
screw_cs_d = 6.5;      // countersink, as published
tap_wall = 0.9;        // two lines left between the self-tapped pills' ends and the front jaw's chute face
slot_w = 4.0;        // slot over the lip. Pen (owner, 2026-12-01): the wall is "a little over 3.5 mm" by dial calipers and the wall gauge's 4.0 slot slips over it; 7.0 was "too wide, by far". The screws clamp the back jaw to the wall's outer face
/* [Brush: head 40 long, 10.5 wide, 7.4 thick; bristles 32 long, 8 wide, 14 tall (owner, 2026-11-30). Head again, 2026-12-01: width 10.5, "varies by ~.3mm at least"; thickness ~7] */
// The head lies along the wipe, uncut, in a cradle (brush-head-holder session, owner 2026-12-01): floor, a wall each long side with a
// lip over the head's top edges, the far end open so the head slides in; its near end butts the back jaw's face. Held by friction.
brush_head = [40, 10.5, 7.0];   // thickness: the thinner reading, so the tips stand at least 2 over the tube either way (7.4: 2.4)
bristles = [32, 8, 14];
head_slot = [10.7, 7.5];   // across the head, and its thickness (owner, 2026-12-03: 11.0 x 7.8 printed "too loose of a slip fit"; walls in). Pencil: 0.1 a side on the 10.5 width, 0.1 over the 7.4 reading
lip_t = 2.0;         // the lip over the head's top edges: the walls' thickness (owner, 2026-12-01; was 0.8)
lip_in = 1.35;       // over each long shoulder (owner, 2026-12-03: "increase the lip size slightly"; was 1.25): the gap between the lips is the bristles' 8.0
lip_chamfer = 0.5;   // 45° in the slot's two top inside corners, under the lips: it bears on the head's top long edges for friction (owner, 2026-12-03: "a very, very slight chamfer"). With the 7.4 head it presses 0.2; with a 7.0 head it just touches
wing_h = 3.5;        // the walls flare out past the screws' countersinks at the jaw, this tall from the cradle's underside (owner, 2026-12-03: "expand out to the outside of each of the screw slots", asked at about half the cradle). Its top, Z -12.5, is just under the countersinks' foot at the pills' low end (-12.45 with the cut's 0.1 run-out): any taller covers the screw head there
wing_x = 1.5;        // the flare's outer edges at the jaw's face, in from each end: just outside the countersinks (1.65 to 18.35), clear of the jaw's rounded corner
wing_run = 8.0;      // how far out from the jaw's face the flare runs back into the wall. Pencil
keeper_inset = 0;    // no pocket: the head's end butts the back jaw's flat face, clear of the screw heads; friction holds it (owner, 2026-12-01)
base_t = 2.0;        // the cradle's floor (owner, 2026-12-01: thin everything for consistency; was 2.5)
cradle_wall_t = 2.0; // the cradle's long walls, outside the head's slot (owner, 2026-12-01; were 4.5, out to the part's ends)
tips_over_tube = 2.0;   // bristle tips above the tube's top: at least 2 (owner)
/* [Print] */
// The wiper prints tilted 45° about X, the cradle's open end on the bed and the chute end up: every face of it leans 45° or
// stands, so the lips need nothing under them. The cradle's ends are cut level with the bed: at the open end through the head's
// far bottom corner, the lips running on to the bed past it; at the jaw end from the floor at the back jaw's face (owner,
// 2026-12-02: "bring the wall end up all the way, close to the jaws").
// Three breakaway fins, by RUNBOOK "Breakaway fins" (its numbers pencil, borrowed, not yet printed here). In this pose the wiper's
// underside leans at exactly 45°, so nothing under it is an overhang; the fins are there for two other things. The middle one
// props the lean, from the bed to the front jaw: without it the part's weight passes its foot long before the jaws are reached.
// The front jaw starts in mid-air, from its bottom edge at the slot, 32.6 up: three fins under that edge's 20, one 0.6 in from
// each end and the middle one, 7.9 between them. The end two stand beside the cradle, under the two jaws only.
breakaway_fins = "on";   // [on, off, only] shop build exports the fins apart, so they are bodies of their own that touch the wiper only at their ribs
fin_t = 1.0;         // two lines
fin_gap = 0.2;       // up the print, a fin's top to the underside: one layer (ASA; PETG 0.3)
fin_top = [0.6, 1.5];    // a fin narrows to 0.6 over its last 1.5
fin_rib = 0.5;       // each rib, along the bed: one layer tall, as wide as the fin's top
fin_foot = [3.0, 0.6];   // out each side, and high: 0.12 of a fin's height, capped at 3.0
fin_mid_x = 9.5;     // the middle fin's near side: under the floor's middle
fin_end_x = [0.6, 18.4];     // the end fins' near sides: 0.6 in from the front jaw's ends, 0.9 clear of the cradle's walls
fin_mid_ribs = [-42, -38.5, -32, -25, -18, -11, -5.5, 0.07, 2.4];   // installed Y of each rib's low end: about every 5 along the bed, closer at each end; the last two under the front jaw, the first of them at the edge it starts from
fin_end_ribs = [-7.3, -5.2, 0.07, 1.2];   // two under each jaw, none across the lip's slot (Y -4 to 0); the front jaw's second short of the arm's notch (Y 2.1)
edge_r = 1.0;        // the round on the hard outside edges a hand meets
part = "print";      // [print, assembly, chute, wiper, cartridge, tube, brush] assembly: as installed, with the tube and the brush it holds; chute: the stand-in alone; wiper, cartridge, tube, brush: each alone as installed, for the 3D view
with_chute = false;  // assembly: seated on the chute stand-in
/* [Chute stand-in: every number pencil, README "The chute stand-in"] */
chute_lip_t = 3.6;      // the wall the part pinches: "a little over 3.5 mm" (owner, dial calipers, 2026-12-01)
recess_depth = 3.1;     // the cut-out the part rests in, below the chute's main edge: 3.1 to 3.2, a photo read
recess_len = 20.4;      // post's cut-out side to the step: a photo read (20.9 by a later one); the part is 20.0
insert_past_post = [4.8, 14.8];   // insert centres along the lip from the post's cut-out side: a photo read
insert_down = 3.9;      // insert centres below the cut-out's floor: a photo read
insert_d = 4.6;         // drawn, not read
chute_down = 22;        // drawn: how far below the floor the stand-in runs
chute_in = 26;          // drawn: how far the forward wall runs into the chute
chute_on = 10;          // drawn: the lip past the step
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
ear_top = tube_top - 0.2;    // the spring is capped flat here; the ears are not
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
module core() {   // in the published frame, the slot widened by moving the back jaw; the raised spring is the cartridge's
    intersection() { spring(); translate([-1, -50, -50]) cube([ref_len + 2, 100, 50 + ref_front + jaw_front + 0.001]); }   // 0.001 past the chute face: a cut on the face itself leaves loose faces
    intersection() { ref_mount(); big(cut, 50); }
    translate([0, 0, cut]) scale([1, 1, (grow + 0.02) / 0.5]) translate([0, 0, -cut]) intersection() { ref_mount(); big(cut - 0.5, cut); }   // the end walls, drawn out across the wider slot
    translate([0, 0, -grow]) intersection() { ref_mount(); big(ref_back, cut); }
    for (p = screw_at) translate([p[0], p[1], ref_front + jaw_front - tap_wall - 0.1]) cylinder(d = screw_tap_w + 0.2, h = tap_wall + 0.1, $fn = 40);   // the published tap holes closed at the chute face
}
// The published tube ears exist only at each end, so on its end the upper one starts in mid-air. Under it, one small
// breakaway stub standing on the lower ear (`ear_fin`, below). It snaps out before the tube goes in.
recess = [23.25, 11.13];  // the ears' M2 hole, from the published mesh
ear_r = 3.35;        // the ears drawn out to a full disc
ear_t = 2.0;         // as published
// The published ears are flat-topped, with a 1.0 deep screw-head recess at each end. Here each is a full disc round the M2 hole,
// for strength, with no recess: the heads sit proud and the bed side is flat. Never capped: the disc stands 1.35 over the
// tube's top, at the tube's ends, off the nozzle's line across the tube (owner, 2026-12-01: full rings).
module ears() for (x = [0, ref_len - ear_t + 0.02]) translate([x, 0, 0]) rotate([90, 0, 90]) linear_extrude(ear_t - 0.02) translate(recess) difference() { circle(r = ear_r, $fn = 64); circle(d = 2.05, $fn = 48); }
module installed() translate([ref_len, -ref_front, -ref_top]) rotate([0, 0, 180]) rotate([90, 0, 0]) children();   // a turn, never a mirror

// The mount screws run in vertical pills, as on the stock wiper, not round holes. Published frame: the screw along Z, the pill
// along Y (installed Z).
screw_at = [[5, 17.75], [15, 17.75]];   // from the published mesh
cs_face = ref_back - grow;              // the back jaw's outer face, moved with it
module pill(w) hull() for (t = [pill_up, pill_up - screw_travel]) translate([0, t]) circle(d = w);
module screw_slots() for (p = screw_at) translate([p[0], p[1], 0]) {
    translate([0, 0, cs_face - 0.1]) linear_extrude(cut - cs_face + 0.1) pill(screw_slot_w);   // through the back jaw
    translate([0, 0, cut - 0.01]) linear_extrude(ref_front + jaw_front - tap_wall - cut + 0.01) pill(screw_tap_w);   // into the front jaw, blind: the spring's root stands on its chute face
    hull() for (t = [pill_up, pill_up - screw_travel]) translate([0, t, cs_face - 0.1]) cylinder(d1 = screw_cs_d + 0.2, d2 = 0, h = (screw_cs_d + 0.2) / 2, $fn = 40);
}   // 40 facets: at 96 the cone lies almost on the published countersink's facets and the union does not close
jaw_t = -ref_back - ref_slot + ref_front;   // the back jaw, 3.8
jaw_front = 3.9;     // the front jaw, as published: its chute face at published Z 4.2
box_z0 = floor_z - base_t;
function slot_x_of(w) = (ref_len - w) / 2;
slot_x = slot_x_of(head_slot[0]);
chan = brush_head[0] + 0.4;   // the cradle, the head's whole length and 0.4 end play, from the back jaw's face
cradle_top = floor_z + head_slot[1] + lip_t;
// The cradle: a floor the head's whole length; a wall each long side, the same on both, with a lip over the head's shoulder. The
// walls' ends are level with the bed in print: at the jaw end from the floor at the back jaw's face, leaning away from it.
c_far = back_y - chan + floor_z + 0.05;   // the bed, as Y + Z: through the head's far bottom corner (0.05 in, so no edge is shared)
c_wall = back_y + floor_z + 0.05;         // the walls' jaw end, as Y + Z: the floor at the back jaw's face (0.05 past it)
module level_band(c0, c1) translate([-20, 0, 0]) rotate([90, 0, 90]) linear_extrude(60) polygon([[c0 + 60, -60], [c1 + 60, -60], [c1 - 40, 40], [c0 - 40, 40]]);   // c0 <= Y + Z <= c1
module trough(w = head_slot[0]) let (slot_x = slot_x_of(w), y1 = back_y - chan, x0 = slot_x, x1 = slot_x + w) {
    difference() {
        union() {
            // the back jaw carried down to the floor, and up 2 past the published jaw's rounded foot so no seam is left across it
            translate([0, back_y, box_z0]) cube([ref_len, jaw_t, ref_foot - ref_top - box_z0 + 2]);
            translate([x0 - cradle_wall_t, y1, box_z0]) cube([w + 2 * cradle_wall_t, chan + 0.3, base_t]);
            intersection() {   // the walls, both ends cut level with the bed
                for (x = [x0 - cradle_wall_t, x1 - lip_in]) translate([x, y1 - 30, box_z0 + 0.5]) cube([cradle_wall_t + lip_in, chan + 30, cradle_top - box_z0 - 0.5]);
                level_band(c_far, c_wall);
            }
        }
        translate([x0, y1 - 30, floor_z]) cube([w, chan + 30, head_slot[1]]);   // the head, run out the far end
        translate([x0 + lip_in, y1 - 30, floor_z]) cube([w - 2 * lip_in, chan + 30, 20]);   // the bristles' way out, between the lips
    }
    let (zt = floor_z + head_slot[1], c = lip_chamfer) intersection() {   // the chamfers under the lips, cut level with the walls
        for (e = [[x0, 1], [x1, -1]]) translate([0, y1 - 30, 0]) rotate([-90, 0, 0]) linear_extrude(chan + 30 - 0.01)
            polygon([[e[0] - 0.01 * e[1], -(zt + 0.01)], [e[0] + c * e[1], -(zt + 0.01)], [e[0] - 0.01 * e[1], -(zt - c)]]);
        level_band(c_far, c_wall);
    }
    for (e = [[x0, wing_x, 1], [x1, ref_len - wing_x, -1]]) hull() {   // the flare: the jaw's full width at its face, the wall's at wing_run out
        translate([min(e[0], e[1]), back_y - 0.01, box_z0 - 1]) cube([abs(e[1] - e[0]), 0.5, wing_h + 1]);   // 0.49 into the jaw, so no face is shared
        translate([e[2] > 0 ? e[0] - cradle_wall_t : e[0], back_y - wing_run, box_z0 - 1]) cube([cradle_wall_t, 0.02, wing_h + 1]);   // 1 under the seat, trimmed with it
    }
}
// A millimetre scale between the pills on the face the screw heads rest on: grooves from 4 to 11 below the slot's closed end, wider at 5 and 10.
module ticks() for (z = [-9 : 1 : -4]) let (wd = (z == -5) ? 3 : 2) translate([ref_len / 2 - wd / 2, back_y - 0.01, z - 0.25]) cube([wd, 0.51, 0.5]);
// The wall gauge, a comb for the chute wall, is its own print: part-gauge-wall.scad.

// The published jaws are tied only by an end wall at each end, one 2 tall and one 4, with the slot open to the top between them.
// Here one flat deck closes the slot over its whole length at the front jaw's published top, and nothing of the mount stands above
// it: on its end every layer of the mount stands on the one below, and the nozzle crosses one flat face.
deck_top = recess_depth;   // the deck's top: the chute's main edge, the forward wall's height (owner, 2026-12-01: "raise to the height of the wall"); was 2.0. 1.9 under the tube's top
trim_to = 4.25;      // installed Y: the tall end wall reaches 4.0; the spring and ears lie past 4.3
module deck() translate([0, back_y, -0.01]) cube([ref_len, deck_y1 - back_y, deck_top + 0.01]);   // into the front jaw's flat top, past its rounded edge
// The head's slot carried into the back jaw's face; its roof is the keeper, between the mount screws' countersinks.
module keeper_pocket() translate([slot_x, back_y - 0.1, floor_z]) cube([head_slot[0], keeper_inset + 0.1, head_slot[1]]);
module above_deck() translate([-front_wall_gap - gusset_run - 1, -50, deck_top]) cube([ref_len + front_wall_gap + gusset_run + 2, 50 + trim_to, 10]);

// The front end (owner, 2026-12-01). Printer axes: the model's X is the printer's Y, along the lip; the model's +Y is the printer's -X, toward the tube.
// The deck is one flat rectangle at the chute's main edge, the forward wall's own height, so the wall cuts through it: a slot the
// wall's width at installed X 0, open to the chute side. The screw wall is carried on past the corner outside the lip's line, its
// whole height. Past the slot a gusset stands against it, on the forward wall's outside face: upright, across the lip's line, a
// triangle whose long edge runs from the deck's top at its chute-side edge down to the screw wall's bottom. A mound, a smooth ridge
// over the slot, its ceiling flush with the wall's top, joins it to the deck and the front jaw inside the chute.
// Its face lies whole against the forward wall, as the screw wall's lies against the lip: no cut-back, only the slot's slip.
front_wall_t = 3.5;   // the chute's forward wall. Pencil (owner, 2026-11-30): "~3 to 3.5mm (hard to measure)"
front_wall_gap = front_wall_t + 0.5;   // the slot: slip, as the slot over the lip
wrap_drop = -box_z0;  // the screw wall past the front end, below the cut-out's floor: its whole height, to the cradle's base. Pencil (was 6.0)
with_mound = true;    // false: no ridge; nothing then joins the gusset to the front jaw
mound_t = 1.3;        // the ridge's crown over the datum: its ceiling over the slot is the forward wall's top, Z deck_top, no slip (owner, 2026-12-02)
mound_run = 2.5;      // the ridge's smooth shoulder onto the deck, past the slot's face at X 0
mound_back = 2.5;     // its smooth fall onto the screw wall's top, back from the lip's line
mound_round = 0.6;    // the round on its top edge at the chute face
deck_y1 = jaw_front + 0.01;  // the deck's chute-side edge: the front jaw's chute face, 0.01 past it so no face is shared (was 2.0, short of the jaw's rounded edge)
wrap_reach = deck_y1 - (back_y + jaw_t);   // across, from the screw wall's lip face to the front jaw's chute face
gusset_h = deck_top + wrap_drop;           // the deck's top to the screw wall's bottom
gusset_run = 2.0;                          // the gusset's thickness, and the screw wall past the slot (owner, 2026-12-01: thin everything for consistency; was 3.8). Pencil
module yz(x, pts) translate([x, 0, 0]) rotate([90, 0, 90]) linear_extrude(0.01) polygon(pts);   // a 0.01 slice at X = x, drawn in (Y, Z)
function rect(y0, y1, z0, z1) = [[y0, z0], [y1, z0], [y1, z1], [y0, z1]];
module front_end() let (x1 = -front_wall_gap, x2 = x1 - gusset_run, yi = back_y + jaw_t, zb = -wrap_drop, zt = deck_top + 1) {   // like all here, 1 over the deck's top, trimmed with it
    translate([x2, back_y, zb]) cube([-x2 + 0.01, jaw_t, zt - zb]);    // the screw wall
    translate([x2, 0, 0]) rotate([90, 0, 90]) linear_extrude(x1 - x2) polygon([[yi - 0.01, zb], [deck_y1, deck_top], [deck_y1, zt], [yi - 0.01, zt]]);   // the gusset, in (Y, Z)
}
// The mound joins the three walls for strength (owner, 2026-12-02): the front jaw and deck inside the chute, the screw wall, the
// gusset. It sits straight on them, its ceiling over the slot flush with the datum (the forward wall's top, the lip's top edge), and
// its top is one smooth hump: full height over the slot, easing to the deck past X 0, onto the gusset's outer face, and down onto
// the screw wall behind the lip's line; its edge at the chute face rounded. Drawn as a height field, the same mesh every run.
mound_top = deck_top + mound_t;
function ease(t) = let (u = min(1, max(0, t))) 0.5 - 0.5 * cos(180 * u);   // 0 to 1, flat at both ends
module mound() let (x1 = -front_wall_gap, x2 = x1 - gusset_run + 0.01, xe = mound_run, yi = back_y + jaw_t, yb = yi - mound_back, ye = deck_y1 - 0.02,
        zb = deck_top - 0.5, nx = 48, ny = 32, r = mound_round,
        xs = [for (i = [0 : nx]) x2 + (xe - x2) * i / nx], ys = [for (j = [0 : ny]) yb + (ye - yb) * j / ny],
        fx = function (x) x < x1 ? ease((x - x2) / (x1 - x2)) : x <= 0 ? 1 : ease((xe - x) / xe),
        fy = function (y) ease((y - yb) / (yi - yb)),
        rd = function (y) y > ye - r ? r - sqrt(max(0, r * r - pow(y - (ye - r), 2))) : 0,
        h = function (x, y) deck_top + max(0.01, mound_t * fx(x) * fy(y) - rd(y)),
        m = ny + 1, n = (nx + 1) * m, T = function (i, j) i * m + j, B = function (i, j) n + i * m + j)
    difference() {
        polyhedron(concat([for (x = xs, y = ys) [x, y, h(x, y)]], [for (x = xs, y = ys) [x, y, zb]]),
            concat([for (i = [0 : nx - 1], j = [0 : ny - 1]) [T(i, j), T(i, j + 1), T(i + 1, j + 1), T(i + 1, j)]],
                   [for (i = [0 : nx - 1], j = [0 : ny - 1]) [B(i, j), B(i + 1, j), B(i + 1, j + 1), B(i, j + 1)]],
                   [for (j = [0 : ny - 1]) [T(0, j), B(0, j), B(0, j + 1), T(0, j + 1)]],
                   [for (j = [0 : ny - 1]) [T(nx, j), T(nx, j + 1), B(nx, j + 1), B(nx, j)]],
                   [for (i = [0 : nx - 1]) [T(i, 0), T(i + 1, 0), B(i + 1, 0), B(i, 0)]],
                   [for (i = [0 : nx - 1]) [T(i, ny), B(i, ny), B(i + 1, ny), T(i + 1, ny)]]));
        translate([x1, yi, zb - 1]) cube([-x1, deck_y1 + 1 - yi, deck_top - zb + 1]);   // the slot under it, up to the datum
    }
// The spring cartridge (owner, 2026-12-01: the spring and tube holder a separate part, printed in its own orientation). The
// spring, its ears and the tube where they were on the one-piece part (tag k2-nozzle-wiper-one-piece), on a plate against the
// front jaw's chute face. It wraps the jaw (owner, 2026-12-03: "the spring go around that piece, as if it is the big, wide
// dovetail"; simplest version, the whole width of both parts mating): the jaw's ends flare from the chute face back to the
// slot, so the jaw is the dovetail; an arm at each end wraps it, and a ledge under the plate seats on the jaw's foot, so the nozzle's push down on the tube lands on the ledge and the wipe's pull off the face on the dovetails. No screw, no
// pins: friction holds it up. The arms lie inside the jaw's 20, flush with its ends: the forward wall stands 0.2 off the X 0 end.
face_y = jaw_front;   // installed Y of the front jaw's chute face: 3.9
plate_t = 2.5;        // across, from the chute face. Pencil
plate_z = [box_z0, -12.0];   // installed Z: the jaw's foot up into the spring's root bar (-13.6 to -12.0). Pencil
step_t = 1.3;         // the step over the spring root's fillet: 0.3 to 0.8 clear of the first loop
step_h = 2.0;         // from the plate's top, to installed Z -10
dt_back = 1.4;        // the jaw's end at the slot face (Y 0), along X: the arm's 1.2 and the slip. The jaw is the dovetail:
dt_front = 2.9;       // ... and at the chute face, narrower, so the jaw flares toward the slot over its whole 3.9; 0.7 of jaw beside the tap pills (X 3.6, 16.4) where they end
dt_clear = 0.2;       // slip, on every face. Pencil: generous, printed faces run fat
ledge_t = 2.0;        // the ledge under the jaw's foot: the walls' thickness
arm_top = deck_top - 0.3;   // the arms stop short of the deck's top: the ledge is the one stop
function dt_notch(x0, s) = [for (p = [[-dt_clear, -0.01], [dt_back, -0.01], [dt_front, face_y], [dt_front, face_y + 1], [-dt_clear, face_y + 1]]) [x0 + s * p[0], p[1]]];   // from the slip outside the part's end, so the arm, flush with it, clears the screw wall
module dt_notches() for (e = [[0, 1], [ref_len, -1]]) translate([0, 0, box_z0 - 1]) linear_extrude(30) polygon(dt_notch(e[0], e[1]));   // up through the mound: the arms come down from above
module dt_arm2d() intersection() {
    for (e = [[0, 1], [ref_len, -1]]) offset(delta = -dt_clear) polygon(dt_notch(e[0], e[1]));
    translate([0, -10]) square([ref_len, face_y + 10 + 0.3]);   // 0.3 into the plate, so no face lies near another
}
module dt_arms() {   // the arms, and the ledge under the jaw's foot joining them, drawn as one section so their faces are one
    translate([0, dt_clear + 0.05, box_z0 - ledge_t]) cube([ref_len, face_y - dt_clear - 0.04, ledge_t]);   // the ledge under the foot, the arms' depth
    translate([0, 0, box_z0 - ledge_t]) linear_extrude(arm_top - box_z0 + ledge_t) dt_arm2d();   // down through the ledge, so no face is shared
}
module cartridge() difference() {
    union() {
        intersection() {   // the spring as on the one-piece part, cut at the chute face
            difference() { installed() lift() intersection() { spring(); translate([-1, -50, ref_front + jaw_front - 0.1]) cube([ref_len + 2, 100, 50]); } translate([-1, face_y - 0.1, deck_top]) cube([ref_len + 2, trim_to - face_y + 0.1, 10]); ear_cap(); }   // the deck's trim, on this side of the face only
            translate([-1, face_y, -50]) cube([ref_len + 2, 50, 100]);
        }
        installed() lift() ears();
        translate([0, face_y, plate_z[0] - ledge_t]) cube([ref_len, plate_t, plate_z[1] - plate_z[0] + ledge_t]);
        translate([0, face_y, plate_z[1] - 0.01]) cube([ref_len, step_t, step_h + 0.01]);   // a step over the root's fillet, clear of the first loop
        dt_arms();
    }
    translate([-1, face_y - 1, plate_z[1] + step_h]) cube([ref_len + 2, 1 + step_t, 4]);   // the fillet's tip above the step: cut at the chute face it was a sliver
}
module below_seat() translate([-50, -80, box_z0 - 50]) cube([100, 160, 50]);   // the jaws' bottoms flush with the cradle's: the published front jaw's foot, 1 low, is cut here
module ear_cap() translate([-1, trim_to, ear_top]) cube([ref_len + 2, 50, 20]);
// The fins, drawn in the print's own frame: X as installed, Y along the bed, Z up. Each is an upright wall on a foot, its top a
// layer under the wiper's underside and narrowed, touching it only at its ribs. They break off.
fin_k = (2 * box_z0 - c_far) / sqrt(2);        // the underside in print: Z = Y + fin_k
function fin_y(y) = (y - box_z0) / sqrt(2);    // print Y of the underside at installed Y
fin_y1 = fin_y(jaw_front) - 0.35;              // every fin's high end: just short of the front jaw's chute face
fin_mid_y0 = fin_gap + 2.0 - fin_k;            // the middle fin starts where it is 2.0 tall: no point on the bed
fin_end_y0 = fin_y(back_y) - 1.5;              // the end fins start 1.5 before the back jaw's outer face: 9.4 long, 34.8 tall
module fin_wall(y0, drop, t) translate([(fin_t - t) / 2, 0, 0]) rotate([90, 0, 90]) linear_extrude(t)
    polygon([[y0, 0], [fin_y1, 0], [fin_y1, fin_y1 + fin_k - drop], [y0, max(0.01, y0 + fin_k - drop)]]);
module fin(x, y0, ribs, heel) translate([x, 0, 0]) {   // heel: the foot's run past the low end
    hull() { fin_wall(y0, fin_gap + fin_top[1], fin_t); fin_wall(y0, fin_gap, fin_top[0]); }
    translate([-fin_foot[0], y0 - heel, 0]) cube([fin_t + 2 * fin_foot[0], fin_y1 - y0 + heel + fin_foot[0], fin_foot[1]]);
    for (y = ribs) let (r = fin_y(y), s = r + fin_rib) translate([(fin_t - fin_top[0]) / 2, 0, 0]) rotate([90, 0, 90]) linear_extrude(fin_top[0])
        polygon([[r, r + fin_k - fin_gap - 0.01], [s, s + fin_k - fin_gap - 0.01], [s, s + fin_k], [r, r + fin_k]]);   // 0.01 into the fin's top; its own top on the underside
}
module fins() {
    fin(fin_mid_x, fin_mid_y0, fin_mid_ribs, 0.2);   // a short heel: the wiper's own foot is 2 away
    for (x = fin_end_x) fin(x, fin_end_y0, fin_end_ribs, fin_foot[0]);
}
// The ear fin, as installed (the cartridge's frame): a short straight stub at the ear's free edge, on the far side of the M2
// axis from the spring, from a gap over the lower ear to a gap under the upper one, touching that only at its ribs. RUNBOOK's
// two lines, narrowed to 0.6 at its top, three ribs (owner, 2026-12-03: the one-line 0.5 stub was too thin, "~1mm"; a half-ring
// was too big). 3.0 long, under RUNBOOK's 7 for a short fin: the ear is 6.7 across, and 15.6 tall is 5.2 times it, inside 6.
// support-fins puts one 1.0 wall 5.9 long in the same place, 2.2 to 17.8 up.
ear_fin_t = fin_t;         // two lines
ear_fin_r = ear_r - 0.6;   // outer face: 0.6 in from the ear's free edge; the inner face 0.65 clear of the M2 hole
ear_fin_len = 3.0;         // along the edge: 15.6 tall is 5.2 times it
ear_fin_ribs = [-1.0, 0, 1.0];   // along the stub from its middle: three, the fewest RUNBOOK gives a fin
ear_axis = [recess[1] - lift_in - ref_front, recess[0] + rise - ref_top];   // installed (Y, Z) of the ears' M2 axis
ear_fin_h = (ref_len - ear_t + 0.02) - (ear_t - 0.02) - 2 * fin_gap;   // between the ears, less a gap at each end
ear_fin_c = -ear_fin_r + ear_fin_t / 2;   // the stub's mid-thickness, local
module ear_fin() translate([ear_t - 0.02 + fin_gap, ear_axis[0], ear_axis[1]]) rotate([0, 90, 0]) {   // local -u is installed +Z
    hull() {
        linear_extrude(ear_fin_h - fin_top[1]) translate([ear_fin_c - ear_fin_t / 2, -ear_fin_len / 2]) square([ear_fin_t, ear_fin_len]);
        linear_extrude(ear_fin_h) translate([ear_fin_c - fin_top[0] / 2, -ear_fin_len / 2]) square([fin_top[0], ear_fin_len]);
    }
    translate([0, 0, ear_fin_h - 0.01]) linear_extrude(fin_gap + 0.01) for (v = ear_fin_ribs) translate([ear_fin_c - fin_top[0] / 2, v - fin_rib / 2]) square([fin_top[0], fin_rib]);   // top on the ear's underside
}
// A round on an outside edge: the edge at p, the solid lying toward (sa, sb) in the plane across the edge.
module mask2(r, sa, sb) scale([sa, sb]) difference() { translate([-0.01, -0.01]) square(r + 0.01); translate([r, r]) circle(r, $fn = 32); }
module round_y(x, z, y0, y1, sx, sz, r = edge_r) translate([x, y0, z]) rotate([-90, 0, 0]) linear_extrude(y1 - y0) mask2(r, sx, -sz);
module round_z(x, y, z0, z1, sx, sy, r = edge_r) translate([x, y, z0]) linear_extrude(z1 - z0) mask2(r, sx, sy);
module round_x(y, z, x0, x1, sy, sz, r = edge_r) translate([x0, y, z]) rotate([90, 0, 90]) linear_extrude(x1 - x0) mask2(r, sy, sz);
module edge_rounds() let (xa = slot_x - cradle_wall_t, xb = slot_x + head_slot[0] + cradle_wall_t, ya = c_far - cradle_top - 1, xf = -front_wall_gap - gusset_run) {
    for (s = [[xa, 1], [xb, -1]]) {   // the cradle's long outside edges, top and bottom, and the lips' inner top edges
        round_y(s[0], box_z0, ya, back_y - wing_run, s[1], 1);   // up to the flare
        round_y(s[0], cradle_top, ya, back_y - 0.01, s[1], -1);
    }
    round_y(slot_x + lip_in, cradle_top, ya, back_y - 0.01, -1, -1, 0.6);
    round_y(slot_x + head_slot[0] - lip_in, cradle_top, ya, back_y - 0.01, 1, -1, 0.6);
    round_z(ref_len, back_y, box_z0 - 1, deck_top + 1, -1, 1, 1.5);   // the screw wall's outer corners
    round_z(xf, back_y, box_z0 - 1, deck_top + 1, 1, 1, 1.5);
    round_x(back_y, deck_top, xf - 1, ref_len + 1, 1, -1);           // the deck's long top edges, the nozzle's way across
    round_x(deck_y1, deck_top, xf - 1, ref_len + 1, -1, -1);
    round_y(ref_len, deck_top, back_y - 1, deck_y1 + 1, -1, -1);     // its top edge at the X 20 end
}
module far_cut() level_band(c_far - 100, c_far);   // below the bed
module wiper() union() {
    difference() { union() { installed() core(); trough(); deck(); front_end(); } above_deck(); ear_cap(); keeper_pocket(); installed() screw_slots(); ticks(); dt_notches(); below_seat(); edge_rounds(); far_cut(); }
    if (with_mound) difference() { mound(); dt_notches(); }     // after the deck's trim: it stands over the deck; the arm's notch through it
}

// Stand-ins, as installed: the PTFE tube between its ears, and the brush (parts.md) in its channel, bristles up.
module tube_standin() installed() lift() translate([ear_t, ref_tube[0], ref_tube[1]]) rotate([0, 90, 0]) cylinder(d = tube_d, h = ref_len - 2 * ear_t);
module brush_standin(l = brush_head[0]) {   // on its back, its length along X from the origin, centred on Y
    color("#33373d") translate([0, -brush_head[1] / 2, 0]) cube([l, brush_head[1], brush_head[2]]);
    color("#c9a227") translate([max(0, (l - bristles[0]) / 2), -bristles[1] / 2, brush_head[2]]) cube([min(l, bristles[0]), bristles[1], bristles[2]]);
}
module brush_seated() translate([ref_len / 2, back_y + keeper_inset - 0.25, floor_z + 0.2]) rotate([0, 0, -90]) brush_standin();

// The chute where the part sits, as installed, from what is known: the lip the jaws pinch, its outer face against the back jaw;
// the cut-out in it, whose floor is Z 0; the forward wall at the part's front end, standing to the main edge; the lip past the
// step at the far end; the two inserts. The part lies midway along the cut-out. A stand-in for seating, never a printed part.
recess_x0 = (ref_len - recess_len) / 2;   // the post's cut-out side
lip_y0 = back_y + jaw_t;                  // the lip's outer face, clamped to the back jaw
module chute_standin() {
    color("#4a4f55") difference() {
        union() {
            translate([recess_x0, lip_y0, -chute_down]) cube([recess_len, chute_lip_t, chute_down]);   // the lip under the cut-out
            translate([recess_x0 - front_wall_t, lip_y0, -chute_down]) cube([front_wall_t, chute_in, chute_down + recess_depth]);   // the forward wall, the post its corner
            translate([recess_x0 + recess_len, lip_y0, -chute_down]) cube([chute_on, chute_lip_t, chute_down + recess_depth]);   // past the step
        }
        for (x = insert_past_post) translate([recess_x0 + x, lip_y0 - 1, -insert_down]) rotate([-90, 0, 0]) cylinder(d = insert_d, h = chute_lip_t + 2, $fn = 48);
    }
    color("#b08d3c") for (x = insert_past_post) translate([recess_x0 + x, lip_y0, -insert_down]) rotate([-90, 0, 0]) difference() {
        cylinder(d = insert_d + 0.02, h = chute_lip_t, $fn = 48);
        translate([0, 0, -1]) cylinder(d = 2.5, h = chute_lip_t + 2, $fn = 32);   // M3's tap bore
    }
}

// Print pose: the wiper tilted 45° about X, the cradle's open end on the bed, over its three fins. The cartridge on its end beside it.
if (part == "assembly") { color("#b9a8e0") wiper(); color("#e0a050") cartridge(); color("#f2f2f2") tube_standin(); brush_seated(); if (with_chute) chute_standin(); }
else if (part == "chute") chute_standin();
else if (part == "wiper") wiper();
else if (part == "cartridge") cartridge();
else if (part == "tube") tube_standin();
else if (part == "brush") brush_seated();
else if (part == "print") {
    if (breakaway_fins != "only") { translate([0, 0, -c_far / sqrt(2)]) rotate([45, 0, 0]) wiper(); translate([50, -30, 0]) rotate([0, -90, 0]) cartridge(); }
    if (breakaway_fins != "off") { fins(); translate([50, -30, 0]) rotate([0, -90, 0]) ear_fin(); }
}
// the cartridge on its end, the X 0 end on the bed: the spring's whole section in every layer
