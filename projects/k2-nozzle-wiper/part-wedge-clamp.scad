// Variant of model.scad (owner, 2026-12-01): the brush wedged into the corner of a full-height bed-side wall and a floor,
// then closed by a separate clamp on two M2 self-tappers. The mount, spring, tube ears, deck and screw slots are model.scad's,
// used, not copied: the nozzle, mount-screw and brush numbers are set there.
// The clamp's nose is a 45° face on the head's far top edge: the screws pull it down, and it pushes the head down onto the
// floor and across into the wall. The head's spread (width 10.5 ± 0.3, thickness 7.0 to 7.4) goes into the foot's gap.
// Installed frame as in model.scad: X along the lip, the bed-side wall at X 20; Y along the wipe, the brush running to -Y from
// the back jaw's face; Z up, Z 0 the slot's closed end.
// parts: nozzle-wiper-wedge, brush-clamp
use <model.scad>

/* [Brush hold] */
wall = 2.0;          // the bed-side wall, full height, for strength (owner); it lies on the bed
floor_t = 4.0;       // the floor, printed standing: deep enough for an M2 self-tapper
head_room = 7.8;     // under the wall's fixed lip: the 7.4 reading and 0.4
lip_t = 0.8;
lip_in = 1.0;        // the fixed lip over the near shoulder (1.25): 0.25 short of the bristles
/* [Clamp] */
clamp_wall = 2.0;
side_gap = 0.5;      // between the head's far side and the clamp's wall
nose = 0.75;         // the 45° nose over the far shoulder: 0.5 short of the bristles
foot_w = 5.0;
foot_t = 2.0;
foot_gap = 1.0;      // under the foot at first touch on a 10.5 x 7.0 head: what the screws can pull down
screw_at = [8, 32];  // along the head, from the back jaw's face
tap_d = 1.7;         // M2 self-tapping, into the floor
tap_depth = 3.5;
clear_d = 2.6;       // through the foot: printed holes come out small (a nominal M2 2.2 failed)
/* [View] */
part = "print";      // [print, assembly, exploded]

f = wiper_frame();
back_y = f[0]; floor_z = f[1]; len = f[2]; head = f[3]; bristles = f[4];
chan = head[0] + 0.4;
y0 = back_y - chan;
z0 = floor_z - floor_t;
wx = len - wall;                 // the wall's inner face: the head's near side
hx0 = wx - head[1];              // the head's far side
cw1 = hx0 - side_gap;            // the clamp wall's inner face
cw0 = cw1 - clamp_wall;
fx0 = cw0 - foot_w;
screw_x = fx0 + foot_w / 2;
zc = floor_z + head[2];          // the head's far top edge, where the nose bears
zf = floor_z + foot_gap;
top_c = zc + nose + lip_t;
$fn = 48;

module hold() difference() {
    union() {
        back_jaw_down(z0);
        translate([fx0, y0, z0]) cube([len - fx0, chan + 0.3, floor_t]);                       // floor, run out under the foot
        translate([wx, y0, z0]) cube([wall, chan + 0.3, floor_t + head_room + lip_t]);          // bed-side wall
        translate([wx - lip_in, y0, floor_z + head_room]) cube([lip_in + 0.01, chan + 0.3, lip_t]);   // its lip
    }
    for (y = screw_at) translate([screw_x, back_y - y, floor_z - tap_depth]) cylinder(d = tap_d, h = tap_depth + 0.1);
}

module mount() difference() { union() { mount_base(); hold(); } mount_cuts(); }

module clamp() difference() {
    translate([0, back_y - 0.2, 0]) rotate([90, 0, 0]) linear_extrude(chan - 0.2) polygon([
        [fx0, zf], [cw1, zf], [cw1, zc - side_gap], [hx0 + nose, zc + nose],
        [hx0 + nose, top_c], [cw0, top_c], [cw0, zf + foot_t], [fx0, zf + foot_t]]);
    for (y = screw_at) translate([screw_x, back_y - y, zf - 1]) cylinder(d = clear_d, h = foot_t + 2);
}

module screws(lift = 0) color("#c9d0d8") for (y = screw_at) translate([screw_x, back_y - y, zf + foot_t + lift]) {
    translate([0, 0, -foot_t - foot_gap - tap_depth + 0.5]) cylinder(d = 2, h = foot_t + foot_gap + tap_depth - 0.5);
    cylinder(d = 3.8, h = 1.3);
}

module brush() translate([(hx0 + wx) / 2, back_y, floor_z]) rotate([0, 0, -90]) brush_standin();

if (part == "print") {
    print_pose() mount();
    translate([25, -zf, -(back_y - 0.2)]) rotate([-90, 0, 0]) clamp();   // on its end, the jaw's end on the bed: one section all the way up
} else {
    e = part == "exploded" ? 8 : 0;
    color("#6b7f99") mount();
    color("#f2f2f2") tube_standin();
    brush();
    color("#3aa39a") translate([-e, 0, e]) clamp();
    translate([-e, 0, e]) screws(e);
}
