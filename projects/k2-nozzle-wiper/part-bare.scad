// k2-nozzle-wiper, bare mount (temporary study): the two plates either side of the chute wall and the deck, nothing round the front wall.
// Datum frame (README ## Frame): origin the datum, +X outward from the chute, +Y toward the back, Z 0 the main edge.
// parts: bare-mount, brush-holder, s-spring

spring = true;         // a Bambu-style S spring and tube ears under the tube, inside the chute (photos/bambu-spring-tube-*.png), its own piece hung on a cleat (spring_joint)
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
pill_z = [-12.15, -8.85];      // pill centres: 3.3 of travel. The top was -7.05 until 2026-12-22: no head could seat there, under the brush holder's cleat
screw_slot_w = 3.8;            // through the outer plate
screw_tap_w = 2.8;             // blind pilot into the inner plate
tap_wall = 0.9;                // left at the inner plate's chute face

x_in = -slot_w;                // the inner plate's wall-side face
deck_top = 0;                  // level with the chute's main edge (owner, 2026-12-07)
deck_r = 2.0;                  // the deck's chute-side top edge rounded (owner, 2026-12-07)
deck_fillet = 0.8;             // the slot's inside corners under the deck, above the wall's top (1.1 of room): the inner plate "broke off" at the "thin/weak joint near the top deck" (owner). Pencil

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
// never resized (owner, 2026-12-07), but leaning the other way since 2026-12-22 (owner: "flip the lower cleat"): away from the plate, as
// the upper cleat's bevel. u: out from a plate's face. As the brush rolls clockwise about the upper cleat the holder's foot swings
// toward the plate; its lip under the lean, outside the rail, is pushed away from the plate, against the roll.
rail_w = 3.0;          // model.scad rail_w
rail_h = 2.0;          // model.scad rail_h
bear_slip = 0.05;      // on the faces that stop the brush rolling down: the holder's back on the plate, the upper cleat's top, the low rail's underside. "I want no play" (owner, 2026-12-22): too tight is sanded, too loose is a reprint. Pencil
module behind45(p, s, d) let (n = s * [1, -1] / sqrt(2), t = [40, 40], q = p + d * n) polygon([q - t, q + t, q + t - 80 * n, q - t - 80 * n]);   // the side of the 45° line through p, d past it; s 1: past it is out and down, -1: in and up
rail_clear = 0.1;      // slip on every face; 0.2 (model.scad's) with the cleat's 0.2 let the brush sag ~1.6 at its far end (owner, 2026-12-22: "Build it"). Pencil
seat_h = 2.5;          // the shelf, model.scad seat_h
reach = 9.8;           // the shelf out from the face, model.scad bt_reach
ru = 3.9;              // the rail's middle at its foot, out from the face (bt_ru is 5.9): 2.3 of holder inside the rail, a lip 2.3 to 4.3 thick outside it
band_h = 2 * rail_clear + rail_h + 2.0;   // the hook band: 2.0 over the groove's roof, as model.scad bt_hook_top
x_face = x_in - wall_t;              // the inner plate's chute face, X -6
function ux(pts, face = x_face, s = -1) = [for (p = pts) [face + s * p[0], p[1]]];   // (u, Z) to (X, Z): u out from a plate's face, s the way out in X
module xz(y0, y1) translate([0, y1, 0]) rotate([90, 0, 0]) linear_extrude(y1 - y0) children();   // an (X, Z) profile run along Y, y0 to y1
module rail2d(z, face = x_face, s = -1) let (n = rail_w / 2) offset(r = 0.3) offset(delta = -0.3)
    polygon(ux(face = face, s = s, pts = [[ru - n, z - 1], [ru + n, z - 1], [ru + n, z], [ru + n + rail_h, z + rail_h], [ru - n + rail_h, z + rail_h], [ru - n, z]]));   // leans away from the face; its foot buried in the shelf
module shelf2d(z, face = x_face, s = -1, h = seat_h) polygon(ux(face = face, s = s, pts = [[-wall_t, z - h], [reach, z - h], [reach, z], [-wall_t, z]]));   // under the plate too: one foot, no faces shared
module pass2d(z, face = x_face, s = -1) union() {   // the shelf and rail with their slip: the band slides over both
    offset(delta = rail_clear) polygon(ux(face = face, s = s, pts = [[-1, z - seat_h - 1], [reach, z - seat_h - 1], [reach, z], [-1, z]]));
    intersection() { offset(r = rail_clear) rail2d(z, face, s); behind45([face + ru + rail_w / 2, z], 1, bear_slip); }   // the brush side only: s 1
    polygon(ux(face = face, s = s, pts = [[ru - rail_w / 2 - rail_clear, z - 2], [ru + rail_w / 2 + bear_slip, z - 2], [ru + rail_w / 2 + bear_slip, z], [ru - rail_w / 2 - rail_clear, z]]));
}
module band_rect2d(z, face = x_face, s = -1, u0 = rail_clear) polygon(ux(face = face, s = s, pts = [[u0, z + rail_clear], [reach, z + rail_clear], [reach, z + band_h], [u0, z + band_h]]));   // the face to the shelf's edge, band_h tall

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
    if (spring_joint == "cleat") xz(s_y[0], s_y[1]) s_foot2d();                                      // the foot plate, its pocket round the cleat
    else xz(s_y[0], s_y[1]) difference() {                                                           // the base, its socket round the tail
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

// The mount's screws are round-headed M3 (owner, 2026-12-22: "I want to have rounded M3 heads in the model and design around adding
// a small clearance"). They bear on the plate's flat face; what stands near them makes way: an arch in the upper cleat over each
// head, the groove in the holder's back, and the brush's end, held off the plate by a stop in the holder.
btn_d = 5.7;                   // ISO 7380 M3 button head, pencil
btn_h = 1.65;                  // its height, pencil
btn_side = 0.4;                // clear round a head, pencil
btn_over = 0.2;                // clear over it, pencil
brush_off = btn_h + btn_over + 0.05;   // the brush head's end from the plate's face, a hair past the groove's floor
module button() rotate([0, 90, 0]) intersection() {   // on its flat seat, the dome outward
    cylinder(d = btn_d, h = btn_h, $fn = 64);
    let (R = (btn_d * btn_d / 4 + btn_h * btn_h) / (2 * btn_h)) translate([0, 0, btn_h - R]) sphere(r = R, $fn = 96);
}
module head_way(x0, x1) hull() for (z = pill_z) translate([x0, 0, z]) rotate([0, 90, 0]) cylinder(d = btn_d + 2 * btn_side, h = x1 - x0, $fn = 64);   // a head's whole travel

// The brush holder (owner, 2026-12-07): the brush head's end just clear of the screws' round heads, against the holder's stop,
// the bristle tips tips_over_tube over the tube's crown. The cradle is model.scad's (head_slot, lip_*,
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
x_out = wall_t;                // the screw plate's outer face
head_z = tube_z + tube_d / 2 + tips_over_tube - bristles[2] - brush_head[2];   // -17.3 (measured on the built brush): the head's underside, on the rail's top
b_seat = head_z - rail_h;      // the brush shelf's top
chan = 30;                     // the cradle from the plate's face: the head's far 10 stands past it (owner, 2026-12-08: "probably doesn't need to extend the full" head). Pencil
cradle_top = head_z + head_slot[1] + lip_t;
// The high grip (owner, 2026-12-08: the brush "still sagging a little low"; "a dovetail similar to the spring, but then put
// that dove tail a higher point", the cradle "up alongside the bristles a little further to hold them in and brace itself").
// The low hook alone holds the holder's pull ~5 below its pivot, with 0.2 slip, under a 40 reach. A flared tenon on the
// screw plate's outer face, as the spring's tail (tail_a), between the screws and above the head, takes the pull at
// the top; the holder's foot then pushes on the plate. A block over the head's near end carries its socket, and the cradle's
// walls rise beside the bristles to brace_top. All pencil.
brace = true;                  // the high tenon, its socket block and the walls beside the bristles
brace_top = deck_top + 0.6;    // the walls' and the block's top: 1.1 under the tube's crown, 3.1 under the tips, 1.15 over the socket
hi_neck = tail_neck;           // the spring's tail, the same size (owner, 2026-12-08)
hi_d = tail_d;                 // out from the face
hi_z = -3.4;                   // its middle: the socket's floor 0.55 over the head's slot, the tip's top 0.75 under the plate's
hi_slip = tail_slip;           // as the spring's tail
low_hook = true;               // the shelf, rail and hook band at the foot (gone with the high tenon, owner, 2026-12-08), back beside the cleat: the holder hangs on two, top and bottom (owner, 2026-12-12: "It should have two"; the 2026-12-07 rail chosen over a leg in a pocket or a heel behind an upturned L)
brace_wall = 2.0;              // the walls beside the bristles
// The shelf (owner, 2026-12-08): the screw plate carried down past the cradle, level with the chute side's foot, and out
// under the cradle's near end, an L. Its top is the cradle's floor; its underside 45° from its outer edge back to the foot.
shelf = !low_hook;              // the flat shelf, in place of the low hook's shelf and rail
shelf_reach = 6.0;             // out from the plate's face under the cradle. Pencil
shelf_t = 2.0;                 // at its outer edge
shelf_slip = rail_clear;       // under the cradle as modelled; the cleat's slip lets the holder settle onto it
head_trim = (brush_head[0] - bristles[0]) / 2;   // the head's bare near end cut off (owner, 2026-12-08: "if we modify the brush"), so the bristles start at the head's end; 0 for an uncut head. Pencil
bristle_x0 = x_out + brush_off + (brush_head[0] - bristles[0]) / 2 - head_trim;   // where the bristles start; the block stops 0.4 short
// The French cleat (owner, 2026-12-08: "strong cleats/dovetails and minimizing brush distance from the chute"; covering the screws
// acceptable) in place of the high tenons: one strip the mount's full length on the screw plate's outer face, above the head, its
// top a 45° bevel high at its outer edge. The holder's block hangs on it: a tongue in the pocket between the bevel and the plate,
// a neck over the strip, its front down past it. It slides on from the side (owner, 2026-12-08), so the strip's underside is
// filled to a 45° parallel to the bevel: a parallelogram, solid, no flat overhang in any pose. The bristles cut it, and
// an arch over each screw head, open outward, so a head goes in and turns before the holder slides on. All pencil.
joint = "cleat";               // [cleat, dovetail] the holder's high grip: the 45° French cleat, or the three short tenons before it
cleat_d = 2.0;                 // the S's cleat: the bevel's depth out from the plate, the tongue's bite (the tenons' hi_d)
b_cleat_d = 3.0;               // the brush holder's: 2.0 "didn't hold", "not enough overlapping surface on the upper cleats" (owner, 2026-12-15). Pencil
cleat_root = -8.0;             // the underside's root on the plate; an arch over each screw head rises through it to -5.6 (owner, 2026-12-22: "the screws or the holes/slots would need to adjust to accomodate the cleats being strong"); was -5.55 its whole length. Pencil
cleat_fillet = 0.4;            // in the corner the bevel makes with the plate, where the strip would crack, and at its foot. Pencil
cleat_slip = 0.1;              // the brush holder's, every face; was 0.2 (owner, 2026-12-22). Pencil
s_cleat_slip = 0.2;            // the S's cleat, as drawn 2026-12-13
s_strip_h = 4.05;              // its strip's height, the same
cleat_top = -1.1;              // the bevel's outer edge; the holder's neck over it 1.5 to brace_top
bristle_gap = bristles[1] + 1.0;   // the strip cut away over the bristles, centred on the brush, 0.5 each side
b_cleat_foot = 1.0;            // the brush holder's flat at the root: thickens its strip outward
cleat_foot = 0.5;              // a flat at the underside's root on the face, so it meets the plate on a face, never an edge
cleat_pts = [[x_out, cleat_root], [x_out + b_cleat_foot, cleat_root], [x_out + b_cleat_d, cleat_root + b_cleat_d - b_cleat_foot], [x_out + b_cleat_d, cleat_top], [x_out, cleat_top - b_cleat_d]];
module cleat2d() intersection() {   // on the face, none of it inside the plate
    offset(r = -cleat_fillet, $fn = 48) offset(delta = cleat_fillet) { polygon(cleat_pts); translate([0, -20]) square([x_out, 40]); }
    translate([x_out, -15]) square([10, 14.9]);
}
module cleat_way2d() {   // the strip's pocket in the holder, the full length: it slides on along Y
    intersection() { offset(delta = cleat_slip) cleat2d(); behind45([x_out + b_cleat_d, cleat_top], -1, bear_slip); }
    offset(r = cleat_slip, $fn = 24) difference() { cleat2d(); polygon(cleat_pts); }   // and its fillets, one of them over the bevel
}

// The spring side, option C (owner, 2026-12-13: "do it", for "similarity in fitment of the parts" with the brush holder):
// main's C (model.scad spring_c) on the bare. The S's foot a plate hung on the brush holder's cleat, turned to the inner plate's
// chute face, standing on a shelf across the mount's foot; it slides on along Y. The S where option A has it. All pencil.
spring_joint = "dovetail";     // [cleat, dovetail] the S on option A's flared tail (owner, 2026-12-22: the cleat "was bad"; nothing held it down, it lifted off), or on a cleat and shelf
s_cl_top = base_top - 1.5;     // the cleat's outer top edge: the foot plate's neck over it 1.5, as model.scad c_top
s_cl_root = s_cl_top - s_strip_h;
s_foot_bot = s_cl_root - 1.0;  // the foot plate's underside, 1.0 under the pocket
s_shelf_top = s_foot_bot - s_cleat_slip;
s_shelf_t = 2.0;               // at its outer edge, its underside 45° back to the plate
s_front = tube_x - s_depth / 2;   // -11.5: the S's front face, the foot's and the shelf's edge
s_cl_pts = ux([[0, s_cl_root], [cleat_foot, s_cl_root], [cleat_d, s_cl_root + cleat_d - cleat_foot], [cleat_d, s_cl_top], [0, s_cl_top - cleat_d]]);
module s_cleat2d() polygon(s_cl_pts);   // on the inner plate's chute face, none of it inside the plate
module s_shelf2d() let (e = x_face - s_front, zo = s_shelf_top - s_shelf_t) polygon(ux([[-wall_t, base_bottom], [max(0, e - (zo - base_bottom)), base_bottom], [e, zo], [e, s_shelf_top], [-wall_t, s_shelf_top]]));
module s_foot2d() difference() { translate([s_front, s_foot_bot]) square([x_face - s_cleat_slip - s_front, base_top + 0.01 - s_foot_bot]); offset(delta = s_cleat_slip) s_cleat2d(); }

module hi2d(d = hi_d) let (n = hi_neck / 2, t = n + d * tan(tail_a))   // (X, Z), from inside the plate to the tip, wider at the tip
    polygon([[x_out - 1, hi_z - n], [x_out, hi_z - n], [x_out + d, hi_z - t], [x_out + d, hi_z + t], [x_out, hi_z + n], [x_out - 1, hi_z + n]]);

// The holder is two profiles, each run along its own axis with every corner of the profile rounded alike (edge_r) and its
// ends square: the cradle's (Y, Z) section run out along X, and the end plate's run the plate's 3.2 against the screw plate.
// One void, the head's slot, the lips' chamfers and the bristles' way, cuts both; the cleat's pocket cuts the end plate.
edge_r = 0.8;                  // every convex corner of both profiles; concave corners square, so the head seats on its slot's corners
front_t = 3.2;                 // the wall in front of the cleat's pocket, which takes the brush's whole pull; was 1.2 (owner, 2026-12-22: "it was weak")
end_t = b_cleat_d + cleat_slip - bear_slip + front_t;   // the end plate, out from xn: the pocket and that wall
// The screw heads "stick out too much" (owner, 2026-12-15): one groove across the end plate's back, open at its back Y end, over the
// heads' whole travel. A pocket closed at both
// sides stopped it on a proud head (owner, 2026-12-22: "ok"). It runs up into the cleat's pocket: no sliver between the two.
// Pencil: a stock button head (ISO 7380 M3, 5.7 across, 1.65 tall) on the face, the worst case.
head_pocket_d = btn_d + 2 * btn_side;
groove_x = x_out + btn_h + btn_over;                                  // its floor
groove_top = cleat_root - b_cleat_foot + groove_x - x_out + 0.05;     // where its floor meets the pocket's underside
groove_y0 = screws_y[0] - head_pocket_d / 2;                          // closed at the front: the first 1.95 bears on the plate its whole height (owner, 2026-12-22, of the material removed: "too aggressive"); it goes on from the front only. That end also stands under the upper cleat's flat foot, so the holder cannot climb out along the two leans
module groove2d() let (z0 = pill_z[0] - head_pocket_d / 2) polygon([[x_out - 1, z0], [groove_x, z0], [groove_x, groove_top], [x_out - 1, groove_top]]);
module round2d(r = edge_r) offset(r = r, $fn = 32) offset(delta = -r) children();   // rounds convex corners only
module holder_void2d() let (w = head_slot[0], y0 = brush_y - w / 2, y1 = y0 + w, zt = head_z + head_slot[1], c = lip_chamfer) {
    polygon([[y0, head_z], [y1, head_z], [y1, zt - c], [y1 - c, zt], [y1 - lip_in, zt], [y1 - lip_in, brace_top + 1],
             [y0 + lip_in, brace_top + 1], [y0 + lip_in, zt], [y0 + c, zt], [y0, zt - c]]);   // the head, the 45° under each lip, the bristles' way
}
module cradle2d() let (w = head_slot[0], y0 = brush_y - w / 2, y1 = y0 + w, zf = head_z - base_t, yo = cradle_wall_t, yb = lip_in - brace_wall, zs = cradle_top - (yo + yb)) round2d() difference() {
    polygon([[y0 - yo, zf], [y1 + yo, zf], [y1 + yo, zs], [y1 - yb, cradle_top], [y1 - yb, brace_top],
             [y0 + yb, brace_top], [y0 + yb, cradle_top], [y0 - yo, zs]]);   // the walls, each stepping in at 45° to the brace beside the bristles
    holder_void2d();
}
module end2d() round2d() difference() { translate([0, head_z - base_t]) square([len, brace_top - head_z + base_t]); holder_void2d(); }
module yz(x0, x1) translate([x0, 0, 0]) rotate([90, 0, 90]) linear_extrude(x1 - x0) children();   // a (Y, Z) profile run along X, x0 to x1
module brush_holder() let (xn = x_out + bear_slip) {
    assert(brace, "the holder is drawn for the high grip");
    difference() {
        union() {
            yz(xn, x_out + chan) cradle2d(); yz(xn, xn + end_t) end2d();
            translate([xn, brush_y - head_slot[0] / 2 - 0.5, head_z - base_t]) cube([brush_off - bear_slip, head_slot[0] + 1, pill_z[0] - head_pocket_d / 2 - head_z + base_t + 0.5]);   // the brush's stop; the groove cuts its top off, below the screw heads' way
            if (low_hook) difference() { xz(0, len) round2d() band_rect2d(b_seat, x_out, 1, u0 = rail_clear + end_t / 2); yz(xn - 1, x_out + chan + 1) holder_void2d(); }   // the hook band at the foot, the mount's length, grown from inside the end plate
        }
        xz(-1, len + 1) if (joint == "cleat") cleat_way2d(); else offset(delta = hi_slip) hi2d();   // the pocket and its way on
        if (low_hook) xz(-1, len + 1) pass2d(b_seat, x_out, 1);                                     // the low shelf and rail with their slip, open along Y
        xz(groove_y0, len + 1) groove2d();                                                          // the screw heads' way, open at the back
    }
}
module brush_standin() let (y = brush_y) {   // the brush, its head's end on the holder's stop
    color("#33373d") translate([x_out + brush_off, y - brush_head[1] / 2, head_z]) cube([brush_head[0] - head_trim, brush_head[1], brush_head[2]]);
    color("#b08d3c") translate([bristle_x0, y - bristles[1] / 2, head_z + brush_head[2]]) cube(bristles);
}

screw_heads = false;   // true: only the two round M3 heads, at the slots' top ends (stand-ins for the 3D view)
hi_ys = [[0, screws_y[0] - 6.4 / 2 - 0.3], [screws_y[0] + 6.4 / 2 + 0.3, screws_y[1] - 6.4 / 2 - 0.3], [screws_y[1] + 6.4 / 2 + 0.3, len]];   // the high tenons, clear of the screws: each end and between (owner, 2026-12-08)

module pill(w) hull() for (z = pill_z) translate([0, 0, z]) rotate([0, 90, 0]) cylinder(d = w, h = 1, center = true, $fn = 40);

inner_bottom = !spring ? plate_bottom : spring_joint == "cleat" ? base_bottom : base_top - 0.5;   // with the spring, down into the L's foot, or to the shelf's
outer_bottom = brush ? (shelf && brace ? base_bottom : min(plate_bottom, low_hook ? b_seat - 0.5 : head_z - base_t)) : plate_bottom;   // with the brush, down into its shelf, or level with the chute side's foot
module mount() union() { difference() {
    union() {
        let (zb = brush && brace && shelf ? head_z - base_t - 1 : outer_bottom) translate([0, 0, zb]) cube([wall_t, len, deck_top - zb]);   // outer plate, screw side; below the shelf's top, the shelf is the plate
        translate([x_face, 0, inner_bottom]) cube([wall_t, len, deck_top - inner_bottom]);               // inner plate, chute side
        translate([x_face, 0, deck_top - wall_t]) cube([wall_t - x_face, len, wall_t]);                  // deck, top at the main edge
        xz(0, len) for (c = [[x_in, 1], [0, -1]]) translate([c[0], deck_top - wall_t]) difference() {   // the inside corners' fillets
            polygon([[-0.5 * c[1], 0.5], [deck_fillet * c[1], 0.5], [deck_fillet * c[1], 0], [0, -deck_fillet], [-0.5 * c[1], -deck_fillet]]);
            translate([deck_fillet * c[1], -deck_fillet]) circle(r = deck_fillet, $fn = 48);
        }
        if (spring && spring_joint == "cleat") xz(0, len) { s_shelf2d(); s_cleat2d(); }              // the S's shelf and its cleat
        else if (spring) xz(0, len) { translate([s_back, base_bottom]) square([x_in - s_back, base_h]); tail2d(); }   // the L's foot, under the plate too, and its dovetail
        if (brush && low_hook) xz(0, len) { shelf2d(b_seat, x_out, 1, h = b_seat - base_bottom); rail2d(b_seat, x_out, 1); }   // its foot level with the chute side's (owner, 2026-12-08)                   // and at the screw plate's, facing out
        if (brush && brace && joint == "dovetail") for (y = hi_ys) xz(y[0], y[1]) hi2d();                          // the brush holder's high tenons
        if (brush && brace && shelf) let (zs = head_z - base_t - shelf_slip, xe = x_out + shelf_reach) xz(0, len)
            polygon([[0, base_bottom], [max(x_out, xe - (zs - shelf_t - base_bottom)), base_bottom], [xe, zs - shelf_t], [xe, zs], [0, zs]]);   // the shelf under the cradle, its underside 45°
    }
    xz(-1, len + 1) translate([x_face, deck_top]) difference() { translate([-0.01, -deck_r]) square(deck_r + 0.01); translate([deck_r, -deck_r]) circle(r = deck_r, $fn = 64); }   // the deck's round
    for (y = screws_y) translate([0, y, 0]) {
        translate([wall_t / 2, 0, 0]) scale([wall_t + 0.2, 1, 1]) pill(screw_slot_w);
        translate([x_in - (wall_t - tap_wall) / 2 + 0.01, 0, 0]) scale([wall_t - tap_wall + 0.02, 1, 1]) pill(screw_tap_w);
    }
}
        if (brush && brace && joint == "cleat") difference() {                                                     // the brush holder's cleat, the full length, on the face
            xz(0, len) cleat2d();
            translate([x_out - 0.5, brush_y - bristle_gap / 2, -20]) cube([b_cleat_d + 1, bristle_gap, 30]);       // cut over the bristles
            for (y = screws_y) translate([0, y, 0]) head_way(x_out, x_out + b_cleat_d + 1);                        // the arch over each screw head
        }
}
module tube() color("#f2f2f2") translate([tube_x, tube_y[0], tube_z]) rotate([-90, 0, 0]) cylinder(d = tube_d, h = tube_y[1] - tube_y[0], $fn = 64);

if (screw_heads) for (y = screws_y) translate([x_out, y, pill_z[1]]) button();
else {
    if (piece == "brush_standin") brush_standin();
    if (piece == "both" || piece == "mount") color("#b9a8e0") mount();
    if (brush && (piece == "both" || piece == "brush")) color("#7ec8a0") brush_holder();
    if (spring && (piece == "both" || piece == "spring")) translate([piece == "both" ? -plate_apart : 0, explode, 0]) color("#e0a050") s_spring();
    if (with_tube) translate([0, spring ? explode : 0, 0]) tube();
}
