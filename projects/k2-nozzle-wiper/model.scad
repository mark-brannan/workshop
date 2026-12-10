// A sprung nozzle wiper for the K2 Plus: Paul Dryden's "K2 (STANDARD) Filament Wiper Mod", Printables 1739044 (CC BY-NC 4.0),
// with its spring and tube holder as published, the slot over the lip widened, and a brass brush channel behind the back jaw.
// The published mesh is two shells: ref_spring.stl (spring, tube ears, the front jaw's chute half) and ref_mount.stl (the rest).
// Frame of every installed output (part = assembly, wiper, cartridge, brush_cartridge, chute, tube, brush) and of every position
// set below: the origin is the datum (owner, 2026-12-01), the top outside corner of the chute wall at the forward wall's end, at
// the chute's main edge, not the recess floor; the axes are the K2 Plus machine's. +X outward from the chute, +Y toward the back
// of the chamber, along the chute wall; Z up. Machine X, Y = datum X, Y + (159.2, 366.8) (pen).
// The modules below are drawn in a construction frame, turned into the datum frame once by to_datum(): construction X along the
// chute wall toward the back of the chamber, +Y chute-ward, Z 0 the recess floor (the slot's closed end), recess_depth under the
// main edge. Print poses are built from the construction frame and do not change with it.
// Printed as installed, feet on the bed; the flat spring on its back, its ears standing up.
// parts: brush-cartridge, nozzle-wiper, spring-cartridge
/* [Nozzle] */
nozzle_z = 1.4;      // datum Z: the nozzle tip over the chute's main edge at the lowest setting, the part resting in the recess (4.5 over the recess floor). Pencil: the photo read of 2026-12-01 at the wipe spot puts it at 6.0 over the recess floor (stock comb teeth tips 6.4, boot underside 7.7); the part slides up to it
tube_x = -9.5;       // datum X of the tube's crown (its axis): the README Spec, where the stock blade's crest stood, 9.5 chute-ward of the datum (machine X149.7). Invariant (owner, 2026-12-06)
tube_z = 1.7;        // datum Z of the tube's crown, the part resting in the recess: the README Spec, 1.7 over the main edge. Invariant (owner, 2026-12-06)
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
brush_head = [40, 10.5, 7.0];   // thickness: the thinner reading, so the tips stand at least tips_over_tube over the tube either way (7.4: 0.4 more)
bristles = [32, 8, 14];
head_slot = [10.7, 7.5];   // across the head, and its thickness (owner, 2026-12-03: 11.0 x 7.8 printed "too loose of a slip fit"; walls in). Pencil: 0.1 a side on the 10.5 width, 0.1 over the 7.4 reading
lip_t = 2.0;         // the lip over the head's top edges: the walls' thickness (owner, 2026-12-01; was 0.8)
lip_in = 1.35;       // over each long shoulder (owner, 2026-12-03: "increase the lip size slightly"; was 1.25): the gap between the lips is the bristles' 8.0
lip_chamfer = 0.5;   // 45° in the slot's two top inside corners, under the lips: it bears on the head's top long edges for friction (owner, 2026-12-03: "a very, very slight chamfer"). With the 7.4 head it presses 0.2; with a 7.0 head it just touches
// The brush cartridge (owner, 2026-12-03): the cradle is its own part, off the mount without tools. It wraps the screw wall as the
// spring cartridge wraps the front jaw, on the same dovetail (dt_*, below) so one gauge proves both: an arm at each end of the
// wall slides down a notch in the wall's outer face and stands on the notch's floor, which takes the nozzle's push down; the
// dovetails take the wipe's pull and the brush's lean off the face. Full-height ears join each arm to the cradle's wall.
bt_end = 1.5;        // the screw wall carried past X 20, so the notch at that end leaves 1.8 of wall beside the screw's pill (0.3 at 20). Pencil: room beside the chute not read
brush_notches = false;  // true: the old dovetail, notches in the screw wall and ears; false: the 45° end rails (owner, 2026-12-04: B, "less material, let's try it")
notch_floor = 2.0;   // the screw wall's foot left whole under each notch: the arms stand on it
ear_run = 8.0;       // the ears' run out from the wall's face into the cradle's walls. Pencil
keeper_inset = 0;    // no pocket: the head's end butts the back jaw's flat face, clear of the screw heads; friction holds it (owner, 2026-12-01)
base_t = 2.0;        // the cradle's floor (owner, 2026-12-01: thin everything for consistency; was 2.5)
cradle_wall_t = 2.0; // the cradle's long walls, outside the head's slot (owner, 2026-12-01; were 4.5, out to the part's ends)
brush_dx = 0;           // datum X shift of the brush stand-in alone (part = brush), for the bare-mount view; the cartridge does not follow
tips_over_tube = 2.0;   // bristle tips above the tube's top: 5.0 rubbed the hotend body (owner, 2026-12-08: "too high for sure"), as on the bare mount; the seat under the spring and the seat under the brush both hang from it, 3.0 lower together (owner, 2026-12-09: "Lower the seat and lower the seat on the opposite side to match"). 2.0 is the owner's floor, "at least 2"; was 5.0 (owner, 2026-12-07)
/* [Print] */
// Every part prints as installed, its foot on the bed: the mount on the jaws' feet, the deck a 4.0 bridge over the slot; the
// brush cartridge on its floor (owner, 2026-12-03: "model it and just try it"). The flat spring (spring_a) on its back.
fin_t = 1.0;         // two lines
fin_gap = 0.2;       // up the print, a fin's top to the underside: one layer (ASA; PETG 0.3)
fin_top = [0.6, 1.5];    // a fin narrows to 0.6 over its last 1.5
fin_rib = 0.5;       // each rib, along the bed: one layer tall, as wide as the fin's top
fin_side = 0.35;     // a fin beside the part, clear of it (RUNBOOK)
with_supports = true;   // the breakaway fins under the two cartridges' hook lips (brush_fin, spring_lip_fin); false: the parts as used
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
recess = [23.25, 11.13];  // the ears' M2 hole, from the published mesh
tube_d = 4.0;
$fn = 96;

grow = slot_w - ref_slot;
cut = ref_front - ref_slot / 2;   // mid slot: the back jaw moves away from here
back_y = -(ref_front - ref_back) - grow;   // installed: the back jaw's outer face, the trough's near wall
tube_top = tube_z + recess_depth;   // construction Z: tube_z is over the main edge, recess_depth over the floor
rise = tube_top - (recess[0] - ref_top + tube_d / 2);   // the spring, ears and tube, raised off the published 1.2: the ears' M2 axis holds the tube, so the crown lands on tube_top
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
    intersection() { spring(); translate([-1, -50, -50]) cube([ref_len + 2, 100, 50 + ref_front + $jf + 0.001]); }   // 0.001 past the chute face: a cut on the face itself leaves loose faces
    intersection() { ref_mount(); big(cut, 50); }
    translate([0, 0, cut]) scale([1, 1, (grow + 0.02) / 0.5]) translate([0, 0, -cut]) intersection() { ref_mount(); big(cut - 0.5, cut); }   // the end walls, drawn out across the wider slot
    translate([0, 0, -grow]) intersection() { ref_mount(); big(ref_back, cut); }
    for (p = screw_at) translate([p[0], p[1], ref_front + $jf - tap_wall - 0.1]) cylinder(d = screw_tap_w + 0.2, h = tap_wall + 0.1, $fn = 40);   // the published tap holes closed at the chute face
}
// The published tube ears exist only at each end, so on its end the upper one starts in mid-air. Under it, one small
// breakaway stub standing on the lower ear (`ear_fin`, below). It snaps out before the tube goes in.
ear_r = 3.35;        // the ears drawn out to a full disc
ear_t = 2.0;         // as published
// The published ears are flat-topped, with a 1.0 deep screw-head recess at each end. Here each is a full disc round the M2 hole,
// for strength, with no recess: the heads sit proud and the bed side is flat. Never capped: the disc stands 1.35 over the
// tube's top, at the tube's ends, off the nozzle's line across the tube (owner, 2026-12-01: full rings).
module ears() for (x = [0, ref_len - ear_t + 0.02]) translate([x, 0, 0]) rotate([90, 0, 90]) linear_extrude(ear_t - 0.02) translate(recess) difference() { circle(r = ear_r, $fn = 64); circle(d = 2.05, $fn = 48); }
module installed() translate([ref_len, -ref_front, -ref_top]) rotate([0, 0, 180]) rotate([90, 0, 0]) children();   // a turn, never a mirror

// The mount screws run in vertical pills, as on the stock wiper, not round holes. Published frame: the screw along Z, the pill
// along Y (construction Z).
screw_at = [[5, 17.75], [15, 17.75]];   // from the published mesh
cs_face = ref_back - grow;              // the back jaw's outer face, moved with it
module pill(w) hull() for (t = [pill_up, pill_up - screw_travel]) translate([0, t]) circle(d = w);
module screw_slots() for (p = screw_at) translate([p[0], p[1], 0]) {
    translate([0, 0, cs_face - 0.1]) linear_extrude(cut - cs_face + 0.1) pill(screw_slot_w);   // through the back jaw
    translate([0, 0, cut - 0.01]) linear_extrude(ref_front + $jf - tap_wall - cut + 0.01) pill(screw_tap_w);   // into the front jaw, blind: the spring's root stands on its chute face
    hull() for (t = [pill_up, pill_up - screw_travel]) translate([0, t, cs_face - 0.1]) cylinder(d1 = screw_cs_d + 0.2, d2 = 0, h = (screw_cs_d + 0.2) / 2, $fn = 40);
}   // 40 facets: at 96 the cone lies almost on the published countersink's facets and the union does not close
jaw_t = -ref_back - ref_slot + ref_front;   // the back jaw, 3.8
jaw_front = 3.9;     // the front jaw, as published: its chute face at published Z 4.2
rail_h = 2.0;        // up from the seat (owner, 2026-12-04: thicker; was 1.5)
seat_h = 2.5;         // the stop: a shelf on the mount across the jaw's foot, under the cartridge's whole rim, which lands on it. Pencil
box_z0 = floor_z - rail_h - seat_h;   // the head rests on the brush rail's top, the rail on the shelf (owner, 2026-12-04: the foot 2.5 lower, the rail continuous)
function slot_x_of(w) = (ref_len - w) / 2;
slot_x = slot_x_of(head_slot[0]);
chan = brush_head[0] + 0.4;   // the cradle, the head's whole length and 0.4 end play, from the back jaw's face
xg = ref_len + bt_end;                // and its near end
// The back jaw carried down to the floor, and up 2 past the published jaw's rounded foot so no seam is left across it; past X 20
// the screw wall carried on bt_end, up to a round's width under the deck's top.
module back_jaw() {
    translate([0, back_y, box_z0]) cube([ref_len, jaw_t, ref_foot - ref_top - box_z0 + 2]);
    translate([ref_len - 0.01, back_y, box_z0]) cube([bt_end + 0.01, jaw_t, deck_top - edge_r - box_z0]);
}
// The dovetail at a corner of the screw wall's outer face, the spring's section turned to face out: x0 the wall's end, s inward.
function dt_back(x0, s, y0 = back_y, t = jaw_t) = [for (p = [[-dt_clear, -1], [dt_face + (dt_face - dt_root) / t, -1], [dt_root, t + 0.01], [-dt_clear, t + 0.01]]) [x0 + s * p[0], y0 + p[1]]];   // from the slip outside the end, so the arm lies flush with it
module dt_back_notches() for (e = [[xf, 1], [xg, -1]]) translate([0, 0, box_z0 + notch_floor]) linear_extrude(deck_top + 2 - box_z0 - notch_floor) polygon(dt_back(e[0], e[1]));
module dt_back_arm(x0, s, y0, z0, z1) translate([0, 0, z0]) linear_extrude(z1 - z0) {
    intersection() { offset(delta = -dt_clear) polygon(dt_back(x0, s, y0)); translate([min(x0, x0 + 5 * s), y0 - dt_clear - 0.3]) square([5, jaw_t + dt_clear + 0.3]); }   // across the gap at its full width, 0.3 into the ear
}
// The cradle: a floor the head's whole length; a wall each long side, the same on both, with a lip over the head's shoulder and a
// small chamfer under it; the far end open. Its near end stands dt_clear off the wall's face; the head butts the face itself.
module brush_cartridge() let (w = head_slot[0], x0 = slot_x, x1 = slot_x + w, y1 = back_y - chan, ye = back_y - dt_clear, zt = head_z + head_slot[1], c = lip_chamfer) {
    difference() {
        union() {
            translate([x0 - cradle_wall_t, y1, box_z0]) cube([w + 2 * cradle_wall_t, ye - y1, cradle_top - box_z0]);
            if (brush_notches) for (e = [[xf, x0, x0 - cradle_wall_t], [x1, xg, x1]]) hull() {   // the dovetail's ears, the wall's whole width at its face, the cradle's wall ear_run out
                translate([e[0], ye - 0.02, box_z0]) cube([e[1] - e[0], 0.02, cradle_top - box_z0]);
                translate([e[2], ye - ear_run, box_z0]) cube([cradle_wall_t, 0.02, cradle_top - box_z0]);
            }
            if (brush_notches) for (e = [[xf, 1], [xg, -1]]) dt_back_arm(e[0], e[1], back_y, box_z0 + notch_floor, cradle_top);
            if (!brush_notches) {   // owner, 2026-12-04: hook only a little over the rail; the material into a base plate the mount's width
                translate([xf, back_y - bt_reach - 2, seat_top + rail_clear]) cube([xg - xf, bt_reach + 2 - rail_clear, bt_hook_top - seat_top - rail_clear]);   // the hook band, the wall's length, 2 past the shelf
                translate([xf, back_y - bt_reach - bt_plate, box_z0]) cube([xg - xf, bt_plate, seat_top + 0.5 - box_z0]);   // the base plate, its edge against the shelf's
            }
        }
        translate([x0, y1 - 1, head_z]) cube([w, ye - y1 + 2, head_slot[1]]);   // the head, open at both ends
        if (!brush_notches) along_x(xf - 1, xg + 1) bt_pass();
        translate([x0 + lip_in, y1 - 1, head_z]) cube([w - 2 * lip_in, ye - y1 + 2, 20]);   // the bristles' way out, between the lips
        for (s = [[x0 - cradle_wall_t, 1], [x1 + cradle_wall_t, -1]]) {   // the cradle's long outside edges, top and bottom, up to the ears
            round_y(s[0], box_z0, y1 - 1, ye - ear_run, s[1], 1);
            round_y(s[0], cradle_top, y1 - 1, ye - ear_run, s[1], -1);
        }
        round_y(x0 + lip_in, cradle_top, y1 - 1, ye + 1, -1, -1, 0.6);   // the lips' inner top edges
        round_y(x1 - lip_in, cradle_top, y1 - 1, ye + 1, 1, -1, 0.6);
    }
    for (e = [[x0, 1], [x1, -1]]) translate([0, y1, 0]) rotate([-90, 0, 0]) linear_extrude(ye - y1 - 0.01)   // the chamfers under the lips; 0.01 short of the end face, or the mesh is left open there
        polygon([[e[0] - 0.01 * e[1], -(zt + 0.01)], [e[0] + c * e[1], -(zt + 0.01)], [e[0] - 0.01 * e[1], -(zt - c)]]);
}
// A millimetre scale between the pills on the face the screw heads rest on: grooves from 4 to 11 below the slot's closed end, wider at 5 and 10.
module ticks() for (z = [-9 : 1 : -4]) let (wd = (z == -5) ? 3 : 2) translate([ref_len / 2 - wd / 2, back_y - 0.01, z - 0.25]) cube([wd, 0.51, 0.5]);
// The wall gauge, a comb for the chute wall, is its own print: part-gauge-wall.scad.

// The published jaws are tied only by an end wall at each end, one 2 tall and one 4, with the slot open to the top between them.
// Here one flat deck closes the slot over its whole length at the front jaw's published top, and nothing of the mount stands above
// it: on its end every layer of the mount stands on the one below, and the nozzle crosses one flat face.
deck_top = recess_depth;   // the deck's top: the chute's main edge, the forward wall's height (owner, 2026-12-01: "raise to the height of the wall"); was 2.0. 1.9 under the tube's top
trim_to = 4.25;      // construction Y: the tall end wall reaches 4.0; the spring and ears lie past 4.3
module deck() translate([0, back_y, -0.01]) cube([ref_len, $deck_y1 - back_y, deck_top + 0.01]);   // into the front jaw's flat top, past its rounded edge
// The head's slot carried into the back jaw's face; its roof is the keeper, between the mount screws' countersinks.
module keeper_pocket() translate([slot_x, back_y - 0.1, head_z]) cube([head_slot[0], keeper_inset + 0.1, head_slot[1]]);
module above_deck() translate([-front_wall_gap - gusset_run - 1, -50, deck_top]) cube([ref_len + front_wall_gap + gusset_run + 2, 50 + trim_to, 10]);

// The front end (owner, 2026-12-01). Construction X is the machine's +Y, along the chute wall; construction +Y is the machine's -X, chute-ward (to_datum()).
// The deck is one flat rectangle at the chute's main edge, the forward wall's own height, so the wall cuts through it: a slot the
// wall's width at construction X 0, open to the chute side. The screw wall is carried on past the corner outside the lip's line, its
// whole height. Past the slot a gusset stands against it, on the forward wall's outside face: upright, across the lip's line, a
// triangle whose long edge runs from the deck's top at its chute-side edge down to the screw wall's bottom. A mound, a smooth ridge
// over the slot, its ceiling flush with the wall's top, joins it to the deck and the front jaw inside the chute.
// Its face lies whole against the forward wall, as the screw wall's lies against the lip: no cut-back, only the slot's slip.
front_wall_t = 3.5;   // the chute's forward wall. Pencil (owner, 2026-11-30): "~3 to 3.5mm (hard to measure)"
front_wall_gap = front_wall_t + 0.2;   // the slot: a close fit (owner, 2026-12-09: "I want a close fit (for plastic and 3d prints)"); was 0.5, as the slot over the lip. Pencil
wrap_drop = -box_z0;  // the screw wall past the front end, below the cut-out's floor: its whole height, to the cradle's base. Pencil (was 6.0)
with_mound = true;    // false: no ridge; nothing then joins the gusset to the front jaw
mound_t = 1.3;        // the ridge's crown over the datum: its ceiling over the slot is the forward wall's top, Z deck_top, no slip (owner, 2026-12-02)
mound_run = 2.5;      // the ridge's smooth shoulder onto the deck, past the slot's face at X 0
mound_back = 2.5;     // its smooth fall onto the screw wall's top, back from the lip's line
mound_round = 0.6;    // the round on its top edge at the chute face
deck_y1 = jaw_front + 0.01;  // the deck's chute-side edge: the front jaw's chute face, 0.01 past it so no face is shared (was 2.0, short of the jaw's rounded edge)
$jf = jaw_front;          // the front jaw's chute face as drawn, published Z less ref_front: wiper() sets it per joint
$deck_y1 = $jf + 0.01;
c_face = 2.0;             // C: the front jaw thinned to the bare's plate (owner, 2026-12-09: "match the bare"); the tap pills keep tap_wall, ~1.1 of thread
wrap_reach = deck_y1 - (back_y + jaw_t);   // across, from the screw wall's lip face to the front jaw's chute face
gusset_h = deck_top + wrap_drop;           // the deck's top to the screw wall's bottom
gusset_run = 2.0;                          // the gusset's thickness, and the screw wall past the slot (owner, 2026-12-01: thin everything for consistency; was 3.8). Pencil
xf = -front_wall_gap - gusset_run;   // the screw wall's far end, past the forward wall's slot
module yz(x, pts) translate([x, 0, 0]) rotate([90, 0, 90]) linear_extrude(0.01) polygon(pts);   // a 0.01 slice at X = x, drawn in (Y, Z)
function rect(y0, y1, z0, z1) = [[y0, z0], [y1, z0], [y1, z1], [y0, z1]];
module front_end() let (x1 = -front_wall_gap, x2 = x1 - gusset_run, yi = back_y + jaw_t, zb = -wrap_drop, zt = deck_top + 1) {   // like all here, 1 over the deck's top, trimmed with it
    translate([x2, back_y, zb]) cube([-x2 + 0.01, jaw_t, zt - zb]);    // the screw wall
    translate([x2, 0, 0]) rotate([90, 0, 90]) linear_extrude(x1 - x2) polygon([[yi - 0.01, zb - 0.1], [$deck_y1, deck_top], [$deck_y1, zt], [yi - 0.01, zt]]);   // the gusset, in (Y, Z); its foot 0.1 under the base, so below_seat trims it and no edge lies on that plane
}
// The mound joins the three walls for strength (owner, 2026-12-02): the front jaw and deck inside the chute, the screw wall, the
// gusset. It sits straight on them, its ceiling over the slot flush with the datum (the forward wall's top, the lip's top edge), and
// its top is one smooth hump: full height over the slot, easing to the deck past X 0, onto the gusset's outer face, and down onto
// the screw wall behind the lip's line; its edge at the chute face rounded. Drawn as a height field, the same mesh every run.
mound_top = deck_top + mound_t;
function ease(t) = let (u = min(1, max(0, t))) 0.5 - 0.5 * cos(180 * u);   // 0 to 1, flat at both ends
module mound() let (x1 = -front_wall_gap, x2 = x1 - gusset_run + 0.01, xe = mound_run, yi = back_y + jaw_t, yb = yi - mound_back, ye = $deck_y1 - 0.02,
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
        translate([x1, yi, zb - 1]) cube([-x1, $deck_y1 + 1 - yi, deck_top - zb + 1]);   // the slot under it, up to the datum
    }
// The spring cartridge (owner, 2026-12-01: the spring and tube holder a separate part, printed in its own orientation). The
// spring, its ears and the tube where they were on the one-piece part (tag k2-nozzle-wiper-one-piece), on a plate against the
// front jaw's chute face. It wraps the jaw (owner, 2026-12-03: "the spring go around that piece, as if it is the big, wide
// dovetail"): an arm at each end slides down a dovetail notch in the jaw's end, a web across the jaw's face ties the arms its whole
// height, and the cartridge's rim lands on a seat across the jaw's foot, so the nozzle's push down on the tube lands on the seat and
// the wipe's pull off the face on the dovetails. No screw, no pins: friction holds it down. 0.2 off the jaw on every face. The arms lie inside the jaw's 20, flush with its ends: the forward wall stands 0.2 off the X 0 end.
face_y = jaw_front;   // construction Y of the front jaw's chute face: 3.9
plate_t = 2.5;        // across, from the chute face. Pencil
plate_z = [box_z0, -12.0];   // construction Z: the jaw's foot up into the spring's root bar (-13.6 to -12.0); the front wall stands on the seat. Pencil
dt_face = 1.4;        // the dovetail is the wall's whole end edge (owner, 2026-12-03: "let the bevel be the whole thing, the whole
dt_root = 2.9;        // edge"): the end set in least, dt_face, at the face the cartridge sits on and most, dt_root, at the far face,
                      // so the wall is widest where the arm passes it: the arm necks to 1.2 there and widens behind, and cannot pull
                      // off the face. 0.7 of front jaw beside the tap pills at the slot face
dt_clear = 0.2;       // slip, on every face of the notch. Pencil: generous, printed faces run fat
web_gap = 0.8;        // the web across the jaw face between the arms, its face this clear of the W. Pencil
web_t = 6.32 - web_gap - face_y;   // 1.62: the W comes no closer than 0.2 + 6.32 (off the face by dt_clear, like all the cartridge)
seat_top = box_z0 + seat_h;
head_z = seat_top + rail_h;   // the head rests on the brush rail's top, which runs the screw wall's whole length, under the cradle too
cradle_top = head_z + head_slot[1] + lip_t;
module seat() translate([0, 0, box_z0]) cube([ref_len, face_y + dt_clear + plate_t, seat_h]);
function dt_notch(x0, s) = [for (p = [[-dt_clear, face_y + 1], [dt_face + (dt_face - dt_root) / face_y, face_y + 1], [dt_root, -0.01], [-dt_clear, -0.01]]) [x0 + s * p[0], p[1]]];   // the front jaw's whole 3.9, chute face to slot
module dt_notches() for (e = [[0, 1], [ref_len, -1]]) translate([0, 0, seat_top]) linear_extrude(30) polygon(dt_notch(e[0], e[1]));   // up through the mound: the arms come down from above
module dt_arm2d() intersection() {
    for (e = [[0, 1], [ref_len, -1]]) offset(delta = -dt_clear) polygon(dt_notch(e[0], e[1]));
    translate([0, -10]) square([ref_len, face_y + 10 + 0.3]);   // 0.3 into the plate, so no face lies near another
}
module dt_arms() translate([0, 0, seat_top]) linear_extrude(deck_top - seat_top) dt_arm2d();   // the jaw's whole height, from the seat to the deck's top
module cartridge() difference() {
    union() {
        translate([0, dt_clear, 0]) {   // all of it off the jaw's face by the slip
            intersection() {   // the spring as on the one-piece part, cut at the chute face
                difference() { installed() lift() intersection() { spring(); translate([-1, -50, ref_front + jaw_front - 0.1]) cube([ref_len + 2, 100, 50]); } translate([-1, face_y - 0.1, deck_top]) cube([ref_len + 2, trim_to - face_y + 0.1, 10]); ear_cap(); }   // the deck's trim, on this side of the face only
                translate([-1, face_y, -50]) cube([ref_len + 2, 50, 100]);
            }
            installed() lift() ears();
            translate([0, face_y, seat_top]) cube([ref_len, plate_t, plate_z[1] - seat_top]);   // the front wall, from the seat up to the spring's root
            translate([0, face_y, plate_z[1] - 0.01]) cube([ref_len, web_t, deck_top - plate_z[1] + 0.01]);   // the web: ties the arms the jaw's whole height
        }
        dt_arms();
    }
    translate([-1, -50, seat_top - 50]) cube([ref_len + 2, 100, 50]);   // the spring's root bar dips 0.1 under the seat's top
}
module below_seat() translate([-50, -80, box_z0 - 50]) cube([100, 160, 50]);   // the jaws' bottoms flush with the cradle's: the published front jaw's foot, 1 low, is cut here
module ear_cap() translate([-1, trim_to, ear_top]) cube([ref_len + 2, 50, 20]);
// The lean tube sits over the front jaw (README Spec): the deck and the jaw's top give way to the tube and its ears,
// down tube_travel from the lowest setting, notch_clear clear. Over the tube's run a channel round the tube; at
// each end a deeper one round the ear disc and its arm out to the S. Pencil, all of it.
notch_clear = 0.3;
module tube_notch() if (spring_style == "lean") let (z = tube_c[1], ys = [lean_tube_y]) {
    along_x(-0.01, ref_len + 0.01) hull() for (y = ys, dz = [0, -tube_travel]) translate([y, z + dz]) circle(r = tube_d / 2 + notch_clear, $fn = 48);
    for (x = [[-0.01, ear_t + notch_clear], [ref_len - ear_t - notch_clear, ref_len + 0.01]]) along_x(x[0], x[1]) hull() for (y = ys, dz = [0, -tube_travel]) {
        translate([y, z + dz]) circle(r = ear_r + notch_clear, $fn = 48);
        translate([y, z + dz - ear_r - notch_clear]) square([face_y + 1 - y, 2 * (ear_r + notch_clear)]);
        translate([-0.01, z - tube_travel - 2.1]) square([1, 2.1 + tube_travel]);   // open to the slot face down to Z -1.6: no sliver of jaw under a line left beside the disc's sweep
    }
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
ear_axis = [recess[1] - lift_in - ref_front + dt_clear, recess[0] + rise - ref_top];   // construction (Y, Z) of the ears' M2 axis
ear_fin_h = (ref_len - ear_t + 0.02) - (ear_t - 0.02) - 2 * fin_gap;   // between the ears, less a gap at each end
ear_fin_c = -ear_fin_r + ear_fin_t / 2;   // the stub's mid-thickness, local
module ear_fin() translate([ear_t - 0.02 + fin_gap, ear_axis[0], ear_axis[1]]) rotate([0, 90, 0]) {   // local -u is installed +Z
    hull() {
        linear_extrude(ear_fin_h - fin_top[1]) translate([ear_fin_c - ear_fin_t / 2, -ear_fin_len / 2]) square([ear_fin_t, ear_fin_len]);
        linear_extrude(ear_fin_h) translate([ear_fin_c - fin_top[0] / 2, -ear_fin_len / 2]) square([fin_top[0], ear_fin_len]);
    }
    translate([0, 0, ear_fin_h - 0.01]) linear_extrude(fin_gap + 0.01) for (v = ear_fin_ribs) translate([ear_fin_c - fin_top[0] / 2, v - fin_rib / 2]) square([fin_top[0], fin_rib]);   // top on the ear's underside
}
// The arm fins, as installed (the cartridge's frame). On its end the X 20 arm's slanted face, the face the dovetail bears on, is
// its underside, lowest at the free tip: it starts in mid-air (the first print, 2026-12-03: malformed, it would not hold). Three
// fins across the arm, each standing a gap over the X 0 arm, its top a gap under the slanted face, touching it at three ribs; the face
// bridges 6 between them. Each fin 0.6 in from the arm's ends, its far end 0.35 off the web.
dt_k = (dt_root - dt_face) / face_y;                       // the slant: across X per Y
function arm_face(y) = dt_root - dt_k * y - dt_clear * sqrt(1 + dt_k * dt_k);   // the X 0 arm's slanted face, X at Y
arm_fin_y = [dt_clear + 0.3, face_y + dt_clear - 0.35];    // the fins' run across the arm, Y
arm_fin_z = [seat_top + 0.6, (seat_top + deck_top - fin_t) / 2, deck_top - 0.6 - fin_t];   // each fin's low face, construction Z
arm_fin_ribs = [0.9, 2.1, 3.3];                            // along each fin's top, Y
function arm_fin2d(top_less) = [for (y = arm_fin_y) [arm_face(y) + fin_gap, y], for (y = [arm_fin_y[1], arm_fin_y[0]]) [ref_len - arm_face(y) - fin_gap - top_less, y]];
module arm_fins() for (z = arm_fin_z) translate([0, 0, z]) {
    hull() {
        linear_extrude(fin_t) polygon(arm_fin2d(fin_top[1]));
        translate([0, 0, (fin_t - fin_top[0]) / 2]) linear_extrude(fin_top[0]) polygon(arm_fin2d(0));
    }
    translate([0, 0, (fin_t - fin_top[0]) / 2]) linear_extrude(fin_top[0]) for (y = arm_fin_ribs) let (a = y - fin_rib / 2, b = y + fin_rib / 2)
        polygon([[ref_len - arm_face(a) - fin_gap - 0.01, a], [ref_len - arm_face(a) + 0.02, a], [ref_len - arm_face(b) + 0.02, b], [ref_len - arm_face(b) - fin_gap - 0.01, b]]);
}
// The spring cartridge's brim, in the print frame (bed X Y): one layer, 0.1 off the foot, only outside the foot's hull, so none
// runs into the W's slots or the ear's neck (owner, 2026-12-03: brim inside the curves "makes a mess in the tight space").
brim_w = 5;
brim_gap = 0.1;
brim_h = 0.2;   // one layer
module spring_foot() projection(cut = true) translate([0, 0, -0.1]) rotate([0, -90, 0]) cartridge();
module spring_brim() linear_extrude(brim_h) difference() { offset(r = brim_w) spring_foot(); offset(delta = brim_gap) spring_foot(); hull() spring_foot(); }
// A round on an outside edge: the edge at p, the solid lying toward (sa, sb) in the plane across the edge.
module mask2(r, sa, sb) scale([sa, sb]) difference() { translate([-0.01, -0.01]) square(r + 0.01); translate([r, r]) circle(r, $fn = 32); }
module round_y(x, z, y0, y1, sx, sz, r = edge_r) translate([x, y0, z]) rotate([-90, 0, 0]) linear_extrude(y1 - y0) mask2(r, sx, -sz);
module round_z(x, y, z0, z1, sx, sy, r = edge_r) translate([x, y, z0]) linear_extrude(z1 - z0) mask2(r, sx, sy);
module round_x(y, z, x0, x1, sy, sz, r = edge_r) translate([x0, y, z]) rotate([90, 0, 90]) linear_extrude(x1 - x0) mask2(r, sy, sz);
module edge_rounds() {
    round_x(back_y, deck_top, xf - 1, ref_len + 1, 1, -1);           // the deck's long top edges, the nozzle's way across
    round_x($deck_y1, deck_top, xf - 1, ref_len + 1, -1, -1);
    round_y(ref_len, deck_top, back_y - 1, $deck_y1 + 1, -1, -1);     // its top edge at the X 20 end
}
module wiper(joint = spring_joint) let ($jf = joint == "cleat" ? c_face : jaw_front, $deck_y1 = $jf + 0.01) union() {   // "rail": a 45° rail along the front jaw's chute face for the flat spring; "dovetail": the W cartridge's end notches and seat
    difference() { union() { intersection() { installed() core(); translate([-1, -50, -50]) cube([ref_len + 2, 50 + $jf, 100]); } back_jaw(); deck(); front_end(); bt_shelves(); if (joint == "cleat") along_x(0, ref_len) { c_shelf2d(); c_cleat2d(); } else if (joint != "rail") seat(); else { translate([-0.01, 0, box_z0]) cube([ref_len + 0.02, rail_seat_y, seat_h]); along_x(0, ref_len) rail2d(); } } above_deck(); ear_cap(); tube_notch(); keeper_pocket(); installed() screw_slots(); ticks(); if (joint == "dovetail") dt_notches(); if (brush_notches) dt_back_notches(); below_seat(); edge_rounds(); }
    if (with_mound) difference() { mound(); tube_notch(); if (joint == "dovetail") dt_notches(); if (brush_notches) dt_back_notches(); }     // after the deck's trim: it stands over the deck; the arm's notch through it
}

// Stand-ins, as installed: the PTFE tube between its ears, and the brush (parts.md) in its channel, bristles up.
module tube_standin(ty = lean_tube_y) if (spring_style == "lean") translate([ear_t, ty, tube_c[1]]) rotate([0, 90, 0]) cylinder(d = tube_d, h = ref_len - 2 * ear_t, $fn = 96);
    else if (spring_style == "up") translate([ear_t, blk[1] - up_ear_w / 2, tube_c[1]]) rotate([0, 90, 0]) cylinder(d = tube_d, h = ref_len - 2 * ear_t, $fn = 96);
    else translate([0, dt_clear, 0]) installed() lift() translate([ear_t, ref_tube[0], ref_tube[1]]) rotate([0, 90, 0]) cylinder(d = tube_d, h = ref_len - 2 * ear_t);
module brush_standin(l = brush_head[0]) {   // on its back, its length along X from the origin, centred on Y
    color("#33373d") translate([0, -brush_head[1] / 2, 0]) cube([l, brush_head[1], brush_head[2]]);
    color("#c9a227") translate([max(0, (l - bristles[0]) / 2), -bristles[1] / 2, brush_head[2]]) cube([min(l, bristles[0]), bristles[1], bristles[2]]);
}
module brush_seated() translate([ref_len / 2, back_y + keeper_inset - 0.25, head_z]) rotate([0, 0, -90]) brush_standin();

// The chute where the part sits, as installed, from what is known: the lip the jaws pinch, its outer face against the back jaw;
// the cut-out in it, whose floor is construction Z 0; the forward wall at the part's front end, standing to the main edge; the lip past the
// step at the far end; the two inserts. The part lies midway along the cut-out. A stand-in for seating, never a printed part.
recess_x0 = (ref_len - recess_len) / 2;   // the post's cut-out side: the datum's place along the chute wall
lip_y0 = back_y + jaw_t;                  // the chute wall's outer face, clamped to the outer plate
// The datum in the construction frame, and the one turn into the datum frame: a quarter turn about Z, never a mirror.
datum_c = [recess_x0, lip_y0, recess_depth];
module to_datum() rotate([0, 0, 90]) translate(-datum_c) children();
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

gauge_h = 6;   // the old comparison gauge's height (dovetail_compare)
// The spring's test print: the whole spring cartridge as it prints, its ear fin, and the mount between the jaw's ends, which hooks
// over the chute wall, to slide it onto. part-gauge-spring.scad.
module spring_gauge() {
    translate([0, 0, -box_z0]) intersection() { wiper("dovetail"); translate([0, back_y - 1, box_z0 - 1]) cube([ref_len, 20, 30]); }   // the mount between the jaw's ends: both jaws, the slot over the wall, the deck, the seat
    translate([50, -30, 0]) rotate([0, -90, 0]) { cartridge(); ear_fin(); }
}
// Print pose: the mount and the brush cartridge as installed, feet on the bed; the flat spring on its back behind them.
module spring_a_print() if (spring_joint == "cleat") translate([45, 25, -c_bot]) spring_c(); else if (spring_style == "jaw") translate([45, 25, -blk[0]]) rotate([90, 0, 0]) spring_a(); else translate([45, 25, 0]) { spring_out_print(spring_style); if (with_supports) spring_lip_fin(); }   // a turn: its back (construction Y blk[0]) on the bed
module spring_out_print(style, ty = lean_tube_y) translate([0, 0, blk[1]]) rotate([-90, 0, 0]) spring_a(style, ty);   // a turn: the S's far face (construction Y blk[1]) on the bed
// Installed outputs in the datum frame; print poses in their own.
if (part == "assembly") to_datum() { color("#b9a8e0") wiper(); color("#e0a050") spring_piece(); color("#7ec8a0") brush_cartridge(); color("#f2f2f2") tube_standin(); brush_seated(); if (with_chute) chute_standin(); }
else if (part == "chute") to_datum() chute_standin();
else if (part == "wiper") to_datum() wiper();
else if (part == "cartridge") to_datum() spring_piece();
else if (part == "brush_cartridge") to_datum() brush_cartridge();
else if (part == "dovetail_gauge") dovetail_gauge();
else if (part == "tube") to_datum() tube_standin();
else if (part == "brush") translate([brush_dx, 0, 0]) to_datum() brush_seated();
else if (part == "print") {
    translate([0, 0, -box_z0]) { wiper(); translate([0, -12, 0]) { brush_cartridge(); if (with_supports) brush_fin(); } }   // 12 toward you: clear of the end rails' shelves
    spring_a_print();
}
// the cartridge on its end, the X 0 end on the bed: the spring's whole section in every layer
// Dovetail comparison gauge: one socket wall and one key band per variant, the profile flat on the bed. [label, set-in at the
// face, set-in at the far face, fillet in the band's neck corners, taper along the slide in degrees]. Pencil, all of it.
dtc = [["21", 1.4, 2.9, 0, 0], ["30", 1.55, 1.55 + face_y * tan(30), 0.4, 0], ["30t", 1.55, 1.55 + face_y * tan(30), 0.4, 1.5], ["45", 1.55, 1.55 + face_y, 0.4, 0]];
function dtc_notch(x0, s, f, r) = [for (p = [[-dt_clear, face_y + 1], [f + (f - r) / face_y, face_y + 1], [r, -0.01], [-dt_clear, -0.01]]) [x0 + s * p[0], p[1]]];
function dtc_len(v) = 2 * v[2] + 5;   // 5 of wall left at the far face between the notches
module dtc_scaled(L, h, t) let (sc = (L - 2 * h * tan(t)) / L) translate([L / 2, 0, 0]) linear_extrude(h, scale = [sc, 1]) translate([-L / 2, 0]) children();   // narrower at the top: seats tight at the bottom
module dtc_socket(v) let (L = dtc_len(v), fr = max(v[3], 0.01)) {
    cube([L, face_y + dt_clear + web_t, seat_h]);
    translate([0, 0, seat_h - 0.01]) dtc_scaled(L, gauge_h + 0.01, v[4]) offset(r = fr) offset(r = -fr) difference() { square([L, face_y]); for (e = [[0, 1], [L, -1]]) polygon(dtc_notch(e[0], e[1], v[1], v[2])); }
}
module dtc_key(v) let (L = dtc_len(v), fr = max(v[3], 0.01)) dtc_scaled(L, gauge_h, v[4]) offset(r = -fr) offset(r = fr) {
    for (e = [[0, 1], [L, -1]]) intersection() { offset(delta = -dt_clear) polygon(dtc_notch(e[0], e[1], v[1], v[2])); translate([0, -10]) square([L, face_y + 10 + 0.3]); }
    translate([0, face_y + dt_clear]) square([L, web_t]);
}
// A pull tab on each socket and each key, straight out along the pull: hold it in the fingers or a vise, or hang a weight from its
// hole, and pull the key off the wall's face. Rounded ends, a 5 hole for a string or hook 4 from the end.
tab_len = 20; tab_w = 8; tab_t = 3; tab_hole = 5;
module pull_tab(L, y0, dir) translate([L / 2, y0, 0]) linear_extrude(tab_t) difference() {
    hull() { translate([-tab_w / 2, dir > 0 ? -0.01 : -1]) square([tab_w, 1.01]); translate([0, dir * (tab_len - tab_w / 2)]) circle(d = tab_w, $fn = 48); }
    translate([0, dir * (tab_len - tab_w / 2)]) circle(d = tab_hole, $fn = 48);
}
module dovetail_compare() for (i = [0 : len(dtc) - 1]) let (x = i * 22, L = dtc_len(dtc[i]), yb = face_y + dt_clear + web_t) {
    translate([x, 0, 0]) difference() { union() { dtc_socket(dtc[i]); pull_tab(L, 0.01, -1); } for (k = [0 : i]) translate([1 + k * 1.2, yb - 0.4, seat_h - 0.4]) cube([0.6, 0.41, 0.41]); }   // i + 1 grooves: A to D
    translate([x, 12, 0]) { dtc_key(dtc[i]); pull_tab(L, yb - 0.01, 1); }
}

// Spring test, 2026-12-03 (owner): two spring cartridges on one rail. The tube's crown stays clear of spring and holder.
// The rail: a ridge on the seat's top, the full 20 along the lip, leaning 45° toward the jaw; the cartridge slides on along X, its
// lip caught under the lean, its back against the jaw's face. Profile (Y, Z). Undercut on one side only, so it prints bare three
// ways: feet down on the mount, A flat on its back, B on its end. A dovetail undercut both ways starts a lip in mid-air on one part
// or the other (Orca, 2026-12-03).
rail_w = 3.0;        // across, level (owner, 2026-12-04: thicker; was 2.4). Pencil
rail_y = 9.8;        // its middle at the seat, construction Y: 2.0 of block left between the jaw-side flank and the block's back (owner, 2026-12-04: the arms wide)
rail_clear = 0.2;    // slip on every face. Pencil
rail_seat_y = 13.7;  // the seat runs out under the whole block
s_bar = 1.4;         // each bar, Z: three lines
s_gap = 1.0;         // between bars: the travel, 1.0 a gap, s_bars in all
s_bars = 4;          // the S's bars, the stiff top one counted (owner, 2026-12-04: the foot 2.5 lower, a little longer; was 3)
blk = [face_y + rail_clear, 13.5, seat_top + rail_clear, -8.4 - (s_bars - 3) * (s_bar + s_gap)];   // the block's top drops a bar and a gap per added bar; the S's top bar stays put   // the cartridges' rail block: Y0, Y1, Z0, Z1
// The end rails: the spring's rail and hook turned to face out from the screw wall, a shelf at its foot beyond each of the cradle's
// walls; the cartridge slides on from the X 21.5 end and carries a hook block over each.
bt_ru = rail_y - face_y;          // the rail's middle out from the wall's face, as on the spring side
bt_reach = rail_seat_y - face_y;  // the shelf out from the face
bt_hook_top = seat_top + 2 * rail_clear + rail_h + 2.0;   // the hook band's top: 2.0 over the groove's roof
bt_plate = 8;         // the cartridge's base plate, out from the shelf's edge, the mount's width. Pencil
bt_segs = [[xf, xg]];   // one rail, the wall's whole length (owner, 2026-12-04: continuous; was one at each end, beyond the cradle's walls)
function bt_uz(pts) = [for (p = pts) [back_y - p[0], p[1]]];   // (out from the face, Z) to (Y, Z)
module bt_rail() let (n = rail_w / 2, z = seat_top) offset(r = 0.3) offset(delta = -0.3)
    polygon(bt_uz([[bt_ru - n, z - 1], [bt_ru + n, z - 1], [bt_ru + n, z], [bt_ru + n - rail_h, z + rail_h], [bt_ru - n - rail_h, z + rail_h], [bt_ru - n, z]]));
module bt_groove() let (a = bt_ru - rail_w / 2 - rail_clear, b = bt_ru + rail_w / 2 + rail_clear) union() { offset(r = rail_clear) bt_rail(); polygon(bt_uz([[a, seat_top - 2], [b, seat_top - 2], [b, seat_top], [a, seat_top]])); }
module bt_pass() union() { offset(delta = rail_clear) polygon(bt_uz([[-1, box_z0 - 1], [bt_reach, box_z0 - 1], [bt_reach, seat_top], [-1, seat_top]])); bt_groove(); }   // the shelf and rail with their slip: cut through the whole cartridge so it slides over both (owner, 2026-12-04: "cut the middle")
module bt_shelves() if (!brush_notches) {   // the shelf the wall's whole length, under the cradle too; the rails only beyond the cradle's walls
    along_x(xf, xg) polygon(bt_uz([[-0.01, box_z0], [bt_reach, box_z0], [bt_reach, seat_top], [-0.01, seat_top]]));
    for (s = bt_segs) along_x(s[0], s[1]) bt_rail();
}
tube_c = [ear_axis[0], ear_axis[1]];   // the tube's axis, construction (Y, Z), where today's cartridge holds it
module along_x(x0, x1) translate([x0, 0, 0]) rotate([90, 0, 90]) linear_extrude(x1 - x0) children();   // (Y, Z) run along X
module rail2d() let (n = rail_w / 2, z = seat_top) offset(r = 0.3) offset(delta = -0.3) polygon([[rail_y - n, z - 1], [rail_y + n, z - 1], [rail_y + n, z], [rail_y + n - rail_h, z + rail_h], [rail_y - n - rail_h, z + rail_h], [rail_y - n, z]]);   // its tips rounded 0.3; its foot buried in the seat
module block2d() difference() { translate([blk[0], blk[2]]) square([blk[1] - blk[0], blk[3] - blk[2]]); union() { offset(r = rail_clear) rail2d(); translate([rail_y - rail_w / 2 - rail_clear, seat_top - 2]) square([rail_w + 2 * rail_clear, 2]); } }   // the groove's corners rounded 0.5, where the arms meet the block; its mouth square
// A: Bambu-style. A flat S in the plane of the tube, printed on its back; both ears stand up from it. Bars along X, joined
// at alternate ends; the top bar is stiff and carries the ears.
s_t = 4.0;           // the S's thickness, Y: its first layers on the bed (owner, 2026-12-04: thicker, it was "very, very springy"; was 3.0). Pencil
// spring_style: "jaw", the S against the jaw's face, ears reaching out to the tube; "lean", the S on the block's far side, a gap
// behind it, ears leaning back in to a tube lean_tube_y out; "up", the S on the far side, the ears in its own slab, the tube over it.
spring_style = "lean";  // [jaw, lean, up] lean: the README Spec's crown (owner, 2026-12-05: "do it"); jaw was the main plate's
function lean_y(x) = lip_y0 - x;   // construction Y of a tube axis at datum X x
lean_tube_y = lean_y(tube_x);   // "lean": the tube's axis, construction Y 5.5 (tube_x): over the front jaw, which is notched for it (tube_notch)
tube_travel = 2.5;   // the notch lets the tube and its ears drop this far below the lowest setting. Pencil, agent's guess
up_ear_w = 4.0;      // "up": the ear's width across, Y, from the S's far face: s_t keeps it in the S's slab, a 0.98 ring round the M2. Pencil
module spring_a(style = spring_style, ty = lean_tube_y) let (out = style != "jaw", y0 = out ? blk[1] - s_t - 0.001 : blk[0] + 0.001, b1 = blk[3] + s_gap, bz = [for (i = [0 : s_bars - 1]) b1 + i * (s_bar + s_gap)], b3 = bz[s_bars - 1], r = ear_r,
        tc = style == "lean" ? [ty, tube_c[1]] : style == "up" ? [blk[1] - up_ear_w / 2, tube_c[1]] : tube_c, ys = tc[0] > y0 + s_t / 2 ? y0 + s_t - 0.01 : y0) {   // 0.001 off the block's faces: no faces coincide
    along_x(0, ref_len) block2d();
    for (i = [0 : s_bars - 1]) translate([0, y0, bz[i]]) cube([ref_len, s_t, i == s_bars - 1 ? 2.0 : s_bar]);   // the bars, the stiff top bar
    translate([0, y0, blk[3] - 0.3]) cube([2, s_t, b1 + s_bar - blk[3] + 0.3]);   // the root link, block to the first bar
    for (i = [1 : s_bars - 1]) translate([(i % 2) * (ref_len - 2), y0, bz[i - 1]]) cube([2, s_t, bz[i] + (i == s_bars - 1 ? 2.0 : s_bar) - bz[i - 1]]);   // the links, at alternate ends
    for (x = [0, ref_len - ear_t]) difference() {   // each ear: its foot in the S's plane, standing up from it round the M2 hole
        union() {
            if (style == "up") intersection() {   // the ear in the S's slab, cut to up_ear_w across
                union() { translate([x, y0, b3]) cube([ear_t, s_t, tc[1] - b3]); along_x(x, x + ear_t) translate(tc) circle(r = r); }
                translate([x - 1, blk[1] - up_ear_w - 0.001, b3 - 1]) cube([ear_t + 2, up_ear_w, 20]);
            } else {
                translate([x, y0, b3]) cube([ear_t, s_t, tc[1] + r - b3]);
                along_x(x, x + ear_t) translate(tc) hull() { circle(r = r); translate([ys - tc[0], -r]) square([0.01, 2 * r]); }
            }
        }
        along_x(x - 1, x + ear_t + 1) translate(tc) circle(d = 2.05, $fn = 48);
    }
}
// C, the spring on a cleat (owner, 2026-12-09: "get rid of the spring we have on main", "a version of the spring that is similar to
// bare, but uses a shelf/lip and cleat to hold it"). The bare's S (part-bare.scad s_spring) stacked on a back plate under the
// tube; the plate hangs on a 45° French cleat along the front jaw's chute face, the bare brush holder's joint (cleat_*), and stands
// on a shelf across the jaw's foot. It slides on along X. The jaw stays notched for the tube and its ear discs (tube_notch), so
// the ears stay whole: trimmed flat at the plate they would keep 0.4 of ring round the M2. All pencil.
spring_joint = "cleat";   // [cleat, rail] cleat: C on the shelf and cleat; rail: the flat spring (spring_a) on the 45° rail
c_slip = 0.2;             // every face of the cleat's pocket, and the plate over the shelf (part-bare.scad cleat_slip)
c_d = 2.0;                // the cleat's bevel out from the jaw's face (cleat_d)
c_foot = 0.5;             // its flat on the face at the underside's root (cleat_foot)
c_s_gap = 1.5;           // the S's bars clear of the jaw's face, so it flexes free (owner, 2026-12-09: "there should ideally be clearance between the spring and the plate"), as the bare's 1.5
c_sd = 4.0;               // the S across, the bare's s_depth
c_y0 = c_face + c_slip;   // the foot's back, construction Y: datum X -6.2
c_sy0 = c_face + c_s_gap; // the S's back: datum X -7.5; the S centred under the tube (Y 5.5), as the bare's
c_y1 = c_sy0 + c_sd;      // the foot's front and the shelf's edge, flush with the S's front face: datum X -11.5 (owner, 2026-12-09: "thicken the base of the spring and the lip/seat so that they match the current edge of the spring"); the foot 5.3 across, was 4.0 with the S 1.3 past it
c_shelf_t = 2.0;          // the shelf at its outer edge, its underside 45° back to the jaw
c_st = 1.8;               // the S's limbs (part-bare.scad s_t)
c_gap = 2.5;              // between limbs: the tube's travel down (s_gap)
c_tc = [lean_tube_y, tube_c[1]];    // the tube's axis, construction (Y, Z): the Spec's, datum X -9.5
c_bar1 = c_tc[1] - ear_r;           // the tube bar's top, the ears' foot
c_bar2 = c_bar1 - c_st - c_gap;     // the middle bar's top
c_base = c_bar2 - c_st - c_gap;     // the plate's top: the S's foot
c_bot = seat_top + c_slip;          // the plate's underside, over the shelf
c_top = c_base - 1.5;               // the cleat's outer top edge: the plate's neck over it 1.5
c_root = c_top - 4.05;              // the underside's root on the face, as the bare's strip (4.05 tall)
c_pts = [[c_face, c_root], [c_face + c_foot, c_root], [c_face + c_d, c_root + c_d - c_foot], [c_face + c_d, c_top], [c_face, c_top - c_d]];
module c_cleat2d() polygon(c_pts);   // on the jaw's face, none of it inside the jaw
module c_shelf2d() let (xe = c_y1, zs = seat_top) polygon([[0, box_z0], [max(c_face, xe - (zs - c_shelf_t - box_z0)), box_z0], [xe, zs - c_shelf_t], [xe, zs], [0, zs]]);   // under the jaw too, from the slot's face: one flat foot
module spring_c() let (y0 = c_sy0, d = c_sd, l = ref_len) difference() {
    union() {
        translate([0, c_y0, c_bot]) cube([l, c_y1 - c_y0, c_base - c_bot]);                       // the plate
        translate([0, y0, c_bar1 - c_st]) cube([l, d, c_st]);                                      // tube bar
        translate([l - c_st, y0, c_bar2 - c_st]) cube([c_st, d, c_bar1 - c_bar2 + c_st - 0.3]);    // turn, the X 20 end, 0.3 into each bar it joins
        translate([0, y0, c_bar2 - c_st]) cube([l, d, c_st]);                                      // middle bar
        translate([0, y0, c_base - 0.3]) cube([c_st, d, c_bar2 - c_base]);                         // turn, the X 0 end
        for (x = [0, l - ear_t]) difference() {                                                    // each ear a whole disc round the M2, on the tube bar
            hull() { along_x(x, x + ear_t) translate(c_tc) circle(r = ear_r); translate([x, y0, c_bar1 - 0.01]) cube([ear_t, d, 0.01]); }
            along_x(x - 1, x + ear_t + 1) translate(c_tc) circle(d = 2.05, $fn = 48);
        }
    }
    along_x(-1, l + 1) offset(delta = c_slip) c_cleat2d();   // the pocket round the cleat, through: it slides on along X
}
module spring_piece() if (spring_joint == "cleat") spring_c(); else spring_a();
// The breakaway fins (print stage, rung 3). Each cartridge hooks under its rail's 45° lean by a lip, and in print each lip starts
// in mid-air: Orca's "floating regions". One fin under each, a gap clear, touching the lip only at small ribs that fill the gap.
// The brush cartridge's lip, as installed: the strip between its face on the screw wall and the groove, its underside the band's,
// rail_clear over the shelf, 2.7 up on the bed. One fin under the strip's middle, the hook band's length less 0.6 at each end.
brush_lip_u = [dt_clear, bt_ru - rail_w / 2 - rail_clear * sqrt(2) - rail_clear];   // the strip, out from the wall's face, at its underside
brush_fin_ribs = [for (i = [0 : 6]) xf + 0.85 + i * (xg - xf - 1.7) / 6];   // every 4.3, the end ones 0.85 in
module brush_fin() let (yc = back_y - (brush_lip_u[0] + brush_lip_u[1]) / 2, zu = seat_top + rail_clear, zt = zu - fin_gap) {
    along_x(xf + 0.6, xg - 0.6) hull() {
        translate([yc - fin_t / 2, box_z0]) square([fin_t, zt - fin_top[1] - box_z0]);
        translate([yc - fin_top[0] / 2, box_z0]) square([fin_top[0], zt - box_z0]);
    }
    for (x = brush_fin_ribs) translate([x - fin_rib / 2, yc - fin_top[0] / 2, zt - 0.01]) cube([fin_rib, fin_top[0], fin_gap + 0.02]);
}
// The spring's lip, in its print frame (spring_out_print: print Y = construction Z, print Z = blk[1] - construction Y): the block's
// groove opens on its foot face (print Y blk[2]), and the lip under the rail's lean is a 45° wedge that starts at that face from
// an edge, its tip at print Z 5.7. A fin stands on the bed fin_side outside the face, leans in at 45° over the groove's mouth to a
// flat top a gap under the tip, and ribs fill the gap onto the wedge's first 0.5. A foot on its outer side; the block is the other.
lip_tip = [blk[2], blk[1] - (rail_y - rail_w / 2 + seat_top - rail_clear * sqrt(2) - blk[2])];   // print (Y, Z) of the wedge's starting edge
lip_reach = 0.7;     // the fin's top past the face, under the wedge
spring_fin_ribs = [0.85, 5.4, 10, 14.6, 19.15];   // along X, the end ones 0.85 in from the lip's free ends
module spring_lip_fin() let (f1 = lip_tip[0] - fin_side, f0 = f1 - fin_t, r = lip_tip[0] + lip_reach, zt = lip_tip[1] - fin_gap, zc = zt - (r - f1), foot = 1.6) {
    translate([0.6, 0, 0]) rotate([90, 0, 90]) linear_extrude(ref_len - 1.2) {
        polygon([[f0, 0], [f1, 0], [f1, zc], [r, zt], [r - fin_t, zt], [f0, zc]]);
        translate([f0 - foot, 0]) square([foot + 0.01, 0.6]);
    }
    for (x = spring_fin_ribs) translate([x - fin_rib / 2, 0, 0]) rotate([90, 0, 90]) linear_extrude(fin_rib) let (a = lip_tip[0] + 0.01, b = lip_tip[0] + 0.5)
        polygon([[a, zt - 0.01], [b, zt - 0.01], [b, lip_tip[1] + (b - lip_tip[0]) + 0.01], [a, lip_tip[1] + (a - lip_tip[0]) + 0.01]]);
}
// B: the early curve, on its end. One leaf, two lines, one bend; the tube in a trough the whole length, below its middle, and
// a clip at each end. The wrap runs from trough_wrap at the middle to clip_wrap at the clips on a parabola: its slope climbs
// from flat to 45° where it meets each clip (owner), the steepest that prints bare on its end.
leaf_t = 0.9;
leaf_r = 6;
trough_t = 1.0;
trough_r = 2.05;     // round the 4.0 tube. Pencil
trough_wrap = 60;    // degrees each side of the bottom, at the middle
clip_wrap = 115;     // at the clips: the mouth 3.72 across for a 4.0 tube. Pencil
clip_len = 3.0;
ring_wall = 1.0;     // the bed end's ring closed this thick: the tube, 19 long, butts on it
r_mid = trough_r + trough_t / 2;
ramp = 2 * r_mid * (clip_wrap - trough_wrap) * PI / 180;   // the parabola's run along X: arc = s^2 / (2 ramp) reaches its slope of 1 there
function wrap_at(x) = let (s = max(0, max(clip_len + ramp - x, x - (ref_len - clip_len - ramp)))) min(clip_wrap, trough_wrap + (s * s / (2 * ramp)) / r_mid * 180 / PI);
module trough2d(phi) translate(tube_c) polygon(concat([for (i = [0 : 48]) let (a = -90 - phi + 2 * phi * i / 48) (trough_r + trough_t) * [cos(a), sin(a)]], [for (i = [48 : -1 : 0]) let (a = -90 - phi + 2 * phi * i / 48) trough_r * [cos(a), sin(a)]]));
module spring_b() let (zu = tube_c[1] - trough_r - trough_t + 0.3 - leaf_t / 2, zl = zu - 2 * leaf_r, yb = tube_c[0] + 1, n = ceil(ramp / 0.2)) {
    along_x(0, ref_len) {
        block2d();
        translate([blk[1] - 0.01, zl - leaf_t / 2]) square([yb - blk[1] + 0.01, leaf_t]);   // out from the block
        polygon([[blk[1] - 0.01, zl - leaf_t / 2 - 0.6], [blk[1] + 0.6, zl - leaf_t / 2], [blk[1] + 0.6, zl + leaf_t / 2], [blk[1] - 0.01, zl + leaf_t / 2 + 0.6]]);   // root, eased both sides, inside the block
        translate([yb, zu - leaf_r]) intersection() { difference() { circle(r = leaf_r + leaf_t / 2); circle(r = leaf_r - leaf_t / 2); } translate([-0.01, -leaf_r - leaf_t]) square(2 * (leaf_r + leaf_t)); }   // the bend
        translate([tube_c[0] - 1.5, zu - leaf_t / 2]) square([yb - tube_c[0] + 1.5 + 0.01, leaf_t]);   // back under the trough
    }
    difference() {   // one ring at the clips' wrap, the lips cut back to the wrap at each X: one body, the same mesh every run
        along_x(0, ref_len) trough2d(clip_wrap);
        along_x(clip_len + ramp, ref_len - clip_len - ramp) wedge2d(trough_wrap);
        for (i = [0 : n - 1], e = [[clip_len, 1], [ref_len - clip_len, -1]]) let (x = e[0] + e[1] * (i + 0.5) * ramp / n)
            along_x(x - ramp / n / 2 - 0.005, x + ramp / n / 2 + 0.005) wedge2d(wrap_at(x));   // the ramps, in steps a layer or so long
    }
    along_x(0, clip_len) translate(tube_c) difference() { circle(r = trough_r + trough_t); circle(r = trough_r); }   // the bed end a full ring, so that end cannot pop out (owner)
    along_x(0, ring_wall) translate(tube_c) difference() { circle(r = trough_r + trough_t); circle(d = 2.05, $fn = 48); }   // its end wall: an M2 into the tube's bore, optional
}
module wedge2d(phi) translate(tube_c) polygon(concat([[0, 0]], [for (i = [0 : 48]) let (a = -90 + phi + (360 - 2 * phi) * i / 48) (trough_r + trough_t + 1) * [cos(a), sin(a)]]));   // all above the wrap
// The rail's test: the mount between the jaw's ends with the rail, and both cartridges as they print. part-gauge-springs.scad.
module springs_gauge() {
    translate([0, 0, -box_z0]) intersection() { wiper("rail"); translate([0.001, back_y - 1, box_z0 - 1]) cube([ref_len - 0.002, 20, 30]); }   // cut just inside the ends: no faces coincide
    translate([30, 25, -blk[0]]) rotate([90, 0, 0]) spring_a();
    translate([62, -20, 0]) { rotate([0, -90, 0]) spring_b(); spring_b_brim(); }
}
module spring_b_foot() projection(cut = true) translate([0, 0, -0.1]) rotate([0, -90, 0]) spring_b();
module spring_b_brim() linear_extrude(brim_h) difference() { offset(r = brim_w) spring_b_foot(); offset(delta = brim_gap) spring_b_foot(); hull() spring_b_foot(); }   // one layer, outside the foot's hull only, as the last spring's
// The rail gauge: a short slice of the mount's 45° rail (screw wall, shelf, rail) and a short slice of the brush cartridge's hook
// (band, lip, base plate), each the model's own section at X rg_at, where both are nothing else. part-gauge-dovetail.scad.
rg_len = 12;         // each slice, along the slide. Pencil
rg_at = -1;          // in the forward wall's slot: the mount is wall, shelf and rail there, the cartridge hook band and base plate
rg_top = bt_hook_top + 2;   // the wall slice's top, 2 over the hook band's
rg_dx = [14, 34];    // on the plate: the tilted hook and the tilted rail, beside the upright rail
module x_section(x) projection(cut = true) translate([0, 0, -x]) rotate([-90, 0, 0]) rotate([0, 0, -90]) children();   // a part's (Y, Z) at X = x; along_x() puts it back
module rg_rail() along_x(0, rg_len) intersection() { x_section(rg_at) wiper(); translate([back_y - bt_reach - 1, box_z0 - 1]) square([bt_reach + 1 + jaw_t, rg_top - box_z0 + 1]); }
module rg_hook() along_x(0, rg_len) x_section(rg_at) brush_cartridge();
// The tilted print pose: a turn of 45° about Y, the slide's axis rising, the foot's low end edge (X x0, Z box_z0) on the bed.
// Every face of the rail and hook is then at 45° or steeper, and each layer of the lip stands on the one below.
tilt_fin_t = 1.6;    // four lines. Pencil: the 1.0 footless fin of 2026-12-05 left the bed
tilt_brim = [5, 0.4];   // each fin's own modelled brim: this much wider all round, two layers
tilt_rib_w = 0.6;    // a rib, across the fin: its top
function tilt_x(X, Z) = (X - Z) / sqrt(2);            // print x of construction (X, Z), X from the low end
tilt_sink = 0.3;     // the low end edge sunk this far into the bed and cut off there: a 0.6 flat, the least Orca takes as a first layer. Pencil
function tilt_z(X, Z) = (X + Z - box_z0) / sqrt(2) - tilt_sink;   // and its height off the bed
tilt_edge = tilt_x(0, box_z0);                        // the bed edge's print x
module tilted(x0 = 0) intersection() { translate([0, 0, -box_z0 / sqrt(2) - tilt_sink]) rotate([0, -45, 0]) translate([-x0, 0, 0]) children(); translate([-200, -200, 0]) cube(400); }
// A fin along Y under the tilted part (children), its 0.6 top at `top`; ribs at the given Y, each cut 0.03 short of the part so
// fin and part stay two bodies.
module tilt_fin(xc, y0, y1, top, ribs) {
    hull() {
        translate([xc - tilt_fin_t / 2, y0, 0]) cube([tilt_fin_t, y1 - y0, max(0.4, top - 1.0)]);
        translate([xc - fin_top[0] / 2, y0, 0]) cube([fin_top[0], y1 - y0, top]);
    }
    difference() {
        for (y = ribs) translate([xc - tilt_rib_w / 2, y - fin_rib / 2, top - 0.01]) cube([tilt_rib_w, fin_rib, 0.9]);
        translate([0, 0, -0.03]) children();
        translate([0, 0, 0.3]) children();   // nothing of a rib left above the part's skin
    }
}
// The fins' brim: one sheet under them, 0.1 off the part's own foot, so it serves as the part's brim too.
module tilt_sheet(x0, x1, y0, y1) linear_extrude(tilt_brim[1]) difference() {
    offset(r = tilt_brim[0]) translate([x0, y0]) square([x1 - x0, y1 - y0]);
    offset(delta = brim_gap) projection(cut = true) translate([0, 0, -tilt_brim[1] + 0.001]) children();
}
rg_base_fin = 2.6;   // the fin under the foot's 45° underside, out from the bed edge: just past the point under the centre of mass (2.1 at most). Pencil
rg_far_fin = 6.0;    // the tilted rail's second fin: with no lip fin behind its bed edge, the props then span 6.8 under 14.5 (the tip rule's 2.5). Pencil
module tilt_base_fin(s, y0, y1, ribs) tilt_fin(tilt_edge + s, y0, y1, s - fin_top[0] / 2 - tilt_sink - fin_gap, ribs) children();
// The hook's props: a fin under the low end edge of the lip and of the band past the groove, which start in mid-air there, and
// one under the base plate's underside against tipping. yu: print Y of a point u out from the screw wall's face.
rg_lip_x = tilt_x(0, seat_top + rail_clear);
hook_rib_u = [0.7, 2.05, 3.4, 8.1, 9.2];   // three under the lip, two under the band past the groove
plate_rib_u = [11.2, 13.9, 16.6];
module hook_fins(yu, base = true) let (ya = yu(brush_lip_u[0] + 0.3), yb = yu(bt_reach + rail_clear - fin_side), yc = yu(bt_reach + rail_clear + 0.6), yd = yu(bt_reach + bt_plate - 0.6)) {
    tilt_fin(rg_lip_x, min(ya, yb), max(ya, yb), tilt_z(0, seat_top + rail_clear) - fin_gap, [for (u = hook_rib_u) yu(u)]) children();
    if (base) tilt_base_fin(rg_base_fin, min(yc, yd), max(yc, yd), [for (u = plate_rib_u) yu(u)]) children();
}
function gy(u) = back_y - u;   // the gauge's slices lie as installed
module rg_hook_props() {
    hook_fins(function (u) gy(u)) tilted() rg_hook();
    tilt_sheet(rg_lip_x - tilt_fin_t / 2, tilt_edge + rg_base_fin + tilt_fin_t / 2, gy(bt_reach + bt_plate), gy(brush_lip_u[0])) tilted() rg_hook();
}
module rg_rail_props() {
    tilt_base_fin(rg_base_fin, gy(bt_reach - 0.6), gy(-jaw_t + 0.6), [for (u = [-2.6, 0.4, 3.0, 5.8, 8.6]) gy(u)]) tilted() rg_rail();
    tilt_base_fin(rg_far_fin, gy(bt_reach - 0.6), gy(-jaw_t + 0.6), [for (u = [-2.6, 0.4, 3.0, 5.8, 8.6]) gy(u)]) tilted() rg_rail();
    tilt_sheet(tilt_edge - 0.5, tilt_edge + rg_far_fin + tilt_fin_t / 2, gy(bt_reach), gy(-jaw_t)) tilted() rg_rail();
}
// The brush cartridge tilted as the gauge's hook, turned half round about Z first so its X xg end is the low one: the end that
// trails as it slides on. part-brush-tilted.scad. Its hook's low end stands on the gauge's lip fin; the cradle's low long edge,
// which starts in mid-air past the base plate, on a second; a third and a fourth under the cradle's underside, past the point under the centre of mass.
function cy(u) = u - back_y;
bc_low = xg - (slot_x + head_slot[0] + cradle_wall_t);   // the cradle's low side, from the low end
bc_fin_u = [bt_reach + bt_plate + 0.6, chan - 0.6];
bc_tip_fin = 5.6;    // the third fin, out from the bed edge: the centre of mass is about 3.8 out. Pencil
bc_far_fin = 9.6;    // a fourth, further out and taller, so the props span 11.5 under a part 24 tall (the tip rule's 2.5). Pencil
module brush_tilted() tilted() rotate([0, 0, 180]) translate([-xg, 0, 0]) brush_cartridge();
module brush_tilted_props() {
    hook_fins(function (u) cy(u), base = false) brush_tilted();   // no fin under the base plate: the cradle's two stand closer under the centre of mass
    tilt_fin(tilt_x(bc_low, box_z0), cy(bc_fin_u[0]), cy(bc_fin_u[1]), tilt_z(bc_low + edge_r, box_z0 + edge_r) - edge_r - fin_gap,
        [for (i = [0 : 7]) cy(bc_fin_u[0] + 0.5 + i * (bc_fin_u[1] - bc_fin_u[0] - 1) / 7)]) brush_tilted();
    tilt_base_fin(bc_tip_fin, cy(bc_fin_u[0]), cy(bc_fin_u[1]), [for (i = [0 : 4]) cy(bc_fin_u[0] + 0.5 + i * (bc_fin_u[1] - bc_fin_u[0] - 1) / 4)]) brush_tilted();
    tilt_base_fin(bc_far_fin, cy(bc_fin_u[0]), cy(bc_fin_u[1]), [for (i = [0 : 4]) cy(bc_fin_u[0] + 0.5 + i * (bc_fin_u[1] - bc_fin_u[0] - 1) / 4)]) brush_tilted();
    tilt_sheet(rg_lip_x - tilt_fin_t / 2, tilt_edge + bc_far_fin + tilt_fin_t / 2, cy(brush_lip_u[0]), cy(chan)) brush_tilted();
}
module brush_tilted_print(fins = "on") { if (fins != "only") brush_tilted(); if (fins != "off") brush_tilted_props(); }
// The brush cartridge as installed, its foot on the bed, the hook lip over a block: the lip's whole width less fin_side each
// side, a gap under it, a rib across it every 2.9, on a brim of its own. part-brush-upright.scad.
block_u = [brush_lip_u[0] + fin_side, brush_lip_u[1] - fin_side];
block_ribs = [for (i = [0 : 9]) xf + 0.85 + i * (xg - xf - 1.7) / 9];
module brush_upright() translate([0, 0, -box_z0]) brush_cartridge();
module brush_block() let (y0 = back_y - block_u[1], y1 = back_y - block_u[0], top = seat_top + rail_clear - box_z0 - fin_gap) {
    translate([xf + 0.6, y0, 0]) cube([xg - xf - 1.2, y1 - y0, top]);
    difference() { for (x = block_ribs) translate([x - fin_rib / 2, y0, top - 0.01]) cube([fin_rib, y1 - y0, 0.5]); translate([0, 0, -0.03]) brush_upright(); translate([0, 0, 0.3]) brush_upright(); }
    tilt_sheet(xf + 0.6, xg - 0.6, y0, y1) brush_upright();
}
module brush_upright_print(fins = "on") { if (fins != "only") brush_upright(); if (fins != "off") brush_block(); }
// On the plate: the rail slice as the mount prints, feet on the bed; the hook slice tilted; the rail slice tilted.
module dovetail_gauge(fins = "on") {
    if (fins != "only") { translate([0, 0, -box_z0]) rg_rail(); translate([rg_dx[0], 0, 0]) tilted() rg_hook(); translate([rg_dx[1], 0, 0]) tilted() rg_rail(); }
    if (fins != "off") { translate([rg_dx[0], 0, 0]) rg_hook_props(); translate([rg_dx[1], 0, 0]) rg_rail_props(); }
}
