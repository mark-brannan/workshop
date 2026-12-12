// Bench relay box for the workshop: an ESP32 on the MRD066A terminal adapter in a logic bay, a 4-channel relay
// board and one duplex wall receptacle in a mains bay, a divider between them, a flat back for DIN clips.
// parts: box, lid
// The box prints floor down, open top up. The lid prints outer face down, lip up, and is turned over onto the box.
// The receptacle screws to two piers in the box, never to the lid: the lid lifts off with no wire on it.
// First draft. Every size below is pencil unless its comment names a source.

/* [Shell] */
wall = 2.4;
floor_t = 3;
lid_t = 2.4;
corner_r = 4;        // outside; inside is corner_r - wall
inner_h = 36;        // floor to rim: the receptacle's depth under its strap sets it
inner_y = 112;       // front to back: the receptacle's 105 strap and 3.5 a side
logic_x = 75;        // logic bay, along the rail: the 63 board and 6 a side
div_t = 2;
mains_x = 120;       // mains bay: 5, relay board 55, 10 for wires, receptacle 46, 4

/* [ESP32 board] MRD066A terminal adapter, 63 x 77; hole centres from parts.md (owner, caliper) */
mrd_dx = 58.6;
mrd_dy = 72.9;
mrd_standoff_h = 6;
mrd_standoff_d = 6;
mrd_pilot_d = 1.8;   // M2 self-tapper into the plastic, as on esp32-mrd066a-mount
mrd_pilot_depth = 8;

/* [Relay board] 4-channel, Songle 10 A relays; the board is not chosen or measured yet */
relay_l = 75;        // across the rail (Y): terminals along one long edge, control header along the other
relay_w = 55;        // along the rail (X)
relay_dx = 49;       // hole centres
relay_dy = 69;
relay_standoff_h = 5;
relay_standoff_d = 7;
relay_pilot_d = 2.5; // M3 self-tapper
relay_pilot_depth = 7;
relay_gap = 5;       // divider to the board's header edge

/* [Receptacle] US duplex, standard strap */
rec_screw_dy = 83.34; // 3-9/32 in between the strap's two 6-32 screws (standard)
rec_pilot_d = 2.8;    // 6-32 into the plastic
rec_pilot_depth = 12;
rec_face_proud = 9;   // face above the strap's seat; the face lands flush with the lid's top
rec_zone = 46;        // room along the rail for the body and its side terminals
rec_edge = 4;         // receptacle zone to the +X wall
pier_w = 10;
window_x = 35.5;      // lid window round the face: about 1 a side on a 33.5 x 67 face
window_y = 69;
window_r = 3;

/* [Lid] */
lip_t = 1.6;
lip_h = 3;
lip_clear = 0.3;      // slip, loose, each side
post = 8;             // square lid-screw post in each corner
lid_pilot_d = 2.6;    // M3 self-tapper
lid_pilot_depth = 12;
lid_hole_d = 3.6;
lid_csk_d = 6.5;
lid_csk_h = 1.6;

/* [Entries] */
gland_d = 18.6;       // PG11 for the mains cord, back wall
gland_z = 17;         // centre, above the floor's top
usb_w = 14;           // notch in the back wall for the ESP32's USB lead, open at the rim
usb_depth = 20;
lead_ws = [6, 10];    // notches in the -X wall, open at the rim: sensor lead, low-voltage pair
lead_ys = [20, -20];
lead_depth = 8;
ribbon_w = 12;        // notch in the divider for the relay board's control wires
ribbon_depth = 10;
ribbon_y = 30;

/* [DIN clips] Printables 420009, screwed on from inside, heads under the boards */
clip_xs = [-60, 60];
clip_ys = [22.05, -28.95];
clip_hole_d = 3.5;
clip_csk_d = 6.5;
clip_csk_h = 1.6;

/* [View] */
part = "plate";       // plate | box | lid | lid_placed | standins | receptacle | assembly

/* [Hidden] */
$fn = 48;
inner_x = logic_x + div_t + mains_x;
out_x = inner_x + 2*wall;
out_y = inner_y + 2*wall;
rim_z = floor_t + inner_h;
top_z = rim_z + lid_t;
div_x = -inner_x/2 + logic_x;                 // divider's -X face
mrd_cx = -inner_x/2 + logic_x/2;
relay_cx = div_x + div_t + relay_gap + relay_w/2;
rec_cx = inner_x/2 - rec_edge - rec_zone/2;
rec_seat_z = top_z - rec_face_proud;
post_c = [inner_x/2 - post/2, inner_y/2 - post/2];
lid_dy = out_y + 10;                          // the lid's place on the plate, behind the box

module rrect(x, y, r) { offset(r = r) square([x - 2*r, y - 2*r], center = true); }

module standoffs(cx, dx, dy, d, h, pilot_d, pilot_depth, holes = false) {
    for (sx = [-1, 1], sy = [-1, 1]) translate([cx + sx*dx/2, sy*dy/2, 0])
        if (holes) translate([0, 0, floor_t + h - pilot_depth]) cylinder(d = pilot_d, h = pilot_depth + 1);
        else cylinder(d = d, h = floor_t + h);
}

module box() {
    difference() {
        union() {
            difference() {
                linear_extrude(rim_z) rrect(out_x, out_y, corner_r);
                translate([0, 0, floor_t]) linear_extrude(inner_h + 1) rrect(inner_x, inner_y, corner_r - wall);
            }
            translate([div_x, -inner_y/2, 0]) cube([div_t, inner_y, rim_z]);
            for (sx = [-1, 1], sy = [-1, 1]) translate([sx*post_c[0], sy*post_c[1], rim_z/2]) cube([post, post, rim_z], center = true);
            // receptacle piers, each run into its wall
            for (sy = [-1, 1]) translate([rec_cx - pier_w/2, sy > 0 ? rec_screw_dy/2 - pier_w/2 : -inner_y/2, 0])
                cube([pier_w, inner_y/2 - rec_screw_dy/2 + pier_w/2, rec_seat_z]);
            standoffs(mrd_cx, mrd_dx, mrd_dy, mrd_standoff_d, mrd_standoff_h, mrd_pilot_d, mrd_pilot_depth);
            standoffs(relay_cx, relay_dx, relay_dy, relay_standoff_d, relay_standoff_h, relay_pilot_d, relay_pilot_depth);
        }
        standoffs(mrd_cx, mrd_dx, mrd_dy, mrd_standoff_d, mrd_standoff_h, mrd_pilot_d, mrd_pilot_depth, holes = true);
        standoffs(relay_cx, relay_dx, relay_dy, relay_standoff_d, relay_standoff_h, relay_pilot_d, relay_pilot_depth, holes = true);
        for (sy = [-1, 1]) translate([rec_cx, sy*rec_screw_dy/2, rec_seat_z - rec_pilot_depth]) cylinder(d = rec_pilot_d, h = rec_pilot_depth + 1);
        for (sx = [-1, 1], sy = [-1, 1]) translate([sx*post_c[0], sy*post_c[1], rim_z - lid_pilot_depth]) cylinder(d = lid_pilot_d, h = lid_pilot_depth + 1);
        // DIN clip screws, countersunk from inside
        for (x = clip_xs, y = clip_ys) translate([x, y, 0]) {
            translate([0, 0, -1]) cylinder(d = clip_hole_d, h = floor_t + 2);
            translate([0, 0, floor_t - clip_csk_h]) cylinder(d1 = clip_csk_d - 2*clip_csk_h, d2 = clip_csk_d + 2, h = clip_csk_h + 1);
        }
        // mains cord gland, back wall, in the wiring gap between relay board and receptacle
        translate([relay_cx + relay_w/2 + 5, inner_y/2 - 1, floor_t + gland_z]) rotate([-90, 0, 0]) cylinder(d = gland_d, h = wall + 2);
        // USB notch, back wall, over the ESP32
        translate([mrd_cx - usb_w/2, inner_y/2 - 1, rim_z - usb_depth]) cube([usb_w, wall + 2, usb_depth + 1]);
        // lead notches, -X wall
        for (i = [0 : len(lead_ws) - 1]) translate([-out_x/2 - 1, lead_ys[i] - lead_ws[i]/2, rim_z - lead_depth]) cube([wall + 2, lead_ws[i], lead_depth + 1]);
        // control-wire notch in the divider
        translate([div_x - 1, ribbon_y - ribbon_w/2, rim_z - ribbon_depth]) cube([div_t + 2, ribbon_w, ribbon_depth + 1]);
    }
}

// Print pose: outer face on the bed (z = 0), lip up.
module lid() {
    difference() {
        union() {
            linear_extrude(lid_t) rrect(out_x, out_y, corner_r);
            translate([0, 0, lid_t]) linear_extrude(lip_h) difference() {
                rrect(inner_x - 2*lip_clear, inner_y - 2*lip_clear, corner_r - wall);
                rrect(inner_x - 2*lip_clear - 2*lip_t, inner_y - 2*lip_clear - 2*lip_t, 0.01);
                for (sx = [-1, 1], sy = [-1, 1]) translate([sx*post_c[0], sy*post_c[1]]) square(post + 2*lip_clear + 2, center = true);
                translate([div_x - lip_clear, -inner_y/2 - 1]) square([div_t + 2*lip_clear, inner_y + 2]);
            }
        }
        translate([rec_cx, 0, -1]) linear_extrude(lid_t + 2) rrect(window_x, window_y, window_r);
        for (sx = [-1, 1], sy = [-1, 1]) translate([sx*post_c[0], sy*post_c[1], 0]) {
            translate([0, 0, -1]) cylinder(d = lid_hole_d, h = lid_t + 2);
            translate([0, 0, -1]) cylinder(d1 = lid_csk_d + 2, d2 = lid_csk_d - 2*lid_csk_h, h = lid_csk_h + 1);
        }
    }
}

// The lid as used: turned over about X, never mirrored, its outer face on top.
module lid_placed() { translate([0, 0, top_z]) rotate([180, 0, 0]) lid(); }

// Stand-ins. The receptacle: strap, body under it, face above it.
module receptacle() {
    translate([rec_cx, 0, rec_seat_z]) {
        translate([-10, -52.5, 0]) cube([20, 105, 1.5]);
        translate([-17, -34, -27]) cube([34, 68, 27]);
        translate([-33.5/2, -33.5, 0]) cube([33.5, 67, rec_face_proud]);
    }
}
module mrd_board() { translate([mrd_cx - 31.5, -38.5, floor_t + mrd_standoff_h]) cube([63, 77, 1.6]); }
module relay_board() {
    translate([relay_cx - relay_w/2, -relay_l/2, floor_t + relay_standoff_h]) {
        cube([relay_w, relay_l, 1.6]);
        for (i = [0 : 3]) translate([relay_w/2 - 8, -relay_l/2 + relay_l/2 + (i - 1.5)*18 + relay_l/2 - 7.5, 1.6]) cube([19, 15, 15.5]);
    }
}
module standins() { receptacle(); mrd_board(); relay_board(); }

if (part == "plate") { box(); translate([0, lid_dy, 0]) lid(); }
if (part == "box") box();
if (part == "lid") lid();
if (part == "lid_placed") lid_placed();
if (part == "receptacle") receptacle();
if (part == "standins") standins();
if (part == "assembly") { box(); lid_placed(); standins(); }
if (part == "open") { box(); color("#7d858f") standins(); }
