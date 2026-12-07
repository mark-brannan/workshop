// k2-nozzle-wiper, bare mount (temporary study): the two plates either side of the chute wall and the deck, nothing round the front wall.
// Datum frame (README ## Frame): origin the datum, +X outward from the chute, +Y toward the back, Z 0 the main edge.
// parts: bare-mount, s-spring

spring = true;         // a Bambu-style S spring and tube ears under the tube, inside the chute (photos/bambu-spring-tube-*.png)
piece = "both";        // "mount", "spring" (the S as its own piece, as installed) or "both"
explode = 12;          // "both": the S lifted this far up its dovetails, so the two stay separate objects; 0 seats it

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
base_top = bar2 - s_t - s_gap;

// The S as its own piece (owner, 2026-12-07: "a separate piece, joined to the main body ... with some kind of slot or dovetail").
// The spring cartridge's wrap (model.scad dt_notch): an arm at each end drops down a dovetail notch in the inner plate's end and
// stands on a floor left under it. The plate's end is set in least, dt_face, at the chute face the S sits on and most, dt_root,
// at the far face, so each arm necks at the chute face and widens behind it: it cannot pull off into the chute. The nozzle's push
// lands on the floors, the wipe's pull along Y on the plate's ends. A post beside each arm ties it to the base, clear of the S.
dt_face = 1.4;                 // the spring cartridge's set-ins, proven there over a 3.9 jaw; over this 2.0 plate the flank runs 37° off the pull (21° there)
dt_root = 2.9;
dt_clear = 0.2;                // slip on every face, pencil
floor_t = 2.0;                 // plate left under each notch: the S stands on it
floor_top = plate_bottom + floor_t;
x_face = x_in - wall_t;        // the inner plate's chute face
post_x = [tube_x + s_depth / 2 + 0.3,x_face - dt_clear];   // 0.3 clear of the S's limbs to 0.2 off the plate's chute face
post_w = 3.0;                  // along Y, from the plate's end
dt_k = (dt_root - dt_face) / wall_t;
function dt_notch(y0, s) = [for (p = [[-dt_clear, x_face - 1], [dt_face - dt_k, x_face - 1], [dt_root + 0.01 * dt_k, x_in + 0.01], [-dt_clear, x_in + 0.01]]) [p[1], y0 + s * p[0]]];   // (X, Y): chute face to far face, extended past both
module dt_notches() for (e = [[0, 1], [len, -1]]) translate([0, 0, floor_top]) linear_extrude(deck_top - floor_top + 1) polygon(dt_notch(e[0], e[1]));
module dt_arms() translate([0, 0, floor_top]) linear_extrude(deck_top - floor_top) intersection() {
    union() for (e = [[0, 1], [len, -1]]) offset(delta = -dt_clear) polygon(dt_notch(e[0], e[1]));
    translate([x_face - 0.5, 0]) square([wall_t + 0.5, len]);   // flush with the plate's ends; 0.3 into the post
}
module s_piece() {
    s_spring();
    dt_arms();
    for (y = [0, len - post_w]) translate([post_x[0], y, base_top - 0.01]) cube([post_x[1] - post_x[0], post_w, deck_top - base_top + 0.01]);
}

module s_spring() let (x0 = tube_x - s_depth / 2, ly = s_y[1] - s_y[0]) {
    translate([x0, s_y[0], bar1 - s_t]) cube([s_depth, ly, s_t]);                                    // tube bar
    translate([x0, s_y[1] - s_t, bar2 - s_t]) cube([s_depth, s_t, bar1 - bar2 + s_t]);                // turn, back end
    translate([x0, s_y[0], bar2 - s_t]) cube([s_depth, ly, s_t]);                                    // middle bar
    translate([x0, s_y[0], base_top - 0.01]) cube([s_depth, s_t, bar2 - base_top + 0.01]);            // turn, front end
    translate([x0, s_y[0], plate_bottom]) cube([x_face - dt_clear - x0, ly, base_top - plate_bottom]);   // base, 0.2 off the inner plate
    for (y = [s_y[0], tube_y[1]]) translate([0, y, 0]) difference() {                                // ears
        hull() {
            translate([tube_x, 0, tube_z]) rotate([-90, 0, 0]) cylinder(d = ear_d, h = ear_t, $fn = 64);
            translate([x0, 0, bar1 - 0.01]) cube([s_depth, ear_t, 0.01]);
        }
        translate([tube_x, -1, tube_z]) rotate([-90, 0, 0]) cylinder(d = ear_hole, h = ear_t + 2, $fn = 32);
    }
}

screw_heads = false;   // true: only the two M3 countersunk heads, standing proud of the screw plate at the slots' top ends (stand-ins for the 3D view)
head_d = 6.0;          // ISO 7046 M3 countersunk, pencil; its cone sinks into the 3.8 slot and stands (6.0 - 3.8) / 2 = 1.1 proud

module pill(w) hull() for (z = pill_z) translate([0, 0, z]) rotate([0, 90, 0]) cylinder(d = w, h = 1, center = true, $fn = 40);

if (screw_heads) for (y = screws_y) translate([wall_t, y, pill_z[1]]) rotate([0, 90, 0]) cylinder(d1 = screw_slot_w, d2 = head_d, h = (head_d - screw_slot_w) / 2, $fn = 40);
else {
if (spring && piece != "mount") translate([0, 0, piece == "both" ? explode : 0]) s_piece();
if (piece != "spring") difference() {
    union() {
        translate([0, 0, plate_bottom]) cube([wall_t, len, deck_top - plate_bottom]);                     // outer plate, screw side
        translate([x_in - wall_t, 0, plate_bottom]) cube([wall_t, len, deck_top - plate_bottom]);       // inner plate, chute side
        translate([x_in - wall_t, 0, deck_top - wall_t]) cube([wall_t - x_in + wall_t, len, wall_t]);     // deck, top at the main edge
    }
    for (y = screws_y) translate([0, y, 0]) {
        translate([wall_t / 2, 0, 0]) scale([wall_t + 0.2, 1, 1]) pill(screw_slot_w);
        translate([x_in - (wall_t - tap_wall) / 2 + 0.01, 0, 0]) scale([wall_t - tap_wall + 0.02, 1, 1]) pill(screw_tap_w);
    }
    if (spring) dt_notches();
}
}
