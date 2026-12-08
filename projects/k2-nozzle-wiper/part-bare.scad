// k2-nozzle-wiper, bare mount (temporary study): the two plates either side of the chute wall and the deck, nothing round the front wall.
// Datum frame (README ## Frame): origin the datum, +X outward from the chute, +Y toward the back, Z 0 the main edge.
// parts: bare-mount, brush-holder, s-spring

spring = true;         // a Bambu-style S spring and tube ears under the tube, inside the chute (photos/bambu-spring-tube-*.png), its own piece on a flared-tail dovetail at the inner plate's foot
piece = "both";        // [both, mount, spring, brush, brush_standin] which bodies; both: mount, spring and brush holder
explode = 0;           // the spring piece slid this far along +Y, its way off the dovetail, for the exploded view
with_tube = false;     // the PTFE tube at the Spec, a stand-in for the views
plate_apart = 3;       // in "both", the S this far chute-ward off its seat: it touches the foot as used, and the 3MF keeps it its own object

wall_t = 2.0;          // both plates and the deck (walls 1.5 to 2.0)
chute_wall = 3.6;      // the wall pinched: "a little over 3.5" (owner, 2026-12-01)
slot_w = 4.0;          // the slot over the wall, pen (owner, 2026-12-01): 0.4 slack on the chute side
recess_floor = -3.1;   // the cut-out floor; the deck now stands 1.1 over it
len = 20;              // along the wall, Y 0 to 20, inside the 20.4 recess
plate_bottom = -16;    // 2.0 under the screw pills' lower ends
screws_y = [5.2, 15.2];        // the current mount's screw slots, as built (datum frame)
pill_z = [-12.15, -7.05];      // pill centres: 5.0 of travel
screw_slot_w = 3.8;            // through the outer plate
screw_tap_w = 2.8;             // blind pilot into the inner plate
tap_wall = 0.9;                // left at the inner plate's chute face

x_in = -slot_w;                // the inner plate's wall-side face
deck_top = 0;                  // level with the chute's main edge (owner, 2026-12-07)
deck_r = 2.0;                  // the deck's chute-side top edge rounded (owner, 2026-12-07)

// S spring, pencil: sized off photos/bambu-spring-tube-face.png with its tube taken as our 16 bay
tube_x = -9.5;                 // the tube's axis at the Spec (crown X -9.5, Z 1.7)
tube_d = 4.0;
tube_y = [2.2, 18.2];
tube_z = 1.7 - tube_d / 2;
ear_d = 6.7;                   // full discs round an M2, as the current ears
ear_t = 2.0;
ear_hole = 2.05;
s_t = 1.8;                     // the S's limbs
s_gap = 2.5;                   // between limbs: the tube's travel down
s_depth = tube_d;              // across the chute, under the tube
s_y = [tube_y[0] - ear_t, tube_y[1] + ear_t];
bar1 = tube_z - ear_d / 2;     // top of the tube bar
bar2 = bar1 - s_t - s_gap;     // top of the middle bar
base_top = bar2 - s_t - s_gap; // the S's foot: the hook band's top

// The brush side's 45° rail: the brush cartridge's, as model.scad draws it (rail2d, bt_rail, bt_pass, bt_hook_top), the proven shape,
// never resized (owner, 2026-12-07). u: out from a plate's face. The holder slides on along Y, no end stop; its lip under the
// lean takes the wipe's pull off the face, the plate's face its push toward it, the shelf the nozzle's push down.
rail_w = 3.0;          // model.scad rail_w
rail_h = 2.0;          // model.scad rail_h
rail_clear = 0.2;      // model.scad rail_clear: slip on every face
seat_h = 2.5;          // the shelf, model.scad seat_h
reach = 9.8;           // the shelf out from the face, model.scad bt_reach
ru = 5.9;              // the rail's middle at its foot, out from the face, model.scad bt_ru
band_h = 2 * rail_clear + rail_h + 2.0;   // the hook band: 2.0 over the groove's roof, as model.scad bt_hook_top
x_face = x_in - wall_t;              // the inner plate's chute face, X -6
function ux(pts, face = x_face, s = -1) = [for (p = pts) [face + s * p[0], p[1]]];   // (u, Z) to (X, Z): u out from a plate's face, s the way out in X
module xz(y0, y1) translate([0, y1, 0]) rotate([90, 0, 0]) linear_extrude(y1 - y0) children();   // an (X, Z) profile run along Y, y0 to y1
module rail2d(z, face = x_face, s = -1) let (n = rail_w / 2) offset(r = 0.3) offset(delta = -0.3)
    polygon(ux(face = face, s = s, pts = [[ru - n, z - 1], [ru + n, z - 1], [ru + n, z], [ru + n - rail_h, z + rail_h], [ru - n - rail_h, z + rail_h], [ru - n, z]]));   // leans toward the face; its foot buried in the shelf
module shelf2d(z, face = x_face, s = -1) polygon(ux(face = face, s = s, pts = [[-wall_t, z - seat_h], [reach, z - seat_h], [reach, z], [-wall_t, z]]));   // under the plate too: one foot, no faces shared
module pass2d(z, face = x_face, s = -1) union() {   // the shelf and rail with their slip: the band slides over both
    offset(delta = rail_clear) polygon(ux(face = face, s = s, pts = [[-1, z - seat_h - 1], [reach, z - seat_h - 1], [reach, z], [-1, z]]));
    offset(r = rail_clear) rail2d(z, face, s);
    polygon(ux(face = face, s = s, pts = [[ru - rail_w / 2 - rail_clear, z - 2], [ru + rail_w / 2 + rail_clear, z - 2], [ru + rail_w / 2 + rail_clear, z], [ru - rail_w / 2 - rail_clear, z]]));
}
module band_rect2d(z, face = x_face, s = -1) polygon(ux(face = face, s = s, pts = [[rail_clear, z + rail_clear], [reach, z + rail_clear], [reach, z + band_h], [rail_clear, z + band_h]]));   // the face to the shelf's edge, band_h tall

// The spring side, option A (owner, 2026-12-07: "Let's go with A for now"): the inner plate a backwards L, its foot carried
// chute-ward to the S's back and ending in a flared-tail dovetail into the S's thickened base. The S's back and the foot's end
// face meet in full contact on one plane (the clamp face); the slip is on the flanks and the tip. The S slides on along Y.
s_back = tube_x + s_depth / 2;       // -7.5: the S's back, the foot's end face; nothing of the S stands past it
base_h = 9.31;                       // the S's base and the foot, base_top down
base_bottom = base_top - base_h;     // -21.56
tail_neck = 3.0;                     // at the foot's end face
tail_d = 2.0;                        // into the S's base
tail_a = 30;                         // each flank off X (best-practices.md: machine slides), pencil
tail_slip = 0.2;                     // flanks and tip, pencil
tail_z = (base_top + base_bottom) / 2;                // -16.9
tail_tip = tail_neck + 2 * tail_d * tan(tail_a);     // 5.31
module tail2d(d = tail_d) let (n = tail_neck / 2, t = n + d * tan(tail_a))    // from inside the foot to the tip, wider at the tip
    polygon([[s_back + 1, tail_z - n], [s_back, tail_z - n], [s_back - d, tail_z - t], [s_back - d, tail_z + t], [s_back, tail_z + n], [s_back + 1, tail_z + n]]);

module s_spring() let (x0 = tube_x - s_depth / 2, ly = s_y[1] - s_y[0]) {
    translate([x0, s_y[0], bar1 - s_t]) cube([s_depth, ly, s_t]);                                    // tube bar
    translate([x0, s_y[1] - s_t, bar2 - s_t]) cube([s_depth, s_t, bar1 - bar2 + s_t]);                // turn, back end
    translate([x0, s_y[0], bar2 - s_t]) cube([s_depth, ly, s_t]);                                    // middle bar
    translate([x0, s_y[0], base_top - 0.01]) cube([s_depth, s_t, bar2 - base_top + 0.01]);            // turn, front end
    xz(s_y[0], s_y[1]) difference() {                                                                // the base, its socket round the tail
        translate([x0, base_bottom]) square([s_depth, base_h + 0.01]);
        offset(delta = tail_slip) tail2d();
    }
    for (y = [s_y[0], tube_y[1]]) translate([0, y, 0]) difference() {                                // ears, trimmed flat on the S's back
        hull() {
            translate([tube_x, 0, tube_z]) rotate([-90, 0, 0]) cylinder(d = ear_d, h = ear_t, $fn = 64);
            translate([x0, 0, bar1 - 0.01]) cube([s_depth, ear_t, 0.01]);
        }
        translate([tube_x, -1, tube_z]) rotate([-90, 0, 0]) cylinder(d = ear_hole, h = ear_t + 2, $fn = 32);
        translate([s_back, -1, tube_z - ear_d]) cube([5, ear_t + 2, 2 * ear_d]);
    }
}

// The brush holder (owner, 2026-12-07): the brush head's end against the screw plate's outer face, over the M3 heads flush in
// their countersinks, the bristle tips tips_over_tube over the tube's crown. The cradle is model.scad's (head_slot, lip_*,
// cradle_wall_t): a wall each long side of the head with a lip over its shoulder, open at both ends, friction holding the head.
// Its joint is the spring side's: the same 45° rail, shelf and hook band (rail_*, seat_h, reach, ru, band_h), turned to face out
// from the screw plate's foot, so one rail gauge proves both. It slides on along Y; the rail's top is the head's floor.
brush = true;                  // the shelf and rail at the screw plate's foot, and the holder on it
brush_head = [40, 10.5, 7.0];  // model.scad: along the wipe, across, thick (the thinner reading; 7.4 lifts the tips 0.4)
bristles = [32, 8, 14];        // model.scad
head_slot = [10.7, 7.5];       // model.scad: across, thick (owner, 2026-12-03: 11.0 x 7.8 "too loose"). Pencil
lip_t = 2.0;                   // model.scad
lip_in = 1.35;                 // model.scad: the gap between the lips the bristles' 8.0
lip_chamfer = 0.5;             // model.scad: 45° under each lip, bearing on the head's top long edges
cradle_wall_t = 2.0;           // model.scad
base_t = 2.0;                  // the cradle's floor past the shelf (model.scad's base_t)
tips_over_tube = 2.0;          // 5.0 rubbed the hotend body (owner, 2026-12-08: "too high for sure"); 2.0 is the owner's floor, "at LEAST 2mm higher"
brush_y = len / 2;             // the head centred on the mount
x_out = wall_t;                // the screw plate's outer face: the head's end touches it
head_z = tube_z + tube_d / 2 + tips_over_tube - bristles[2] - brush_head[2];   // -14.3: the head's underside, on the rail's top
b_seat = head_z - rail_h;      // the brush shelf's top
chan = 30;                     // the cradle from the plate's face: the head's far 10 stands past it (owner, 2026-12-08: "probably doesn't need to extend the full" head). Pencil
cradle_top = head_z + head_slot[1] + lip_t;
// The high grip (owner, 2026-12-08: the brush "still sagging a little low"; "a dovetail similar to the spring, but then put
// that dove tail a higher point", the cradle "up alongside the bristles a little further to hold them in and brace itself").
// The low hook alone holds the holder's pull ~5 below its pivot, with 0.2 slip, under a 40 reach. A flared tenon on the
// screw plate's outer face, as the spring's tail (tail_a), between the countersinks and above the head, takes the pull at
// the top; the holder's foot then pushes on the plate. A block over the head's near end carries its socket, and the cradle's
// walls rise beside the bristles to brace_top. All pencil.
brace = true;                  // the high tenon, its socket block and the walls beside the bristles
brace_top = deck_top + 0.6;    // the walls' and the block's top: 1.1 under the tube's crown, 3.1 under the tips, 1.15 over the socket
hi_neck = tail_neck;           // the spring's tail, the same size (owner, 2026-12-08)
hi_d = tail_d;                 // out from the face
hi_z = -3.4;                   // its middle: the socket's floor 0.55 over the head's slot, the tip's top 0.75 under the plate's
hi_slip = tail_slip;           // as the spring's tail
low_hook = !brace;             // the shelf, rail and hook band at the foot: gone with the high tenon (owner, 2026-12-08: skeptical it is needed); the foot bears on the plate
brace_wall = 2.0;              // the walls beside the bristles
bristle_x0 = x_out + (brush_head[0] - bristles[0]) / 2;   // 6.0: where the bristles start; the block stops 0.4 short
// The French cleat (owner, 2026-12-08: "strong cleats/dovetails and minimizing brush distance from the chute"; covering the screws
// acceptable) in place of the high tenons: one strip the mount's full length on the screw plate's outer face, above the head, its
// top a 45° bevel high at its outer edge. The holder's block hangs on it: a tongue in the pocket between the bevel and the plate,
// a neck over the strip, its front down past it. The nozzle's push and the brush's weight seat it toward the plate; no slip left
// in that way. It goes on and off diagonally, up and out along the bevel, so nothing of the holder stands under the strip near the
// plate. The strip's underside stays over the screws' driver: heads at the slots' top ends, a Ø3 shank clears it by 0.45; a head
// goes in with the mount raised 1.3 or more, then the mount drops to its place. All pencil.
joint = "cleat";               // [cleat, dovetail] the holder's high grip: the 45° French cleat, or the three short tenons before it
cleat_d = 2.0;                 // the bevel's depth out from the plate: the tongue's bite (the tenons' hi_d)
cleat_t = 2.0;                 // the strip at its root on the plate, under the bevel
cleat_bot = -5.1;              // the strip's underside: clear of the screw slots' top ends (-5.15) and a driver on a head at the top
cleat_slip = 0.2;              // every face, as the tenons'
cleat_top = cleat_bot + cleat_t + cleat_d;   // -1.1, the bevel's outer edge; the holder's neck over it 1.5 to brace_top
module cleat2d() polygon([[x_out - 1, cleat_bot], [x_out + cleat_d, cleat_bot], [x_out + cleat_d, cleat_top], [x_out, cleat_bot + cleat_t], [x_out - 1, cleat_bot + cleat_t]]);
module cleat_way2d() hull() for (k = [0, 4]) translate([-k, -k]) offset(delta = cleat_slip)   // the strip's way through the holder as it goes on: its convex part, outside the plate
    polygon([[x_out, cleat_bot], [x_out + cleat_d, cleat_bot], [x_out + cleat_d, cleat_top], [x_out, cleat_bot + cleat_t]]);

module hi2d(d = hi_d) let (n = hi_neck / 2, t = n + d * tan(tail_a))   // (X, Z), from inside the plate to the tip, wider at the tip
    polygon([[x_out - 1, hi_z - n], [x_out, hi_z - n], [x_out + d, hi_z - t], [x_out + d, hi_z + t], [x_out, hi_z + n], [x_out - 1, hi_z + n]]);

module mask2(r, sa, sb) scale([sa, sb]) difference() { translate([-0.01, -0.01]) square(r + 0.01); translate([r, r]) circle(r, $fn = 32); }   // model.scad's
module yz(x0, x1) translate([x0, 0, 0]) rotate([90, 0, 90]) linear_extrude(x1 - x0) children();   // a (Y, Z) profile run along X, x0 to x1
module brush_holder() let (w = head_slot[0], y0 = brush_y - w / 2, y1 = y0 + w, xn = x_out + rail_clear, xf = x_out + chan, zt = head_z + head_slot[1], c = lip_chamfer) {
    difference() {
        union() {
            translate([xn - 1, y0 - cradle_wall_t, head_z - base_t]) cube([xf - xn + 1, w + 2 * cradle_wall_t, cradle_top - head_z + base_t]);   // the cradle, trimmed at xn below
            if (low_hook) xz(0, len) { band_rect2d(b_seat, x_out, 1); translate([x_out - 1, b_seat + rail_clear]) square([2, band_h - rail_clear]); }
            if (brace) {
                for (e = [y0 + lip_in - brace_wall, y1 - lip_in]) translate([xn - 1, e, cradle_top - 0.01]) cube([xf - xn + 1, brace_wall, brace_top - cradle_top + 0.01]);   // walls beside the bristles
                translate([xn - 1, 0, zt]) cube([bristle_x0 - 0.4 - xn + 1, len, brace_top - zt]);   // the block over the head's near end, the mount's full length (owner, 2026-12-08)
            }   // the hook band, the mount's length; carried past xn to its trim
        }
        translate([xn - 1, y0, head_z]) cube([xf - xn + 2, w, head_slot[1]]);                                       // the head, open at both ends
        translate([brace ? bristle_x0 - 0.4 : xn - 1, y0 + lip_in, head_z]) cube([xf - xn + 2, w - 2 * lip_in, 20]);   // the bristles' way out, between the lips
        if (brace && joint == "dovetail") xz(-1, len + 1) offset(delta = hi_slip) hi2d();                           // the high tenon's socket, open along Y
        if (brace && joint == "cleat") xz(-1, len + 1) cleat_way2d();                                              // the cleat's pocket and its way on
        if (low_hook) xz(-1, len + 1) pass2d(b_seat, x_out, 1);                                                                   // the shelf and rail with their slip
        translate([xn - 5, -1, b_seat - 5]) cube([5, len + 2, 30]);                                                // its near end, one plane rail_clear off the plate
        yz(xn - 1, xf + 1) {
            for (e = [[y0 - cradle_wall_t, 1], [y1 + cradle_wall_t, -1]]) translate([e[0], cradle_top]) mask2(1.0, e[1], -1);   // the cradle's top outside edges
            if (brace) for (e = [[y0 + lip_in - brace_wall, 1], [y1 - lip_in + brace_wall, -1]]) translate([e[0], brace_top]) mask2(1.0, e[1], -1);   // the walls' outer top edges
            for (e = [[y0 + lip_in, -1], [y1 - lip_in, 1]]) translate([e[0], brace ? brace_top : cradle_top]) mask2(0.6, e[1], -1);   // the lips' or walls' inner top edges
        }
    }
    yz(xn, xf) for (e = [[y0, 1], [y1, -1]]) polygon([[e[0] - 0.01 * e[1], zt + 0.01], [e[0] + c * e[1], zt + 0.01], [e[0] - 0.01 * e[1], zt - c]]);   // the chamfers under the lips
}
module brush_standin() let (y = brush_y) {   // the brush, its head's end on the plate's face
    color("#33373d") translate([x_out, y - brush_head[1] / 2, head_z]) cube(brush_head);
    color("#b08d3c") translate([x_out + (brush_head[0] - bristles[0]) / 2, y - bristles[1] / 2, head_z + brush_head[2]]) cube(bristles);
}

screw_heads = false;   // true: only the two M3 countersunk heads, flush in their countersinks at the slots' top ends (stand-ins for the 3D view)
head_d = 6.0;          // ISO 7046 M3 countersunk, pencil
csk_d = head_d + 0.4;  // the countersink's mouth at the outer face, 90°, the whole slot's length, so the heads sit flush and the brush can touch the plate (owner, 2026-12-07)
csk_h = (csk_d - screw_slot_w) / 2;   // 1.3 of the plate's 2.0
hi_ys = [[0, screws_y[0] - csk_d / 2 - 0.3], [screws_y[0] + csk_d / 2 + 0.3, screws_y[1] - csk_d / 2 - 0.3], [screws_y[1] + csk_d / 2 + 0.3, len]];   // the high tenons, clear of the countersinks' mouths: each end and between (owner, 2026-12-08)

module csk() hull() for (z = pill_z) translate([wall_t - csk_h, 0, z]) rotate([0, 90, 0]) cylinder(d1 = screw_slot_w, d2 = csk_d, h = csk_h + 0.01, $fn = 40);
module pill(w) hull() for (z = pill_z) translate([0, 0, z]) rotate([0, 90, 0]) cylinder(d = w, h = 1, center = true, $fn = 40);

inner_bottom = spring ? base_top - 0.5 : plate_bottom;   // with the spring, down into the L's foot
outer_bottom = brush ? min(plate_bottom, low_hook ? b_seat - 0.5 : head_z - base_t) : plate_bottom;   // with the brush, down into its shelf
module mount() difference() {
    union() {
        translate([0, 0, outer_bottom]) cube([wall_t, len, deck_top - outer_bottom]);                     // outer plate, screw side
        translate([x_face, 0, inner_bottom]) cube([wall_t, len, deck_top - inner_bottom]);               // inner plate, chute side
        translate([x_face, 0, deck_top - wall_t]) cube([wall_t - x_face, len, wall_t]);                  // deck, top at the main edge
        if (spring) xz(0, len) { translate([s_back, base_bottom]) square([x_in - s_back, base_h]); tail2d(); }   // the L's foot, under the plate too, and its dovetail
        if (brush && low_hook) xz(0, len) { shelf2d(b_seat, x_out, 1); rail2d(b_seat, x_out, 1); }                   // and at the screw plate's, facing out
        if (brush && brace && joint == "dovetail") for (y = hi_ys) xz(y[0], y[1]) hi2d();                          // the brush holder's high tenons
        if (brush && brace && joint == "cleat") xz(0, len) cleat2d();                                              // or its cleat, the full length
    }
    xz(-1, len + 1) translate([x_face, deck_top]) difference() { translate([-0.01, -deck_r]) square(deck_r + 0.01); translate([deck_r, -deck_r]) circle(r = deck_r, $fn = 64); }   // the deck's round
    for (y = screws_y) translate([0, y, 0]) {
        translate([wall_t / 2, 0, 0]) scale([wall_t + 0.2, 1, 1]) pill(screw_slot_w);
        csk();
        translate([x_in - (wall_t - tap_wall) / 2 + 0.01, 0, 0]) scale([wall_t - tap_wall + 0.02, 1, 1]) pill(screw_tap_w);
    }
}
module tube() color("#f2f2f2") translate([tube_x, tube_y[0], tube_z]) rotate([-90, 0, 0]) cylinder(d = tube_d, h = tube_y[1] - tube_y[0], $fn = 64);

if (screw_heads) for (y = screws_y) translate([wall_t - (head_d - screw_slot_w) / 2, y, pill_z[1]]) rotate([0, 90, 0]) cylinder(d1 = screw_slot_w, d2 = head_d, h = (head_d - screw_slot_w) / 2, $fn = 40);
else {
    if (piece == "brush_standin") brush_standin();
    if (piece == "both" || piece == "mount") color("#b9a8e0") mount();
    if (brush && (piece == "both" || piece == "brush")) color("#7ec8a0") brush_holder();
    if (spring && (piece == "both" || piece == "spring")) translate([piece == "both" ? -plate_apart : 0, explode, 0]) color("#e0a050") s_spring();
    if (with_tube) translate([0, spring ? explode : 0, 0]) tube();
}
