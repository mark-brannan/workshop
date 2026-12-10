// K2 Plus rear exhaust shell, shape B1, to scale. What was asked and what is measured: ../k2-plus-mods/rear-exhaust.md
// Frame as mounted: x across (seen from behind the printer), y up, z out from the back panel (z = 0).
//   shell: prints with its flat face (z = D) on the bed and its open side up; the printer's panel closes it.
//   door:  a flat plate slid in through the flat face on grooves below the recess at the chute's foot.
//   assembly (this file's default): both on a stand-in panel, as mounted, for the picture. Not a print.
// part-shell.scad and part-door.scad select the prints.
// parts: shell, door

// "plate" (the default build) is the two printed parts as they print, one object each; the printer's own panel and
// outlets are stand-ins for the pictures and the 3D view only, never in a 3MF.
part = "plate"; // [plate, mounted, assembly, shell, door, gauge, fit, section, shell_mounted, door_mounted, panel, outlet_left, outlet_right, bracket_left, bracket_right, brackets_mounted, brackets, zoom_shell, zoom_bracket, joint_cut]
door_pull = 0;     // mm the door is drawn out through the flat face
panel = true;      // the stand-in back panel and outlet sleeves
outlets = "cutaway"; // [inside, proud, bracket, cutaway] bracket: the outline raised flat over each port, a slot in that top, and a flat bracket screwed on it carrying the outlet; inside: sleeves within the depth, out through notches; proud: a hood on the face over each port, its outlet standing out as 1503481's ducts do;
                   // cutaway: as bracket, and a window cut in the back under each outlet, the bracket a box with no floor over it
posts_on = false;  // the port-centre posts, pin and magnet: the 56 shell's, off on the thin one

/* [Shell, mm: 1503481's mesh, unchecked on the printer] */
D = 29;            // depth, panel to flat face: 1503481's body (the first design was 56)
W = 2.4;           // walls and face
port_x = 105;      // port centres
pill_d = 101.2;    // stadium's height
bump = [10.5, 70.5, 86.6]; // x from, x to, top: the cover over the chute hole and its screw ears; top as 1503481s chute box
ear = [[15, 67.1], [66, 67.1]];
screw_d = 3.6;
boss_d = 8.6;      // stays inside the bump's wall, which stops 3 short of the riser

/* [Chute, mm] */
chute_w = 44.76;   // between the ribs: the inside of the chute cover that is on the printer today
throat = 42;       // at the door: the printer's own chute opening is 46 x 42
recess = 20;       // the pill's bottom line down to the door
mouth = 76;        // the recess at the pill's floor: shoulders slope from here down to the throat
lead = 3;          // straight throat above the door
smooth = 5;        // radius where floor meets slope and slope meets throat
open = 61.7;       // above the pill's wall, each rib is open to the plenum for air to cross
slat = [14, 22, 1.3]; // the one fin in each opening: run across, foot above the floor, thickness up the rib (two lines
                   // square to the fin). It leans 45 degrees down into the chute

/* [Door, mm: clearances are pencil] */
door_t = 2;
door_gap = 0.3;    // each face and each edge
groove = 2;        // how far the door runs into each side wall
foot_wall = 4.4;   // side walls at the door: groove plus one wall
stub = 12;         // U-section left below the door for whatever hangs there
lip = [22, 6, 3];  // the door's pull, which also stops it against the face

/* [Proud outlets, mm: 1503481's duct outlet] */
outlet = [63.0, 48.0, 1.85]; // outside across, outside out from the face's back, wall: as 1503481's duct, so the risers still slide over
outlet_top = 80;   // the outlet's mouth, y: as 1503481's duct
hood_low = -30;    // the hood's outer wall reaches down to here; below it the hood slopes back to the port's edge

/* [Outlet brackets, mm: pencil] */
shoulder = 50.6;   // the outline raised flat to the pill's top line, out to this far each side of a port centre: flush with the pill's ends
slot_z = 3;        // the slot in the raised top stops this far from the rim and from the face
plate_t = 3;       // the bracket's floor, flat on the raised top: the outlet's own footprint, 63 x 48
screw_dx = 26.5;   // two M3 screws inside the outlet, each side of the port centre, driven down its mouth: outside it,
                   // the chute's cover leaves 3 between itself and the right outlet
screw_hole = 3.6;  // through the floor: printed holes run small
pilot = 2.6;       // in the shell's pad, for an M3 self-tapping screw
boss = "web";      // [web, corbel, round] web: each screw's pad and the lip's side gusset one web, pad[1] deep under the top
                   // from the lip to the outlet's back, its face over the window at 45 degrees; corbel: the screw's boss a 6-wide block, pilot right through, its back face at 45 degrees down
                   // to the back's plane, and on the bracket a 45 degree corbel under each screw's floor tab: grown from the wall, no fins;
                   // round: the 6 round boss hanging 12, pilot blind, on breakaway fins (printed 2026-12-08)
pad = [6, 12];     // the screw's boss under the raised top: round, across; down
gusset = 13;       // each screw's corner: a triangle, this along the side wall and along the front wall, in the bracket's floor and the
                   // shell's top; under it on the bracket a gusset narrowing at 45 degrees into the corner, on the shell a boss 12 down
long_tri = true;   // cutaway corbel only: the shell's corner triangle runs its side leg on to the window, no strip beside it;
                   // false builds the short triangle and strip of before 2026-12-09

/* [Cutaway outlets, mm: pencil] */
joint = "friction_lip";   // [lap, lip, friction, friction_lip] friction: the box's walls fitted into the window, line on line, through the back only, held by the two top screws, welded if wanted; friction_lip: the same and a thin lip round the window inside, a stop; lap: a flange round the box lies on the back, screwed through it into bosses inside;
                   // lip: the box's walls pass through the window to an inside lip round it, screwed through or solvent welded
win_h = 30;        // the box's inside, down from the back's upper edge
lap = [9, 3];      // the flange: out from the box's walls, thick
lap_boss = 8;      // each boss inside the back, under a flange screw
in_lip = [3, 6];   // the inside lip: thick, in from the back's inner face
lip_gap = 0.3;     // between the box's walls and the lip
thin_lip = [1.2, 3]; // friction_lip: the lip, thick and in from the back's inner face
top_fillet = 4;    // cutaway: inside fillet where the raised top meets the back, beside each window: the bracket's shelf; 0 drops it
side_gusset = [15, thin_lip[0]]; // lip: a gusset each side of the box, in line with the lip's side: up the raised top from the back, thick
                   // (inner face flush with the lip's); its face 45 degrees from there down into the lip's open end; 0 drops it
joint_y = [5, 7];  // the joint's screws, each side: up from the box's inside bottom, down from the back's upper edge
over = 0;          // the box's outside past the window, each side and the bottom: 0 is line on line; +0.1 is the bracket
                   // printed a hair over and sanded down to a close friction fit (owner, 2026-12-08)

ramp = true;       // cutaway: the box's bottom-front corner at 45 degrees, for printing mouth down (bracket())
ramp_a = 48;       // ramp: the box floor an even wall at this angle off the back's plane, from the lip's open end to the front
                   // wall; outside, a step flush with the shell's back. Steeper lands the floor above the outlet's floor (asserted)
ramp_r = 3;        // ramp: the fillet in the corner between the step and the floor's outside face
mouth_ch = 0.6;    // a chamfer round the outlet mouth's outer edge: against elephant foot, and a lead-in for the risers

/* [Test plate and breakaway fins, mm: pencil, RUNBOOK Breakaway fins] */
plate_m = 10;      // the shell kept past the window's lip
fin_t = 1.0;       // two lines
fin_gap = 0.2;     // a fin's top to the underside it holds: one layer, ASA
fin_rib = 0.5;     // a rib's width along the fin, one layer tall across the gap
fin_foot = [0.6, 2.8]; // the fin's foot on the bed: high, out each side

/* [Gauge, mm: the friction joint only] */
gauge_m = 10;      // the back kept round the window's lip
gauge_out = 6;     // the gauge box runs this far out past the back
strap = [3, 4];    // a bar across the gauge box's open top, its outer end: stands in for the outlet that ties the walls
tab = [10, 6, 1.2]; // the +0.1 box's mark, flat on the bed beside one wall: across, out, thick

/* [Magnets, mm: pencil] */
mag_d = 6.2;       // 6 mm magnets (owner, 2026-12-07); thickness pencil, 3
mag_h = 3.2;
mag_seat = "ear"; // [corbel, ear, column] corbel: a short seat at the panel face inside the wall, a 45 degree corbel under it
                   // into the wall; ear: the same outside the rim, as 1503481 does; column: the full-depth post, face to panel
mag_wall = 1.2;    // round the pocket, and under it
mag_boss = mag_d + 2 * mag_wall;

/* [Port-centre posts, mm: pencil] */
post_d = 24;       // a solid post at each port centre, face to panel, in the fan hub's shadow
post_gap = 0.3;    // the post stops short of the panel: the rim stays the one clamp surface
pin_d = [2.7, 2.4]; // a pin into the hole at the grille's centre (base, tip): 1503481's magnet body uses about 2.7;
pin_h = 3;         // the hole's size is unread. It only locates; a pin too fat is trimmed with a knife
post_mag = 6.7;    // the post's magnet sits this far out from the pin, away from the chute

/* [Hidden] */
$fn = 96;
e = 0.01;
cx = (ear[0][0] + ear[1][0]) / 2;            // chute centre: midway between the screws
y_b = -pill_d / 2;                           // the pill's bottom line
y_door = y_b - recess;                       // the slot's upper face
slot_t = door_t + 2 * door_gap;
y_end = y_door - slot_t - stub;
top = bump[2] - W;
y_f = y_b + W;                               // the pill floor's top
rib_y = y_f + open;                          // the solid rib's foot, where the top slat stands
// centre and the outward normal; inside, the pocket stands 0.6 clear of the wall's inner face; an ear touches the outer face
mag_in = mag_seat == "ear" ? -mag_d/2 - 0.6 : W + mag_d/2 + 0.6;
MAG_N = [[-1, 0], [1, 0], [0, 1], [0, -1]];
MAG_C = [[-pill_d/2 - port_x, 0], [pill_d/2 + port_x, 0], [-40, pill_d/2], [-40, -pill_d/2]];   // on the outline
MAGS = [for (i = [0 : 3]) MAG_C[i] - mag_in * MAG_N[i]];
brk = outlets == "bracket" || outlets == "cutaway";
cut = outlets == "cutaway";
SAND = "#d9c08a"; TEAL = "#7fd1c7"; GREY = "#8b95a5"; DARK = "#3a3f47"; INK = "#f2f2f2";

module outline2d() offset(r = -2) offset(r = 2) union() {            // stadium plus the bump, inside corner filleted
    hull() for (s = [-1, 1]) translate([s * port_x, 0]) circle(d = pill_d);
    translate([bump[0] + 6, 0]) offset(r = 6) square([bump[1] - bump[0] - 12, bump[2] - 6]);
    if (brk) for (s = [-1, 1]) translate([sh_x(s)[0], 0]) offset(r = 6) offset(delta = -6) square([sh_x(s)[1] - sh_x(s)[0], pill_d/2]);
}
// the raised top over a port, x from and to: the right one starts clear of the chute's rib
function sh_x(s) = s > 0 ? [cx + chute_w/2 + W + 0.7, port_x + shoulder] : [-port_x - shoulder, -port_x + shoulder];

function side(s, air) = concat(                                      // one side of the waste's path, top to bottom
    [[cx + s * chute_w/2, top]],
    air ? [[cx + s * chute_w/2, y_f + air], [cx + s * (mouth/2 + air), y_f + air], [cx + s * (mouth/2 + air), y_f]] : [[cx + s * chute_w/2, y_f]],
    [[cx + s * mouth/2, y_f], [cx + s * throat/2, y_door + lead], [cx + s * throat/2, y_end - 20]]);
function path(air) = concat(side(1, air), [for (i = [len(side(-1, air)) - 1 : -1 : 0]) side(-1, air)[i]]);
// the cut runs out along the floor's top (through air) so the floor rounds over into the slope
module void2d() offset(r = smooth) offset(r = -2 * smooth) offset(r = smooth) polygon(path(2 * smooth + 2));
module foot2d() intersection() {
    offset(r = foot_wall) polygon(path(0));
    translate([cx - 60, y_end]) square([120, y_b + W - y_end]);
}
module footprint2d() { outline2d(); foot2d(); }
module walls2d() difference() {
    union() {
        difference() { outline2d(); offset(delta = -W) outline2d(); }
        for (s = [-1, 1]) {                                                                               // chute ribs
            xi = cx + s * chute_w/2; xo = xi + s * slat[0];
            let(y = y_f + slat[1])
                polygon([[xi, y], [xi, y + slat[2]], [xo, y + slat[2] + slat[0]], [xo, y + slat[0]]]);
            translate([min(xi, xi + s * W), rib_y]) square([W, top - rib_y + e]);
        }
        foot2d();
        for (p = ear) translate(p) circle(d = boss_d);
        if (mag_seat == "column") for (p = MAGS) translate(p) circle(d = mag_boss);
    }
    void2d();
}
module posts() for (s = [-1, 1]) translate([s * port_x, 0, 0]) {          // port-centre posts, each with its pin
    translate([0, 0, post_gap]) cylinder(d = post_d, h = D - post_gap - e);
    translate([0, 0, -pin_h]) cylinder(d1 = pin_d[1], d2 = pin_d[0], h = pin_h + post_gap + e);
}

// A hood on the face over each port: the port's circle at the face, hulled to 1503481's outlet box standing out from it,
// open at the top. Its panel-side wall above the pill lies in the face's plane. The opening never reaches past the chute's rib.
module hood_outer(s) hull() {
    translate([s * port_x, 0, D - e]) cylinder(d = 90 + 2 * outlet[2], h = e);
    translate([s * port_x - outlet[0]/2, hood_low, D - W]) cube([outlet[0], outlet_top - hood_low, outlet[1]]);
}
module hood_inner(s) intersection() {
    union() {
        hull() {
            translate([s * port_x, 0, D - e]) cylinder(d = 90, h = 2 * e);
            translate([s * port_x - outlet[0]/2 + outlet[2], hood_low + outlet[2], D])
                cube([outlet[0] - 2 * outlet[2], outlet_top - hood_low - outlet[2] + 1, outlet[1] - W - outlet[2]]);
        }
        translate([s * port_x, 0, D - W - 1]) cylinder(d = 90, h = W + 1 + e);   // through the face
    }
    x0 = s > 0 ? cx + chute_w/2 + W + 0.5 : -500; x1 = s > 0 ? 500 : cx - chute_w/2 - W - 0.5;
    translate([x0, -500, -1]) cube([x1 - x0, 1000, 500]);
}

// An outlet bracket: a flat plate lying on the raised top, two M3 screws down into the shell's pads, and 1503481's outlet
// (63 x 48 outside, 4 to 52 out from the panel, mouth at y 80) standing straight up from it, so the risers slide over as
// today. Air comes up through the slot and the plate's hole where the outlet overlies the shell; past the face the plate is
// the outlet's floor.
function screw_x(s) = [s * port_x - screw_dx, s * port_x + screw_dx];
oz = 4;            // the outlet's back, out from the panel: room for the riser's edge
wing_z = oz + outlet[2];                     // the front wall's inner face: wings and pads grow from it
screw_z = wing_z + outlet[0]/2 - outlet[2] - screw_dx;   // as far from the front wall as from the side: the screw sits in the corner
// the opening up from the shell into the outlet, both through the shell's top and the bracket's floor: the outlet's
// inside, as far as the slot runs, less the two pads
// side: the corner triangle's leg along the side wall; the shell's runs on past the window, so no strip is left beside it
module opening(s, y, h, z1 = cut ? D + 1 : D - slot_z, side = gusset) difference() {
    g = outlet[2];
    translate([s * port_x - outlet[0]/2 + g, y, max(slot_z, oz + g)]) cube([outlet[0] - 2 * g, h, z1 - max(slot_z, oz + g)]);
    for (x = screw_x(s)) corner_tri(s, x, gusset, y - 1, h + 2, side);
}
// The cutaway: under each outlet a window in the back, and the bracket a box over it, open to the window and up into
// the outlet, no floor past the back. lap: the window is the box's inside, and a flange round its three sides lies on
// the back; lip: the window is the box's outside, and its walls pass through to an inside lip round the window.
yt = pill_d/2;                               // the back's upper edge
ybi = yt - win_h;                            // the box's inside bottom
zf = oz + outlet[1];                         // the outlet's front
friction = joint == "friction" || joint == "friction_lip";
lipd = joint == "friction_lip" ? thin_lip : friction ? [0, 0] : in_lip;   // the lip drawn, thick and in
gap = friction ? 0 : lip_gap;
z_in = D - W - lipd[1];                    // lip: where the box's walls and the lip end, inside the shell
lap_j = joint == "lap";
function ox(s) = s * port_x - outlet[0]/2;
function joint_x(s) = lap_j ? [ox(s) - lap[0]/2, ox(s) + outlet[0] + lap[0]/2] : [ox(s), ox(s) + outlet[0]];
joint_ys = [ybi + joint_y[0], yt - joint_y[1]];
lip_z = D - W - lipd[1]/2;
module window(s) difference() {
    g = lap_j ? outlet[2] : -gap;
    b = lap_j ? ybi : ybi - outlet[2] - gap;
    translate([ox(s) + g, b, D - W - 1]) cube([outlet[0] - 2 * g, yt + 1 - b, W + 2]);
    if (lap_j) for (x = screw_x(s)) let(w = pad[0] + (lap_j ? 1 : 0))              // the pads stay; lap: out to the edge
        translate([x - pad[0]/2 - (lap_j && x < s * port_x ? 1 : 0), yt - pad[1], wing_z]) cube([w, pad[1] + 2, D]);
}
module lip_ring(s) difference() {
    o = gap + lipd[0]; b = ybi - outlet[2] - o;
    translate([ox(s) - o, b, z_in]) cube([outlet[0] + 2 * o, yt - e - b, lipd[1] + e]);
    translate([ox(s) - gap, b + lipd[0], z_in - 1]) cube([outlet[0] + 2 * gap, yt, lipd[1] + 2]);
}
// the raised top's root at the back, inside, beside the window: a fillet out to the lip's sides, kept within the walls
module top_fillet(s) if (top_fillet > 0) let(f = top_fillet, y = yt - W, z = D - W, o = gap + lipd[0])
    intersection() {
        for (r = [[sh_x(s)[0], ox(s) - o + e], [ox(s) + outlet[0] + o - e, sh_x(s)[1]]]) along(r[0], r[1] - r[0])
            difference() { translate([y - f, z - f]) square([f + e, f + e]); translate([y - f, z - f]) circle(r = f, $fn = 48); }
        linear_extrude(D) offset(delta = -W + e) outline2d();
    }
// the lip's sides carried up the raised top as one web: from side_gusset[0] up the top wall, 45 degrees down to the lip
module side_gussets(s) if (side_gusset[0] > 0) let(h = side_gusset[0], t = side_gusset[1], y = yt - W + e, z = D - W + e)
    for (x = [ox(s) - gap - t, ox(s) + outlet[0] + gap]) along(x, t)
        polygon([[y, z], [y, z - h], [y - (h - lipd[1]) - 1, z_in + 1], [y - (h - lipd[1]) - 1, z]]);   // the face runs 1 on into the lip
// ramp: the box's floor an even wall at ramp_a from the lip's open end up to the front wall, the bottom's outside kept flat
// through back and lip for the friction fit and stepped up, filleted, at the shell's back; the lip walls' ends cut at 45:
// mouth down, nothing flat overhead
module bracket(s, ov = over) color(TEAL) {
    g = outlet[2]; yb = ybi - g - ov; r = g * sqrt(2);
    difference() {
        union() {
            bracket_body(s, ov);
            if (cut && ramp && friction) ramp_fill(s, ov);
        }
        if (cut && ramp && friction) {
            along(ox(s) - ov - 1, outlet[0] + 2 * ov + 2) ramp_cut2d(yb);
            along(ox(s) - ov - 1, outlet[0] + 2 * ov + 2) let(y = yt - W - gap, t = D - W + 0.02)
                polygon([[y, t], [y + 1, t], [y + 1, z_in - 1], [y - (t - z_in + 1), z_in - 1]]);
        }
        if (mouth_ch > 0) difference() {
            translate([ox(s) - 1, outlet_top - mouth_ch, oz - 1]) cube([outlet[0] + 2, mouth_ch + 1, outlet[1] + 2]);
            hull() {
                translate([ox(s), outlet_top - mouth_ch - e, oz]) cube([outlet[0], e, outlet[1]]);
                translate([ox(s) + mouth_ch, outlet_top - e, oz + mouth_ch]) cube([outlet[0] - 2 * mouth_ch, 2 * e, outlet[1] - 2 * mouth_ch]);
            }
        }
    }
    if (boss != "round") difference() {
        for (x = screw_x(s)) wing_gusset(s, x);
        for (x = screw_x(s)) translate([x, pill_d/2 + plate_t - 1, screw_z]) rotate([-90, 0, 0]) cylinder(d = cbore, h = 20);
    }
}
// the ramp's faces, y at z: inside from the lip's open end; outside a wall's thickness below it
function ramp_iy(z) = ybi + (z - z_in) * tan(ramp_a);
function ramp_oy(z) = ramp_iy(z) - outlet[2] / cos(ramp_a);
// solid under the inside face, unioned before the cut so the outside is one face
module ramp_fill(s, ov) let(yb = ybi - outlet[2] - ov, zc = zf - outlet[2])
    along(ox(s) - ov, outlet[0] + 2 * ov) polygon([[yb + e, z_in], [ybi - e, z_in], [ramp_iy(zc + 0.5), zc + 0.5], [yb + e, zc + 0.5]]);
// what the cut takes, in (y, z): below the outside face from the step at the shell's back out past the front wall, its
// inside corner at the step rounded by ramp_r
module ramp_cut2d(yb) let(t = ramp_a, C = [ramp_oy(D), D], d1 = [-1, 0], d2 = [sin(t), cos(t)], n = [cos(t), -sin(t)],
        h = (90 + t) / 2, b = (d1 + d2) / norm(d1 + d2), tl = ramp_r / tan(h), ctr = C + b * ramp_r / sin(h)) {
    assert(C[0] > yb, "ramp: no step at the shell's back; steepen ramp_a");
    assert(ramp_iy(zf - outlet[2]) <= yt + e, "ramp: the floor lands above the outlet's floor; ease ramp_a");
    difference() {
        polygon([[yb - 2, D], C, [ramp_oy(zf + 1), zf + 1], [yb - 2, zf + 1]]);
        if (ramp_r > 0) difference() {
            polygon([C + d1 * tl, C + d1 * tl - [0, 1], C - b, C + d2 * tl + n, C + d2 * tl]);
            translate(ctr) circle(r = ramp_r);
        }
    }
}
function ramp_y(yb) = yb + (zf - D) * tan(ramp_out);   // where the ramp's outside face meets the front wall
// the shell's corner triangle: cutaway, its side leg runs on to the window and 0.5 past it, so no strip is left beside it
// and its tip ends inside what the window cuts away, never on that face (a tip on the face leaves slivers the mesh cannot
// close); with no window, legs gusset each way
function shell_side_leg() = cut && long_tri ? D - W - 1 - wing_z + 0.5 : gusset;
// the corner nearest screw x, inside the outlet's side and front walls: a right triangle, legs L (Ls along the side), from y0 up h
module corner_tri(s, x, L, y0, h, Ls) let(Ls = is_undef(Ls) ? L : Ls, k = x > s * port_x ? 1 : -1, w = (k > 0 ? ox(s) + outlet[0] - outlet[2] : ox(s) + outlet[2]) + k * e, z = wing_z - e)
    translate([0, y0, 0]) rotate([-90, 0, 0]) linear_extrude(h) polygon([[w, -z], [w - k * (L + e), -z], [w, -z - Ls - e]]);
// the bracket's screw gusset: under the floor's corner (mouth side) narrowing at 45 degrees into the corner; a counterbore
// for the pan head through it leaves the floor as the seat
cbore = 6.4;
module wing_gusset(s, x) let(y = pill_d/2 + plate_t) hull() {
    corner_tri(s, x, gusset, y - e, e);
    corner_tri(s, x, 0.9, y + (gusset - 0.9) / sqrt(2), e);   // ends two lines wide in the corner
}
// the shell's boss: the corner triangle hanging from the top, its underside as printed (back down) cut at 45 degrees from the
// top wall down to one line past the pilot, so it grows from the wall; printed, its long face is 45 degrees too
module shell_boss(s, x) let(lt = cut && long_tri, k = x > s * port_x ? 1 : -1, o = lt ? e : 0, Ls = shell_side_leg(), w = (k > 0 ? ox(s) + outlet[0] - outlet[2] : ox(s) + outlet[2]) + k * o,
        L = gusset + 2 * o, d = L - (screw_z + pilot/2 + 0.9 - wing_z + o), yi = pill_d/2 - W, z0 = wing_z - o) hull() {
    if (lt) corner_tri(s, x, gusset, yi, W/2, Ls);   // the very triangle opening() leaves, half into the top: no face on the top's own
    else translate([0, yi, 0]) rotate([-90, 0, 0]) linear_extrude(W) polygon([[w, -z0], [w - k * L, -z0], [w, -z0 - Ls]]);
    translate([0, yi - d, 0]) rotate([-90, 0, 0]) linear_extrude(e)
        polygon([[w, -z0], [w - k * L, -z0], [w - k * d, -z0 - L + d], [w, -z0 - L + d]]);
}
// web: the screw's pad and the lip's side gusset as one plate hanging pad[1] under the top, seen from the side a trapezoid:
// from its outer face, in line with the lip's, in past the pilot; on the lip, then 45 degrees in over the window
module screw_web(s, x) let(k = x > s * port_x ? 1 : -1, wall = k > 0 ? ox(s) + outlet[0] + gap : ox(s) - gap,
        t = lipd[0], ui = abs(x - wall) + t + pad[0]/2, y0 = yt - W - pad[1])
    translate([wall + k * t, y0, 0]) rotate([-90, 0, 0]) linear_extrude(pad[1] + W/2)
        polygon([for (p = [[0, z_in + e], [t - 0.2, z_in + e], [ui, z_in + e - (ui - t + 0.2)], [ui, oz], [0, oz]]) [-k * p[0], -p[1]]]);
module along(x0, w) translate([x0, 0, 0]) rotate([90, 0, 90]) linear_extrude(w) children();   // a (y, z) profile run along x
module bracket_body(s, ov) {
    y0 = pill_d/2; g = outlet[2];
    difference() {
        union() {
            translate([ox(s), y0, oz]) cube([outlet[0], outlet_top - y0, outlet[1]]);
            if (cut) translate([ox(s) - ov, ybi - g - ov, D - (lap_j ? 0 : W)]) cube([outlet[0] + 2 * ov, yt - ybi + g + ov + e, zf - D + (lap_j ? 0 : W)]);
            if (cut && lap_j) translate([ox(s) - lap[0], ybi - g - lap[0], D]) cube([outlet[0] + 2 * lap[0], yt - ybi + g + lap[0], lap[1]]);
            if (cut && !lap_j) translate([ox(s) - ov, ybi - g - ov, z_in]) cube([outlet[0] + 2 * ov, yt - W - gap - ybi + g + ov, lipd[1] + e]);
        }
        translate([ox(s) + g, y0 + plate_t, oz + g]) cube([outlet[0] - 2 * g, outlet_top, outlet[1] - 2 * g]);
        opening(s, y0 - 1, plate_t + 2, cut ? D + 1 : D - slot_z);
        for (x = screw_x(s)) translate([x, y0 - 1, screw_z]) rotate([-90, 0, 0]) cylinder(d = screw_hole, h = plate_t + 2);
        if (cut) {
            translate([ox(s) + g, ybi, z_in - 1]) cube([outlet[0] - 2 * g, yt - ybi + e, zf - g - z_in + 1]);   // the box, open at the back
            translate([ox(s) + g, yt - 1, D]) cube([outlet[0] - 2 * g, outlet_top, zf - g - D]);                // and up into the outlet
            if (!friction) for (x = joint_x(s), y = joint_ys)
                if (lap_j) translate([x, y, D - 1]) cylinder(d = screw_hole, h = lap[1] + 2);
                else translate([x - 1 - (x > ox(s) ? g : 0), y, lip_z]) rotate([0, 90, 0]) cylinder(d = screw_hole, h = g + 2);
        }
    }
}

module shell() color(SAND) difference() {
    shell_body();
    if (brk && boss != "round") for (s = [-1, 1], x = screw_x(s)) translate([x, pill_d/2 + 1, screw_z]) rotate([90, 0, 0]) cylinder(d = pilot, h = pad[1] + 2);
}
// a magnet seat at the panel face, held by a 45 degree corbel that runs into the wall (inside) or up the rim (ear):
// the seat's disc slid along the normal toward the wall as it drops, clipped to the wall's side it hangs on
module mag_seats() for (i = [0 : 3]) {
    n = MAG_N[i] * (mag_seat == "ear" ? -1 : 1);
    t = mag_h + mag_wall;
    run = mag_boss + W;
    intersection() {
        hull() {
            translate(MAGS[i]) cylinder(d = mag_boss, h = t);
            translate(concat(MAGS[i] + run * n, [t + run - e])) cylinder(d = mag_boss, h = e);
        }
        if (mag_seat == "ear") linear_extrude(D) difference() { offset(delta = 20) outline2d(); offset(delta = -W / 2) outline2d(); }
        else linear_extrude(D) offset(delta = -W / 2) outline2d();
    }
}
// the shell less its screw pilots; the corbel bosses go on after the opening is cut, so the cut leaves them whole, and
// the window trims them as it does the shell
module shell_body() union() {
    shell_cut();
    if (brk && boss != "round") difference() {   // trimmed by the window, and clear of the bracket where it drops in beside it
        // under the top, flush with the opening's front face and 1 um shy of its side face: flush or overlapping, the
        // friction_lip shell keeps slivers there that do not close; 1 um is no step a printer can lay
        if (boss == "web") for (s = [-1, 1], x = screw_x(s)) screw_web(s, x);
        else for (s = [-1, 1], x = screw_x(s)) if (cut && long_tri) intersection() {
            shell_boss(s, x);
            translate([ox(s) + outlet[2] + 0.001, 0, wing_z]) cube([outlet[0] - 2 * outlet[2] - 0.002, pill_d, D]);
        } else shell_boss(s, x);
        if (cut && long_tri) for (s = [-1, 1]) { window(s); bracket(s); }
    }
}
module shell_cut() difference() {
    union() {
        linear_extrude(D) walls2d();
        translate([0, 0, D - W]) linear_extrude(W) footprint2d();
        if (posts_on) posts();
        if (mag_seat != "column") mag_seats();
        if (brk) for (s = [-1, 1], x = screw_x(s))
            if (boss == "round") translate([x, pill_d/2, screw_z]) rotate([90, 0, 0]) cylinder(d = pad[0], h = pad[1]);   // walls round the pilot, no solid block
        if (cut) for (s = [-1, 1]) if (lap_j) for (x = joint_x(s), y = joint_ys) translate([x, y, D - W - lap_boss]) cylinder(d = boss_d, h = lap_boss + e);
                                   else if (lipd[1] > 0) { lip_ring(s); if (boss != "web" || !friction) side_gussets(s); }
        if (cut) for (s = [-1, 1]) top_fillet(s);
        if (outlets == "proud") for (s = [-1, 1]) hood_outer(s);
    }
    if (outlets == "proud") for (s = [-1, 1]) hood_inner(s);
    if (cut) for (s = [-1, 1]) {
        window(s);
        if (!friction) for (x = joint_x(s), y = joint_ys)
            if (lap_j) translate([x, y, D - W - lap_boss + 1.5]) cylinder(d = pilot, h = lap_boss + W);
            else translate([x > ox(s) ? x + gap - e : x - gap - lipd[0] - 1, y, lip_z]) rotate([0, 90, 0]) cylinder(d = pilot, h = lipd[0] + 1 + e);
    }
    if (brk) for (s = [-1, 1]) {
        opening(s, pill_d/2 - W - 1, W + 2, side = boss != "round" ? shell_side_leg() : gusset);
        if (boss == "round") for (x = screw_x(s)) translate([x, pill_d/2 + 1, screw_z]) rotate([90, 0, 0]) cylinder(d = pilot, h = pad[1] - 2 + 1);   // corbel: shell() bores it
    }
    translate([cx - throat/2 - groove, y_door - slot_t, -1]) cube([throat + 2 * groove, slot_t, D + 2]);   // door slot and grooves
    for (p = ear) translate([p[0], p[1], -1]) cylinder(d = screw_d, h = D + 2);
    for (p = MAGS) translate([p[0], p[1], -e]) cylinder(d = mag_d, h = mag_h);
    if (posts_on) for (s = [-1, 1]) translate([s * (port_x + post_mag), 0, post_gap - e]) cylinder(d = mag_d, h = mag_h);
    if (outlets == "inside") for (s = [-1, 1]) translate([s * port_x - 31.7, 30, -1]) cube([63.4, 30, 4 + outlet[1] + 1.2 >= D - W ? D + 2 : D - 2.8]);                     // outlet notches, open to the rim
}

module door() color(TEAL) translate([0, 0, door_pull]) {
    w = throat + 2 * (groove - door_gap);
    translate([cx - w/2, y_door - slot_t + door_gap, 0.5]) cube([w, door_t, D + door_gap + lip[2] - 0.5]);
    translate([cx - lip[0]/2, y_door - door_gap - door_t - lip[1], D + door_gap]) cube([lip[0], lip[1] + door_t, lip[2]]);
}

// Stand-ins, for the picture only: the back panel with its two ports and chute hole, and the two outlet sleeves
// (63.0 x 48.0 outside, as on the printer today; how they join the shell is not drawn yet).
module panel_standin() color(DARK) translate([0, 0, -3]) linear_extrude(3) difference() {   // outline is a guess: only its ports and chute hole are from the mesh
    translate([-200, -140]) square([400, 290]);
    for (s = [-1, 1]) translate([s * port_x, 0]) difference() { circle(d = 90); circle(d = 30); }  // grille: a hub to hold
    for (s = [-1, 1]) translate([s * port_x, 0]) circle(d = 3.2);                                 // its centre hole, size a guess
    translate([17.5, 43]) square([46, 42]);                                                      // as 1503481s chute box meets the panel
}
module outlet_standin(s) color(GREY) translate([s * port_x, 80, 28]) rotate([90, 0, 0]) linear_extrude(46) difference() {
    offset(r = 4) square([55, 40], center = true);
    offset(r = 2.5) square([54.3, 39.3], center = true);
}
module standins() { panel_standin(); if (outlets == "inside") for (s = [-1, 1]) outlet_standin(s); }

// Section through the foot at mid depth, seen from behind, with its dimensions.
module dim(a, b, off, txt) {
    v = b - a; n = [-v[1], v[0]] / norm(v); up = abs(v[1]) > abs(v[0]);
    for (p = [a, b]) hull() { translate(p + n * (off - 1.5)) circle(0.12); translate(p + n * (off + 1.5)) circle(0.12); }
    hull() { translate(a + n * off) circle(0.15); translate(b + n * off) circle(0.15); }
    translate((a + b) / 2 + n * off + (up ? [2, 0] : [0, 2.6]))
        text(txt, size = 2.8, halign = up ? "left" : "center", valign = "center", font = "DejaVu Sans:style=Bold");
}
module section() {
    color(SAND) linear_extrude(0.5) projection(cut = true) translate([0, 0, -D/2]) shell();
    color(TEAL) linear_extrude(0.7) projection(cut = true) translate([0, 0, -D/2]) door();
    color(INK) translate([0, 0, 1]) linear_extrude(0.2) {
        dim([cx - chute_w/2, -31], [cx + chute_w/2, -31], 0, str(chute_w, " between ribs"));
        dim([cx - mouth/2, y_f + 4], [cx + mouth/2, y_f + 4], 0, str(mouth, " mouth"));
        translate([cx + 42, -16]) text(str("one fin a side: ", slat[0], " run, ", slat[2], " thick"), size = 2.8, valign = "center", font = "DejaVu Sans:style=Bold");
        dim([cx - throat/2, y_door + 3], [cx + throat/2, y_door + 3], 0, str(throat, " throat"));
        dim([cx + 50, y_door], [cx + 50, y_b], 0, str(recess, " recess: pill line to door"));
        dim([cx + 50, y_end], [cx + 50, y_door - slot_t], 0, str(stub, " stub"));
        dim([cx - foot_wall - throat/2, y_end - 4], [cx + foot_wall + throat/2, y_end - 4], 0, str(throat + 2 * foot_wall, " outside"));
        translate([cx - 30, y_door - slot_t/2]) text(str("door ", door_t, " in a ", slot_t, " slot, ", groove, " into each wall"), size = 2.8, halign = "right", valign = "center", font = "DejaVu Sans:style=Bold");
        translate([cx - 46, y_b + 5]) text("pill's bottom line", size = 2.8, halign = "right", font = "DejaVu Sans:style=Bold");
    }
}

// The gauge: the left outlet's joint only (the right's is the same, moved), cut out of the parts that print.
//   window: the back round the window, with its lip and the top wall's stub, as the shell prints: back on the bed, lip up.
//   box: the box's three walls through the back and the lip, and gauge_out past it, outer end on the bed, the inserting
//   end up and crisp; a strap across its open top at that end stands in for the outlet that ties the walls.
module gauge_window() let(s = -1, o = lipd[0] + gauge_m, b = ybi - outlet[2] - o)
    translate([0, 0, D]) rotate([180, 0, 0]) intersection() {
        shell();
        difference() {
            translate([ox(s) - o, b, z_in]) cube([outlet[0] + 2 * o, yt - b, D - z_in + 1]);
            translate([ox(s), yt - W - e, z_in - 2]) cube([outlet[0], W + 1, D]);   // the top wall's stub over the window
        }
    }
module gauge_box(ov) let(s = -1, z1 = D + gauge_out)
    rotate([0, 180, 0]) translate([0, 0, -z1]) {
        intersection() {
            bracket(s, ov);
            union() {                                    // the walls, and above the back's edge only the strap's height
                translate([ox(s) - 1, ybi - outlet[2] - 1, z_in - 1]) cube([outlet[0] + 2, yt - e - ybi + outlet[2] + 1, z1 - z_in + 1]);
                translate([ox(s) - 1, yt - 1, z1 - strap[1]]) cube([outlet[0] + 2, strap[0] + 1, strap[1]]);
            }
        }
        translate([ox(s) - ov, yt, z1 - strap[1]]) cube([outlet[0] + 2 * ov, strap[0] + e, strap[1]]);
        if (ov > 0) translate([ox(s) - ov - tab[0] + e, ybi, z1 - tab[2]]) cube([tab[0], tab[1], tab[2]]);
    }
// the plate, front to back then left to right: window; box at size, box +0.1
module gauge() {
    translate([105, 50.6 - 45, 0]) gauge_window();
    for (k = [0, 1]) let(ov = k ? 0.1 : 0) translate([-40 + 80 * k - 105, 6 - (ybi - outlet[2] - ov), 0]) gauge_box(ov);
}
// A cutaway bracket as it prints: the outlet's front face on the bed, every wall upright; the outlet's back wall is the
// one roof, to weigh at the print stage.
module bracket_print(s) translate([0, 0, outlet_top]) rotate([-90, 0, 0]) translate([-s * port_x, 0, 0]) bracket(s);   // mouth down

// The test plate: the left outlet's full bracket and the shell cut out round its window, each as it prints, with the
// breakaway fins under what is still flat overhead. Mates and fits as the full parts do; the right outlet is the same, moved.
//   shell piece: back on the bed, as the shell prints: back, window, lip, the raised top and both screw bosses.
//   bracket: mouth on the bed, so the risers' faces stand upright; ramp and chamfers as bracket() draws them.
// A fin: a thin wall on a foot, along x (a = 0) or y (a = 90) from p for l, its top a gap under the part; ribs one layer
// tall across the gap every ~5, trimmed 0.03 short of the part so the two stay separate objects.
module fin(p, l, a, top) translate(p) rotate(a) {
    translate([0, -fin_t/2, 0]) cube([l, fin_t, top]);
    translate([0, -fin_t/2 - fin_foot[1], 0]) cube([l, fin_t + 2 * fin_foot[1], fin_foot[0]]);
    n = max(2, round(l / 5));
    difference() {
        for (i = [0 : n]) translate([min(i * l / n, l - fin_rib), -fin_t/2, top - 0.3]) cube([fin_rib, fin_t, fin_gap + 0.8]);
        for (d = [[0, 0], [0.03, 0], [-0.03, 0], [0, 0.03], [0, -0.03]]) rotate(-a) translate(-p) translate([d[0], d[1], -0.03]) children();   // and 0.03 clear beside it
    }
}
module test_shell(s = -1) translate([0, 0, D]) rotate([180, 0, 0]) let(o = lipd[0] + plate_m, b = ybi - outlet[2] - o)
    intersection() { shell(); translate([ox(s) - o, b, -1]) cube([outlet[0] + 2 * o, yt - b, D + 2]); }
module test_shell_fins(s = -1) let(zr = D - max(slot_z, oz + outlet[2]), zb = D - screw_z - pad[0]/2, zt = W + 1, xs = screw_x(s)) {
    // the rim strip over the top's opening: one fin along it in the slot, the pads 0.35 clear at each end
    fin([xs[0] + pad[0]/2 + 0.35, -(yt - W/2)], xs[1] - xs[0] - pad[0] - 0.7, 0, zr - fin_gap) test_shell(s);
    if (boss == "round") for (x = xs) {    // each boss, and the top's tab beside its pad where the window cuts it, over the open window
        fin([x, -(yt - W - 0.85)], pad[1] - W - 0.85 - 0.6, 90, zb - fin_gap) test_shell(s);
        fin([x, -(yt - 0.3)], W + 0.55, 90, zt - fin_gap) test_shell(s);
    }
}
module test_bracket(s = -1) bracket_print(s);
module test_bracket_fins(s = -1) if (boss == "round") for (k = [-1, 1]) let(x = k * (screw_dx - pad[0]/2 + 0.6 + fin_t/2))   // under each screw's floor tab
    fin([x, wing_z + 0.6], D - wing_z - 1.2, 90, outlet_top - pill_d/2 - plate_t - fin_gap) test_bracket(s);
module test_plate() {
    translate([port_x, 29, 0]) { test_shell(); test_shell_fins(); }
    translate([82, -28, 0]) { test_bracket(); test_bracket_fins(); }
}

if (part == "test_plate") test_plate();
if (part == "gauge") gauge();
if (part == "plate") { translate([0, 0, D]) rotate([180, 0, 0]) shell(); translate([-cx, D/2 + 70, y_door - door_gap]) rotate([-90, 0, 0]) door(); }   // door beside the shell, clear of it
if (part == "mounted") rotate([90, 0, 0]) { shell(); door(); }
if (part == "assembly") rotate([90, 0, 0]) { shell(); door(); if (panel) standins(); }
if (part == "shell_mounted") rotate([90, 0, 0]) shell();
if (part == "door_mounted") rotate([90, 0, 0]) door();
if (part == "panel") rotate([90, 0, 0]) panel_standin();
if (part == "outlet_left") rotate([90, 0, 0]) outlet_standin(-1);
if (part == "outlet_right") rotate([90, 0, 0]) outlet_standin(1);
if (part == "bracket_left") rotate([90, 0, 0]) bracket(-1);
if (part == "bracket_right") rotate([90, 0, 0]) bracket(1);
if (part == "brackets_mounted") rotate([90, 0, 0]) { shell(); door(); bracket(-1); bracket(1); }
if (part == "brackets" && cut) for (s = [-1, 1]) translate([s * 40, 0, 0]) bracket_print(s);
if (part == "brackets" && !cut) for (s = [-1, 1]) translate([s * 40, 0, 0]) rotate([90, 0, 0]) translate([-s * port_x, -pill_d/2, -oz - outlet[1]/2]) bracket(s);  // as they print: plate on the bed, outlet up
if (part == "fit") { shell(); door(); }
if (part == "shell") translate([0, 0, D]) rotate([180, 0, 0]) shell();                // flat face on the bed, a turn about x
if (part == "door") translate([-cx, D/2, y_door - door_gap]) rotate([-90, 0, 0]) door();  // waste side on the bed, lip up
if (part == "section") section();
// the 3D comparison only: the right outlet's corner of the shell, and its bracket lifted straight up by `explode`
explode = 0;
module zoom_box() translate([port_x - 60, pill_d/2 - 50, -1]) cube([120, 50 + outlet_top + 1, 80]);
if (part == "zoom_shell") rotate([90, 0, 0]) translate([-port_x, -pill_d/2, 0]) intersection() { shell(); zoom_box(); }
// the joint cut through the right outlet's middle, flat: x out from the panel, y up
if (part == "joint_cut") for (m = [0, 1]) color(m ? TEAL : SAND) linear_extrude(m ? 1.1 : 1) projection(cut = true) rotate([0, 90, 0]) translate([-port_x, 0, 0]) if (m) bracket(1); else shell();
if (part == "zoom_bracket") rotate([90, 0, 0]) translate([-port_x, -pill_d/2 + explode, 0]) bracket(1);
