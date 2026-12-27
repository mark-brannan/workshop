// K2 Plus rear exhaust shell, shape B1, to scale. What was asked and what is measured: ../k2-plus-mods/rear-exhaust.md
// Frame as mounted: x across (seen from behind the printer), y up, z out from the back panel (z = 0).
//   shell: prints with its flat face (z = D) on the bed and its open side up; the printer's panel closes it.
//   door:  a flat plate slid in through the flat face on grooves below the recess at the chute's foot.
//   assembly (this file's default): both on a stand-in panel, as mounted, for the picture. Not a print.
// part-shell.scad and part-door.scad select the prints.
// parts: shell, door

// "plate" (the default build) is the two printed parts as they print, one object each; the printer's own panel
// is a stand-in for the pictures and the 3D view only, never in a 3MF.
part = "plate"; // [plate, mounted, assembly, shell, door, adapter, adapter_mounted, gauge, fit, section, shell_mounted, door_mounted, panel, bracket_left, bracket_right, brackets_mounted, brackets, joint_cut, test_plate, test_shell_mounted, vent_lid_left, vent_lid_right, vent_lids, vent_lid_left_print, bracket_print, vent_cut, vent_open]
door_pull = 0;     // mm the door is drawn out through the flat face
panel = true;      // the stand-in back panel
// Each outlet: the outline raised flat over its port, a window cut in the back under it, and a bracket screwed on the
// raised top carrying the outlet, a box with no floor over the window

/* [Gravity vent in each outlet: pencil, nothing printed or measured] */
vent = true;       // a balanced lid in each outlet: shut by its own weight, opened by the rear fans (owner, 2026-12-09: "C")
vent_pose = 0;     // degrees open, for the pictures; 0 is shut
vent_slide = 0;    // mm the lid is moved toward the panel-side wall, along its way in: for the pictures and the checks
vent_lift = 0;     // mm the lid is raised: for the pictures and the checks
vent_y = 55;       // the lid's underside, shut: the screw gussets' flat tops, where its long end rests; 0.4 over an M3 pan head on its seat
vent_t = 1;        // the lid
vent_gap = 0.4;    // the long side's top edge to each side wall and the panel-side wall; the narrow part to each boss
vent_tail_gap = 5; // the tail's end to the front wall: open at its stop the end stays 1 clear of the box's ramped floor
vent_pivot = [15, 3.5]; // the cones' axis: in from the front wall's inside (the wall away from the panel), and below the lid's
                   // underside; the long side runs back to the panel-side wall. 15 in is where the bar and its screws clear the ramp
vent_cone = [0.4, 2.4, 2]; // a cone point under each end of the lid, tips out at the side walls: tip radius, base radius, length (45 degrees)
vent_boss = [2.4, 1.2, 0.3]; // each cone's boss on its side wall: out from the wall, the least left round the groove's wide end,
                   // and its top below the lid's underside (it prints over air, so it stays clear of the lid)
vent_air = [0.05, 0.3]; // in each groove: under the cone on the V floor (drawn apart; it bears there), and over it, under the
                   // roof: the lid lifts this far and no further
vent_detent = [0.4, 1.5, 0.8]; // a ridge on each groove's floor the cone climbs to leave its home: high (more than the air over
                   // the cone, so a snap), its crest panel-side of home, its radius
vent_relief = 3.1; // the lid is narrow, between the bosses, from its tail to this far panel-side of the pivot
vent_run = 5;      // the cones' way in, panel-side of their home: a level run, open upward at its far end
vent_open = 65;    // where the lid's top lands on the stop strips, short of upright
vent_stop = [11.5, 15.5, 1.2]; // the stop: a strip up each side wall the open lid's top lies against: from and to, along the lid
                   // from the pivot, and its thickness at its edge
vent_lip = [7, 0.2]; // the lip over the tail's end, on the front wall: out, and clear of the lid's top
vent_side_lip = [4.5, 2]; // a lip over each side of the tail: it ends this far short of the pivot, and overlaps the narrow tail this much
vent_cheek = 2;    // under each side lip the wall is thick out to the boss's face, from this far below the lid's underside
wing_top = 8.7;    // with the vent: the screw gusset's flat top at vent_y, its legs along each wall; the bore leaves a lobe 2.5 past it on each wall
vent_seat = [3, 0.05]; // the seat: a 45 degree corbel under the long side's chamfered edge, on the panel-side wall and on
                   // each side wall behind its boss: out from the wall, and the air under the lid's edge when it rests on the gussets
vent_bar = [40, 6, 12]; // the counterweight's bar under the tail: across, along the tail, down: its foot hangs below the cones' axis
vent_bar_in = -1;  // the bar's near face, back from the pivot: -1, it runs 1 past the pivot toward the panel
vent_screws = [6, 6.5, 2.6, 4, 1.5]; // blind pilots up into the bar's foot for M3 x 4 self-tappers, each one a weight: how many, pitch,
                   // bore, the screw's length (the bore 0.5 deeper), and the least solid left between the bore's end and the lid's top,
                   // so no screw and no bore lets air through the lid
vent_head = [5.6, 2.4]; // those screws' heads under the bar's foot, across and tall (pencil): only for their room over the ramp

/* [Shell, mm: 1503481's mesh, unchecked on the printer] */
D = 29;            // depth, panel to flat face: 1503481's body
W = 2.4;           // walls and face
port_x = 105;      // port centres
pill_d = 101.2;    // stadium's height
hole = [17.5, 63.5, 85.4]; // the chute hole in the panel, x from, x to, top: k2-plus-mods/dimensions (pencil, three parts agreeing)
bump = [hole[0] - W, hole[1] + W, hole[2] + W]; // the cover's lip, outside: its inside faces on the hole's edges. The screws sit
                   // outside it, on wings at the panel face
bump_r = 3;        // its top corners, outside: nearly square inside, as the hole is drawn
lip_z = 4;         // the cover's lip: 1503481s outline round the chute hole, square to the panel, this deep
roof_a = 30;       // above the lip the roof leans down to the flat face: degrees off vertical as the shell prints
side_a = 15;       // and each side leans in, away from the screws' line (pencil)
ear = [[15, 67.1], [66, 67.1]];
screw_d = 3.6;
head_d = 5.5;      // the chute screws' head: M3 by Creality's wiper guide ("2 M3 screws", H2.0 key, so socket cap, 5.5);
                   // length and head unmeasured (pencil, agent, 2026-12-09)
flute = [head_d/2 + 0.45, 1.2]; // round each screw the chute wall curls into the chute: clearance radius for head and
                   // driver, straight in from the flat face; and the curl's wall
cheek = 1.2;       // a web each side of the screw, 45 degrees up the wall's outer face, its inner face on the head's clearance
                   // circle: the seat under the head prints as one bridge 2 x flute[0] (6.4) between them, the curl its third side
ear_wing = [3, 2 * (head_d/2 + 0.45 + cheek + 0.6), head_d/2 + 0.45]; // the screw's wing at the panel face: thick; along y,
                   // the bridge, both webs and 0.6 each side; out from the screw's centre to its outer edge (x), just past the head

/* [Chute, mm] */
chute_w = hole[1] - hole[0]; // between the ribs: the hole's width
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

/* [Segment adapter, mm: all pencil] */
ad_gap = 0.3;      // the sleeve to the stub, each face, and the adapter to the panel
ad_wall = 2;       // sleeve and duct walls
ad_tilt = 30;      // the ball's axis, degrees off vertical, out from the panel
ad_flank = 60;     // the duct's outer wall, degrees off vertical; its panel-side wall stays on the panel
ad_out = 43;       // the ball's centre, out from the panel
ad_neck = 8;       // straight round neck above the ball's waist, room for a tilted socket's rim
ad_socket = 66;    // a segment's socket over the ball, across its outside: a guess, read off no part
ad_screw = [3.6, 5.5]; // an M3 self-tapper through each side of the sleeve into the stub's wall: clearance hole, its height
                   // above the stub's end. The pilot in the shell is drilled through this hole
ad_seat = 2;       // the ledge the stub's end rests on, in from the sleeve's inside: it catches 1.7 of the stub's wall
ball_wall = 0.8;   // the segments' own wall, 0.77 to 0.83 on catcherforRing.3mf
// the segments' ball, outside, as [height from its rim, radius]: read from catcherforRing.3mf (../printer-chute-transition)
BALL = [[0,27.8],[1.2,28.2],[2.3,28.6],[3.5,28.93],[4.7,29.23],[5.9,29.47],[7.1,29.65],
        [8.3,29.79],[9.5,29.88],[10.8,29.92],[12,29.91],[13.2,29.85],[14.4,29.74],[15.6,29.58],
        [16.8,29.37],[18,29.1],[19.2,28.8],[20.4,28.45],[21.5,28.05],[22.7,27.6],[23.8,27.1],
        [24.9,26.55],[26.1,26.1],[27.1,25.8],[28.2,25.6],[29.2,25.54],[30,25.53]];
ball_h = 30;       // rim to waist
ball_wide = 10.8;  // the widest ring, above the rim: the ball's centre

/* [Outlets, mm: 1503481's duct outlet] */
outlet = [63.0, 48.0, 1.85]; // outside across, outside out from the face's back, wall: as 1503481's duct, so the risers still slide over
outlet_top = 80;   // the outlet's mouth, y: as 1503481's duct

/* [Outlet brackets, mm: pencil] */
top_r = 1.2;       // the raised top's outer corner, outside: half a wall, so a flat strip is left beside the window at the top
notch_r = 6;       // where the raised top's outer side meets the pill's round end, outside: a fillet
shoulder = 50.6;   // the outline raised flat to the pill's top line, out to this far each side of a port centre: flush with the pill's ends
slot_z = 3;        // the slot in the raised top stops this far from the rim and from the face
plate_t = 3;       // the bracket's floor, flat on the raised top: the outlet's own footprint, 63 x 48
screw_dx = 26.5;   // two M3 screws inside the outlet, each side of the port centre, driven down its mouth: outside it,
                   // the chute's cover leaves 3 between itself and the right outlet
screw_hole = 3.6;  // through the floor: printed holes run small
pilot = 2.6;       // in the shell's pad, for an M3 self-tapping screw
boss = "corbel";   // [corbel, round] corbel: the screw's boss a 6-wide block, pilot right through, its back face at 45 degrees down
                   // to the back's plane; any but round: on the bracket a 45 degree corbel from the face on the shell, a flat head seat, grown from the wall, no fins;
                   // round: the 6 round boss hanging 12, pilot blind, on breakaway fins (printed 2026-12-08)
pad = [6, 12];     // round: the screw's boss under the raised top, across; down
pad_in = 3.2;      // corbel: how far the shell's screw pad, a 45/45 V prism with its ridge on the pilot, runs past the pilot inward
pad_wall = 1.6;    // corbel: the screw pad's wall in front of the pilot, panel side
gusset = 13;       // each screw's corner: a triangle, this along the side wall and along the front wall, in the bracket's floor and the
                   // shell's top; under it on the bracket a gusset narrowing at 45 degrees into the corner, on the shell a boss 12 down;
                   // corbel: the shell's triangle runs its side leg on to the window, no strip beside it
head_bore = 6.0;   // corbel: the head's bore, mouth side, for an M3 flat or pan head self-tapper (head 5.5 to 5.6); 0.15 clear
                   // of each wall's inside
seat = 1.6;        // corbel: solid under the head, the screw's clamp; the head bears flat on its top, a flat ring over the bore
                   // as it prints (owner, 2026-12-10: the small overhang does not matter). The corbel is sized from these two
                   // (wing, below) so its 45 degree face meets the bore's rim at the seat: the ring is whole and nothing starts
                   // mid-air

/* [Cutaway outlets, mm: pencil] */
// The joint: the box's walls fitted into the window, line on line, held by the two top screws, welded if wanted, and a
// thin lip round the window inside, a stop
win_h = 30;        // the box's inside, down from the back's upper edge
thin_lip = [1.2, 3]; // the lip, thick and in from the back's inner face
top_fillet = 4;    // cutaway: inside fillet where the raised top meets the back, beside each window: the bracket's shelf; 0 drops it
side_gusset = [D - W, thin_lip[0]]; // a gusset each side of the box, in line with the lip's side: along the raised top's whole inside,
                   // from the back to the panel (owner, 2026-12-09), thick (inner face flush with the lip's); a right triangle, its face
                   // 45 degrees down to the back; 0 drops it
over = 0;          // the box's outside past the window, each side and the bottom: 0 is line on line; +0.1 is the bracket
                   // printed a hair over and sanded down to a close friction fit (owner, 2026-12-08)

ramp = true;       // the box's bottom-front corner at 45 degrees, for printing mouth down (bracket())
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
// each seat a foot inside the shell at the panel face, one each side of each outlet: it stands on the bracket screw's pad,
// against the raised top and the gusset, so the magnet pulls on the block the screw bites
mag_wall = 1.2;    // round the pocket
mag_boss = mag_d + 2 * mag_wall;
mag_floor = 45.5;  // two more, for the door's pull: inside on the pill's floor, this far each side of the chute's centre, clear of
                   // where the floor rounds over into the basin; each a seat at the panel face on a 45 degree corbel up the floor wall
mag_top = 0;       // and one the same way under the pill's top wall, at this x: the shell's middle, between the ports and the chute hole

/* [Hidden] */
$fn = 96;
e = 0.01;
// the bracket's corner corbel, along each wall at the face on the shell, falling 45 degrees into the corner: as small as
// keeps the head's whole ring on solid at the seat
screw_c = outlet[0]/2 - outlet[2] - screw_dx;          // the screw, in from the side and the front wall
wing = 2 * screw_c + sqrt(2) * (head_bore/2 + seat);
cx = (ear[0][0] + ear[1][0]) / 2;            // chute centre: midway between the screws
y_b = -pill_d / 2;                           // the pill's bottom line
y_door = y_b - recess;                       // the slot's upper face
slot_t = door_t + 2 * door_gap;
y_end = y_door - slot_t - stub;
top = bump[2] - W;
y_f = y_b + W;                               // the pill floor's top
rib_y = y_f + open;                          // the solid rib's foot, where the top slat stands
SAND = "#d9c08a"; TEAL = "#7fd1c7"; DARK = "#3a3f47"; INK = "#f2f2f2";

// Each raised top ends square over its outlet's side: the pill's round end, 1503481's outline, runs up until it meets the
// wall over the window's outer edge; from there the wall goes straight up, one wall with the lip's side and the gusset
module outline2d() union() {
    outline_raw();
    for (s = [-1, 1]) intersection() {   // the notch where that wall meets the round end, filleted
        offset(r = -notch_r) offset(r = notch_r) outline_raw();
        translate([s > 0 ? port_x : -port_x - pill_d, 0]) square([pill_d, pill_d/2]);
    }
}
module outline_raw() offset(r = -2) offset(r = 2) union() {            // stadium plus each raised top, inside corners filleted
    hull() for (s = [-1, 1]) translate([s * port_x, 0]) circle(d = pill_d);
    for (s = [-1, 1]) {
        translate([s * port_x, 0]) circle(d = pill_d);
        translate([top_x(s)[0], 0]) offset(r = top_r) offset(delta = -top_r) square([top_x(s)[1] - top_x(s)[0], pill_d/2]);
    }
}
corner = outlet[0]/2 + W;   // the raised top's outer end, out from a port centre: its wall's inside on the window's edge, so the wall is the lip's side and the gusset where it runs straight
// the raised top over a port, x from and to: the right one starts clear of the chute's rib
function top_x(s) = s > 0 ? [sh_x(s)[0], port_x + corner] : [-port_x - corner, sh_x(s)[1]];
module bump2d() translate([bump[0] + bump_r, 0]) offset(r = bump_r) square([bump[1] - bump[0] - 2 * bump_r, bump[2] - bump_r]);
// The chute cover above its lip: the lip's outline at the panel end, drawn in to the flat face by the roof's and the
// sides' lean. d: in by a wall
roof_drop = (D - lip_z) * tan(roof_a);
side_in = (D - lip_z) * tan(side_a);
y_cov = pill_d/2 - 20;
module lip2d() intersection() { bump2d(); translate([bump[0] - 1, y_cov]) square([bump[1] - bump[0] + 2, bump[2]]); }
module cover_top2d() translate([bump[0] + side_in, y_cov]) offset(r = 3) offset(delta = -3) square([bump[1] - bump[0] - 2 * side_in, bump[2] - roof_drop - y_cov]);
module cover_hull(d = 0, z0 = 0) hull() {
    translate([0, 0, z0]) linear_extrude(lip_z - z0) offset(delta = -d) lip2d();
    translate([0, 0, D - e]) linear_extrude(e) offset(delta = -d) cover_top2d();
}
// the way through the pill's top wall, inside the cover
module cover_way() intersection() { cover_hull(W, -1); translate([bump[0], pill_d/2 - W - e, -1]) cube([bump[1] - bump[0], bump[2], D - W + 1]); }
// its skin, capped at the flat face; each screw's curl kept as far up as the leaning side still crosses the driver's way
module cover() difference() {
    intersection() {
        translate([bump[0] - 1, pill_d/2 - 1, -1]) cube([bump[1] - bump[0] + 2, bump[2], D + 2]);   // its foot ends inside the pill's top wall
        union() {
            difference() { cover_hull(); intersection() { cover_hull(W, -1); translate([-1, 0, -1]) cube([200, 200, D - W + 1]); } }
            intersection() { linear_extrude(D) flutes2d(); cover_hull(); }
        }
    }
    translate([0, 0, -1]) linear_extrude(D + 2) clear2d();
}
function sh_x(s) = s > 0 ? [cx + chute_w/2 + W + 0.7, port_x + shoulder] : [-port_x - shoulder, -port_x + shoulder];

function side(s, air, t = top) = concat(                                      // one side of the waste's path, top to bottom
    [[cx + s * chute_w/2, t]],
    air ? [[cx + s * chute_w/2, y_f + air], [cx + s * (mouth/2 + air), y_f + air], [cx + s * (mouth/2 + air), y_f]] : [[cx + s * chute_w/2, y_f]],
    [[cx + s * mouth/2, y_f], [cx + s * throat/2, y_door + lead], [cx + s * throat/2, y_end - 20]]);
function path(air, t = top) = concat(side(1, air, t), [for (i = [len(side(-1, air, t)) - 1 : -1 : 0]) side(-1, air, t)[i]]);
// the cut runs out along the floor's top (through air) so the floor rounds over into the slope
module void2d(t = top) offset(r = smooth) offset(r = -2 * smooth) offset(r = smooth) polygon(path(2 * smooth + 2, t));
module foot2d() intersection() {
    offset(r = foot_wall) polygon(path(0));
    translate([cx - 60, y_end]) square([120, y_b + W - y_end]);
}
module footprint2d() { outline2d(); foot2d(); }
// the pill's top wall runs on under the chute cover, which cover() stands on it
module walls2d() let(t = pill_d/2 - W) difference() {
    union() {
        difference() { outline2d(); offset(delta = -W) outline2d(); }
        for (s = [-1, 1]) {                                                                               // chute ribs
            xi = cx + s * chute_w/2; xo = xi + s * slat[0];
            let(y = y_f + slat[1])
                polygon([[xi, y], [xi, y + slat[2]], [xo, y + slat[2] + slat[0]], [xo, y + slat[0]]]);
            translate([min(xi, xi + s * W), rib_y]) square([W, t - rib_y + e]);
        }
        foot2d();
    }
    void2d(t);
}
// the chute wall curled round each screw, into the chute: only the chute's side of the ring, so no second wall stands outside
module flutes2d() for (i = [0, 1]) let(p = ear[i], k = i == 0 ? 1 : -1, xw = cx - k * (chute_w/2 + W)) intersection() {
    translate(p) difference() { circle(r = flute[0] + flute[1]); circle(r = flute[0]); }
    translate([k > 0 ? xw : xw - 20, p[1] - 20]) square([20, 40]);
}
module clear2d() for (p = ear) translate(p) circle(r = flute[0]);
// the wing: a plate at the panel face from the wall's outer face out past the screw, under the curl's clearance too
module wing2d(i) let(p = ear[i], k = i == 0 ? 1 : -1, xw = cx - k * (chute_w/2 + W), xo = p[0] - k * ear_wing[2],
        x0 = min(xo, xw + k * W), x1 = max(xo, xw + k * W)) difference() {
    union() {
        translate([x0, p[1] - ear_wing[1]/2]) offset(r = 0.5) offset(delta = -0.5) square([x1 - x0, ear_wing[1]]);
        translate(p) circle(r = flute[0] + e);
    }
    translate(p) circle(d = screw_d);
}
module wings() for (i = [0, 1]) let(p = ear[i], k = i == 0 ? 1 : -1, xw = cx - k * (chute_w/2 + W), xo = p[0] - k * ear_wing[2], run = abs(xw - xo)) {
    linear_extrude(ear_wing[0]) wing2d(i);
    // inner face on the head's clearance circle, 0.6 in from the wing's edge and 0.5 short of its end, clear of its
    // rounded corners; sunk 0.5 into the wall
    for (dy = [-1, 1]) translate([0, p[1] + dy * (flute[0] + cheek/2) - cheek/2, 0]) rotate([90, 0, 0]) mirror([0, 0, 1])
        linear_extrude(cheek) polygon([[xw + k * 1.5, 0], [xo + k * 0.5, 0], [xo + k * 0.5, ear_wing[0]], [xw + k * 1.5, ear_wing[0] + run + 1]]);   // 1.5 into the wall: it leans away above the lip
}
// An outlet bracket: a floor lying on the raised top, two M3 screws down into the shell's pads, and 1503481's outlet
// (63 x 48 outside, 4 to 52 out from the panel, mouth at y 80) standing straight up from it, so the risers slide over as
// today. Below the floor, a box over the window in the back, open to it and up into the outlet.
function screw_x(s) = [s * port_x - screw_dx, s * port_x + screw_dx];
oz = 4;            // the outlet's back, out from the panel: room for the riser's edge
wing_z = oz + outlet[2];                     // the front wall's inner face: wings and pads grow from it
screw_z = wing_z + outlet[0]/2 - outlet[2] - screw_dx;   // as far from the front wall as from the side: the screw sits in the corner
// the opening up from the shell into the outlet, both through the shell's top and the bracket's floor: the outlet's
// inside, as far as the slot runs, less the two pads
// side: the corner triangle's leg along the side wall; the shell's runs on past the window, so no strip is left beside it
module opening(s, y, h, z1 = D + 1, side = gusset, L = gusset) difference() {
    g = outlet[2];
    translate([s * port_x - outlet[0]/2 + g, y, max(slot_z, oz + g)]) cube([outlet[0] - 2 * g, h, z1 - max(slot_z, oz + g)]);
    if (L > 0) for (x = screw_x(s)) corner_tri(s, x, L, y - 1, h + 2, side);
}
// The gravity vent (pencil): a lid between centres. A flat lid across each outlet, level when shut. Under each end of it
// a cone point, tips out at the side walls, each in a boss on its wall: a V floor under the cone, a roof over it, a closed
// end toward the front wall, a level run toward the panel and a way in open upward at the run's far end. The long side
// runs back to the panel-side wall, its chamfered edge over a 45 degree seat round three walls, its underside on the screw
// gussets' flat tops; the short tail carries the counterweight's bar under it, its foot below the cones' axis, so the lid's weight
// pulls it toward shut from every angle up to its stop. Fan pressure lifts the long side and the tail drops, until the lid's top
// lands on a strip up each side wall. A lip lies over the tail on the front wall and on both side walls. The lid goes in
// last, after the bracket's screws: tilted steeper than its stop, tail down, each cone down its way in, then laid back
// and slid home over a detent. Nothing holds it but the roofs: it comes out the way it went in.
// Drawn in the vent's own frame and turned into the outlet (vent_frame): x across from one side wall's inside, y in from
// the front wall's inside toward the panel-side wall, z up from the lid's underside, shut. A turn; the lid and its seats
// are the same each side of the port centre.
v_in = outlet[0] - 2 * outlet[2];            // the outlet's inside, across
v_len = outlet[1] - 2 * outlet[2];           // and from the front wall to the panel-side wall
v_py = vent_pivot[0];                        // the cones' axis, y and z
v_pz = -vent_pivot[1];
v_narrow = vent_boss[0] + vent_gap;          // the narrow part's edge, out from each side wall
v_tip = v_narrow - vent_cone[2];             // each cone's tip, out from its side wall
v_grow = (vent_air[0] + vent_air[1]) / 2;    // a groove is its cone, this much larger in radius,
v_rise = (vent_air[1] - vent_air[0]) / 2;    // and this much higher
function v_groove_r(d) = vent_cone[0] + d - v_tip + v_grow;
v_boss_end = v_py + vent_run + v_groove_r(vent_boss[0]) + vent_boss[1];   // each boss's panel-side face, where the side seat starts
v_seat_z = vent_t + vent_gap - vent_seat[1]; // where the seat's slope meets the wall
function v_wx(k, d) = k ? v_in - d : d;      // d out from side wall k
function v_top_y(t) = v_py + t * cos(vent_open) - (vent_pivot[1] + vent_t) * sin(vent_open);   // the open lid's top face, t along it
// a point of the lid, in the vent's frame: how far it stands off the box's ramped floor
function v_room(y, z) = (vent_y + z - ramp_iy(oz + outlet[1] - outlet[2] - y)) * cos(ramp_a);
function v_turned(y, z, a) = [v_py + (y - v_py) * cos(a) - (z - v_pz) * sin(a), v_pz + (y - v_py) * sin(a) + (z - v_pz) * cos(a)];
module vent_frame(s) translate([ox(s) + outlet[2], vent_y, oz + outlet[1] - outlet[2]]) rotate([-90, 0, 0]) children();
// children drawn along z run inward from d out of side wall k: a turn, the same shape each side
module v_inward(k, d) translate([v_wx(k, d), 0, 0]) rotate([0, k ? -90 : 90, 0]) children();
// a groove's section, the cone grown, dy along the run and dz up
module v_groove(k, dy = 0, dz = 0) let(d0 = 0.5, d1 = vent_boss[0] + 0.3)
    translate([0, v_py + dy, v_pz + v_rise + dz]) v_inward(k, d0) cylinder(r1 = v_groove_r(d0), r2 = v_groove_r(d1), h = d1 - d0);
module v_boss(k) let(b = vent_boss, r = v_groove_r(b[0]), y0 = v_py - vent_side_lip[0] - 1, z0 = v_pz + v_rise - r - b[1], z1 = -b[2],
                     floor0 = v_pz + v_rise - v_groove_r(0),                 // the V floor's line, at the wall
                     dt = vent_detent, sink = (dt[2] - (dt[0] + vent_air[0]) / sqrt(2)) * sqrt(2)) {
    difference() {
        translate([v_wx(k, k ? b[0] : -e), y0, z0]) cube([b[0] + e, v_boss_end - y0, z1 - z0]);
        hull() { v_groove(k); v_groove(k, vent_run); }                       // home, closed and round, and the level run
        hull() { v_groove(k, vent_run); v_groove(k, vent_run, 20); }         // the way in, open upward
    }
    intersection() {                                                         // the detent: a ridge across the floor
        translate([v_wx(k, k ? b[0] : -e), y0, z0]) cube([b[0] + e, v_boss_end - y0, z1 - z0]);
        translate([v_wx(k, 0), v_py + dt[1], floor0 - sink]) rotate([0, k ? -135 : 135, 0]) translate([0, 0, -2]) cylinder(r = dt[2], h = 8);
    }
}
// the seat under the long side: the panel-side wall, and each side wall back from its boss
module v_seat() let(c = vent_seat[0]) difference() {
    translate([-e, v_boss_end - e, v_seat_z - c]) cube([v_in + 2 * e, v_len + 2 * e - v_boss_end, c + 0.5]);
    hull() {                                                                 // the funnel the lid's chamfered edge comes down
        translate([-1, v_boss_end - 1, v_seat_z + 1]) cube([v_in + 2, v_len + 2 - v_boss_end, e]);
        translate([c + 1, v_boss_end - 1, v_seat_z - c - 1]) cube([v_in - 2 * c - 2, v_len - c - v_boss_end, e]);
    }
}
// over the tail: a lip on the front wall and on each side wall, each under its own 45 degree corbel; under each side lip
// the wall is thick beside the narrow tail
module v_lips() let(z = vent_t + vent_lip[1], f = vent_lip[0], out = v_narrow + vent_side_lip[1], y1 = v_py - vent_side_lip[0]) {
    along(-e, v_in + 2 * e) polygon([[-e, z], [f, z], [-e, z + f + e]]);
    for (k = [0, 1]) {
        translate([0, y1, 0]) rotate([90, 0, 0]) linear_extrude(y1 + e) polygon([[v_wx(k, -e), z], [v_wx(k, out), z], [v_wx(k, -e), z + out + e]]);
        translate([v_wx(k, k ? vent_boss[0] : -e), -e, -vent_cheek]) cube([vent_boss[0] + e, y1 + e, z + 1 + vent_cheek]);
    }
}
// the stop: a strip up each side wall, its face the open lid's top, a 45 degree corbel behind it, its ends upright
module v_stop(k) let(st = vent_stop, b = vent_boss[0]) intersection() {
    translate([0, v_py, v_pz]) rotate([vent_open, 0, 0]) translate([0, st[1] + 9, vent_pivot[1] + vent_t]) rotate([90, 0, 0])
        linear_extrude(st[1] - st[0] + 18) polygon([[v_wx(k, -e), 0], [v_wx(k, b), 0], [v_wx(k, b), st[2]], [v_wx(k, -e), st[2] + b + e]]);
    translate([-outlet[2], v_top_y(st[0]), -20]) cube([v_in + 2 * outlet[2], v_top_y(st[1]) - v_top_y(st[0]), 60]);
}
// all of it that is the bracket's
module vent_seats(s) vent_frame(s) {
    for (k = [0, 1]) { v_boss(k); v_stop(k); }
    v_seat();
    v_lips();
}
module v_cone_ends() for (k = [0, 1]) {
    hull() {                                                                 // the stalk
        translate([0, v_py, v_pz]) v_inward(k, v_narrow) cylinder(r = vent_cone[1], h = 2);
        translate([v_wx(k, k ? v_narrow + 2 : v_narrow), v_py - vent_cone[1] - 1, 0]) cube([2, 2 * vent_cone[1] + 2, e]);
    }
    translate([0, v_py, v_pz]) v_inward(k, v_tip) cylinder(r1 = vent_cone[0], r2 = vent_cone[1], h = vent_cone[2] + e);   // its cone
}
// the lid as mounted: a degrees open about its cones, sl toward the panel along the way in, up raised
module vent_lid(s, a = vent_pose, sl = vent_slide, up = vent_lift) color(SAND) vent_frame(s)
        translate([0, v_py + sl, v_pz + up]) rotate([a, 0, 0]) translate([0, -v_py, -v_pz]) {
    g = vent_gap; t = vent_t; n = v_narrow; w = v_in - 2 * g; y0 = v_py + vent_relief; l = v_len - g - y0;
    b = vent_bar; by = v_py - vent_bar_in - b[1]; sc = vent_screws; hd = vent_head;
    tip = v_turned(vent_tail_gap, t, vent_open);                             // the tail's top corner, open at the stop
    assert(b[2] + t - sc[3] - 0.5 >= sc[4], "vent: the weight screws' pilots come too near the lid's top; shorter screws or a deeper bar");
    assert(!ramp || min(v_room(by, -b[2]), v_room(by + b[1]/2 - hd[0]/2, -b[2] - hd[1]), v_room(tip[0], tip[1])) >= 1,
           "vent: the bar, its screws' heads or the open tail come within 1 of the box's ramped floor; move the pivot toward the panel or shorten the tail");
    hull() {                                                                 // the long side, its lower edge chamfered where it lies over the seat
        translate([g, y0, t - e]) cube([w, l, e]);
        translate([g + t, y0, 0]) cube([w - 2 * t, l - t, e]);
    }
    translate([n, vent_tail_gap, 0]) cube([v_in - 2 * n, y0 - vent_tail_gap + e, t]);   // the tail, narrow between the bosses
    difference() {                                                           // the counterweight's bar and its blind pilots
        translate([v_in/2 - b[0]/2, by, -b[2]]) cube([b[0], b[1], b[2] + e]);
        for (i = [0 : sc[0] - 1]) translate([v_in/2 + (i - (sc[0] - 1)/2) * sc[1], by + b[1]/2, -b[2] - 1])
            cylinder(d = sc[2], h = 1 + sc[3] + 0.5, $fn = 24);
    }
    v_cone_ends();
}
// as it prints: its top face on the bed, cones and bar up; a turn about x, never a mirror
module vent_lid_print(s) translate([-s * port_x, 0, vent_y + vent_t]) rotate([-90, 0, 0]) vent_lid(s, 0, 0, 0);
// The cutaway: under each outlet a window in the back, and the bracket a box over it, open to the window and up into
// the outlet, no floor past the back. The window is the box's outside, and its walls pass through to the thin lip round it.
yt = pill_d/2;                               // the back's upper edge
ybi = yt - win_h;                            // the box's inside bottom
zf = oz + outlet[1];                         // the outlet's front
z_in = D - W - thin_lip[1];                  // where the box's walls and the lip end, inside the shell
function ox(s) = s * port_x - outlet[0]/2;
module window(s) let(b = ybi - outlet[2]) translate([ox(s), b, D - W - 1]) cube([outlet[0], yt + 1 - b, W + 2]);
module lip_ring(s) difference() {
    o = thin_lip[0]; b = ybi - outlet[2] - o;
    translate([ox(s) - o, b, z_in]) cube([outlet[0] + 2 * o, yt - e - b, thin_lip[1] + e]);
    translate([ox(s), b + thin_lip[0], z_in - 1]) cube([outlet[0], yt, thin_lip[1] + 2]);
}
// the raised top's root at the back, inside, beside the window: a fillet out to the lip's sides, kept within the walls
module top_fillet(s) if (top_fillet > 0) let(f = top_fillet, y = yt - W, z = D - W, o = thin_lip[0])
    intersection() {
        for (r = [[sh_x(s)[0], ox(s) - o + e], [ox(s) + outlet[0] + o - e, sh_x(s)[1]]]) along(r[0], r[1] - r[0])
            difference() { translate([y - f, z - f]) square([f + e, f + e]); translate([y - f, z - f]) circle(r = f, $fn = 48); }
        linear_extrude(D) offset(delta = -W + e) outline2d();
    }
// the lip's sides carried along the raised top: a right triangle, side_gusset[0] along the top from the back, its face 45 degrees down to the back
module side_gussets(s) if (side_gusset[0] > 0) let(h = side_gusset[0], t = side_gusset[1], y = yt - W + e, z = D - W + e)
    for (x = [ox(s) - t, ox(s) + outlet[0]]) along(x, t)
        polygon([[y, z], [y, z - h], [y - h, z]]);
// ramp: the box's floor an even wall at ramp_a from the lip's open end up to the front wall, the bottom's outside kept flat
// through back and lip for the friction fit and stepped up, filleted, at the shell's back; the lip walls' ends cut at 45:
// mouth down, nothing flat overhead
// hinge: with the vent's seats; the gauge, the friction joint only, takes the bracket without them
module bracket(s, ov = over, hinge = vent) color(TEAL) {
    g = outlet[2]; yb = ybi - g - ov; r = g * sqrt(2);
    difference() {
        union() {
            bracket_body(s, ov);
            if (ramp) ramp_fill(s, ov);
        }
        if (ramp) {
            along(ox(s) - ov - 1, outlet[0] + 2 * ov + 2) ramp_cut2d(yb);
            along(ox(s) - ov - 1, outlet[0] + 2 * ov + 2) let(y = yt - W, t = D - W + 0.02)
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
    if (hinge && boss == "round") vent_seats(s);
    if (boss != "round") difference() {   // one cut: the seat crosses the screws' bores too, and they stay open from the mouth
        union() { for (x = screw_x(s)) if (hinge) rest_gusset(s, x); else wing_gusset(s, x); if (hinge) vent_seats(s); }
        for (x = screw_x(s)) translate([x, pill_d/2, screw_z]) rotate([-90, 0, 0]) head_seat();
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
// the shell's corner triangle: its side leg runs on to the window and 0.5 past it, so no strip is left beside it
// and its tip ends inside what the window cuts away, never on that face (a tip on the face leaves slivers the mesh cannot
// close)
function shell_side_leg() = D - W - 1 - wing_z + 0.5;
// and its front leg long enough that the top stays solid 0.5 past the screw pad's back face, so the pad ends under the top
function shell_front_leg() = let(d = screw_c + pad_in, top = 2 * screw_z - (D - W - side_gusset[0]) + 0.5 - wing_z)
    max(gusset, d / (1 - top / shell_side_leg()));
// the corner nearest screw x, inside the outlet's side and front walls: a right triangle, legs L (Ls along the side), from y0 up h
module corner_tri(s, x, L, y0, h, Ls) let(Ls = is_undef(Ls) ? L : Ls, k = x > s * port_x ? 1 : -1, w = (k > 0 ? ox(s) + outlet[0] - outlet[2] : ox(s) + outlet[2]) + k * e, z = wing_z - e)
    translate([0, y0, 0]) rotate([-90, 0, 0]) linear_extrude(h) polygon([[w, -z], [w - k * (L + e), -z], [w, -z - Ls - e]]);
// the bracket's screw corbel: from the face on the shell, a triangle wing along each wall, narrowing at 45 degrees into the
// corner; no flat tab. The screw's head sits on a flat seat in a bore from the mouth side: as the bracket prints, mouth
// down, every face is 45 degrees or upright but the seat's ring, flat over the bore
module wing_gusset(s, x) let(y = pill_d/2) hull() {
    corner_tri(s, x, wing, y, e);
    corner_tri(s, x, 0.9, y + (wing - 0.9) / sqrt(2), e);   // ends two lines wide in the corner
}
// with the vent: the screw's corner gusset, 45 degrees into the corner as wing_gusset, cut flat at vent_y, the lid's rest.
// Mouth down that top is the first of it to print: two lobes past the bore, one on each wall; short, printed bare
module rest_gusset(s, x) let(h = vent_y - pill_d/2) hull() {
    corner_tri(s, x, wing_top + h * sqrt(2), pill_d/2, e);
    corner_tri(s, x, wing_top, vent_y - e, e);
}
// along +z from the face on the shell: the clearance hole through the seat, then a flat-floored bore for the head on to the mouth
module head_seat() {
    translate([0, 0, -1]) cylinder(d = screw_hole, h = seat + 1 + e);
    translate([0, 0, seat]) cylinder(d = head_bore, h = 20);
}
// the shell's screw pad: a plain prism under the raised top, in side view the 45/45 V on the gusset's long edge with its
// ridge on the pilot's axis, its panel-side corner cut square pad_wall in front of the pilot: printed panel side up, that
// cut is a top face, and the bed-side 45 its only overhang; it runs from pad_in inside the pilot out to the gusset's outer face
module screw_pad(s, x) let(b = pad_box(s, x), y = yt - W, h = b[2], z0 = screw_z - h, zc = b[3])
    along(b[0], b[1]) polygon([[y + e, zc], [y + e, z0 + 2 * h + e], [y - h, z0 + h], [y - h, zc]]);
// the pad under screw x: x from, width, how far it hangs under the raised top, and its panel-side face's z
function pad_box(s, x) = let(k = x > s * port_x ? 1 : -1, g = k > 0 ? ox(s) + outlet[0] + side_gusset[1] : ox(s) - side_gusset[1])
    [min(x - k * pad_in, g), abs(g - (x - k * pad_in)), screw_z - (D - W - side_gusset[0]), screw_z - pilot/2 - pad_wall];
// a magnet foot: the pad carried on from its panel-side face to the panel, the pocket in its middle; all of it stands
// on that face, which is a top face as the shell prints
MAGS = [for (s = [-1, 1], x = screw_x(s)) let(b = pad_box(s, x)) [b[0] + b[1]/2, yt - W - b[2]/2]];
// x, y, and the way to its wall (y); each boss 0.6 into the wall
MAG_F = concat([for (s = [-1, 1]) [cx + s * mag_floor, -pill_d/2 + W + mag_d/2 + 0.6, -1]], [[mag_top, pill_d/2 - W - mag_d/2 - 0.6, 1]]);
module mag_hung_feet() let(t = mag_h + mag_wall, run = mag_boss + W) for (q = MAG_F) let(p = [q[0], q[1]], n = [0, q[2]]) intersection() {
    hull() {   // the seat's disc slid toward the wall as it drops, clipped to the wall's inner side
        translate(p) cylinder(d = mag_boss, h = t);
        translate(concat(p + run * n, [t + run - e])) cylinder(d = mag_boss, h = e);
    }
    linear_extrude(D) offset(delta = -W / 2) outline2d();
}
module mag_feet() for (s = [-1, 1], x = screw_x(s)) let(b = pad_box(s, x), y = yt - W) {
    assert(mag_boss <= min(b[1], b[2]), "magnet foot: wider than the screw pad it stands on");
    assert(b[3] >= mag_h + mag_wall, "magnet foot: the pocket reaches the screw pad");
    // its two free corners rounded; 1 um shy of the pad's three free faces: flush, the shell keeps slivers that do not close
    r = min(b[1], b[2]) / 2; u = 0.001;
    linear_extrude(b[3] + e) hull() {
        for (x1 = [b[0] + r, b[0] + b[1] - r]) translate([x1, y - b[2] + r]) circle(r = r - u);
        translate([b[0] + u, y - 1]) square([b[1] - 2 * u, 1 + W/2]);
    }
}
module along(x0, w) translate([x0, 0, 0]) rotate([90, 0, 90]) linear_extrude(w) children();   // a (y, z) profile run along x
module bracket_body(s, ov) {
    y0 = pill_d/2; g = outlet[2];
    difference() {
        union() {
            translate([ox(s), y0, oz]) cube([outlet[0], outlet_top - y0, outlet[1]]);
            translate([ox(s) - ov, ybi - g - ov, D - W]) cube([outlet[0] + 2 * ov, yt - ybi + g + ov + e, zf - D + W]);
            translate([ox(s) - ov, ybi - g - ov, z_in]) cube([outlet[0] + 2 * ov, yt - W - ybi + g + ov, thin_lip[1] + e]);
        }
        translate([ox(s) + g, boss != "round" ? y0 - 1 : y0 + plate_t, oz + g]) cube([outlet[0] - 2 * g, outlet_top, outlet[1] - 2 * g]);   // corbel: no floor left inside
        opening(s, y0 - 1, plate_t + 2, L = boss != "round" ? 0 : gusset);   // corbel: wing_gusset is the corner
        for (x = screw_x(s)) translate([x, y0 - 1, screw_z]) rotate([-90, 0, 0]) cylinder(d = screw_hole, h = plate_t + 2);
        union() {   // one cut, not two: two leave the left and right brackets' meshes unalike
            translate([ox(s) + g, ybi, z_in - 1]) cube([outlet[0] - 2 * g, yt - ybi + e, zf - g - z_in + 1]);   // the box, open at the back
            translate([ox(s) + g, yt - 1, D]) cube([outlet[0] - 2 * g, outlet_top, zf - g - D]);                // and up into the outlet
        }
    }
}

module shell() color(SAND) difference() {
    shell_body();
    if (boss != "round") for (s = [-1, 1], x = screw_x(s)) translate([x, pill_d/2 + 1, screw_z]) rotate([90, 0, 0]) cylinder(d = pilot, h = pad[1] + 2);
}
// the shell less its screw pilots; the corbel bosses go on after the opening is cut, so the cut leaves them whole, and
// the window trims them as it does the shell
module shell_body() union() {
    shell_cut();
    if (boss != "round") difference() {   // trimmed by the window, and clear of the bracket where it drops in beside it
        // under the top, flush with the opening's front face and 1 um shy of its side face: flush or overlapping, the
        // shell keeps slivers there that do not close; 1 um is no step a printer can lay
        for (s = [-1, 1], x = screw_x(s)) screw_pad(s, x);
        for (s = [-1, 1]) { window(s); bracket(s); }
    }
}
module shell_cut() difference() {
    union() {
        difference() {
            union() {
                linear_extrude(D) walls2d();
                translate([0, 0, D - W]) linear_extrude(W) footprint2d();
            }
            cover_way();
        }
        cover();
        wings();
        mag_feet();
        mag_hung_feet();
        for (s = [-1, 1], x = screw_x(s))
            if (boss == "round") translate([x, pill_d/2, screw_z]) rotate([90, 0, 0]) cylinder(d = pad[0], h = pad[1]);   // walls round the pilot, no solid block
        for (s = [-1, 1]) { lip_ring(s); side_gussets(s); }
        for (s = [-1, 1]) top_fillet(s);
    }
    for (s = [-1, 1]) window(s);
    for (s = [-1, 1]) {
        opening(s, pill_d/2 - W - 1, W + 2, side = boss != "round" ? shell_side_leg() : gusset, L = boss != "round" ? shell_front_leg() : gusset);
        if (boss == "round") for (x = screw_x(s)) translate([x, pill_d/2 + 1, screw_z]) rotate([90, 0, 0]) cylinder(d = pilot, h = pad[1] - 2 + 1);   // corbel: shell() bores it
    }
    translate([cx - throat/2 - groove, y_door - slot_t, -1]) cube([throat + 2 * groove, slot_t, D + 2]);   // door slot and grooves
    for (p = concat(MAGS, MAG_F)) translate([p[0], p[1], -e]) cylinder(d = mag_d, h = mag_h);
}

module door() color(TEAL) translate([0, 0, door_pull]) {
    w = throat + 2 * (groove - door_gap);
    translate([cx - w/2, y_door - slot_t + door_gap, 0.5]) cube([w, door_t, D + door_gap + lip[2] - 0.5]);
    translate([cx - lip[0]/2, y_door - door_gap - door_t - lip[1], D + door_gap]) cube([lip[0], lip[1] + door_t, lip[2]]);
}

// The segment adapter: what hangs below the door. A sleeve on three sides of the stub, the stub's end on a seat; below it a
// duct whose panel-side wall stays on the panel while its outer wall leans out, into a round neck and the segments' ball,
// neck and ball on one line leaning out from the panel. In (z out from the panel, v down from the stub's end):
ad_rw = BALL[len(BALL) - 1][1];                                   // the waist's radius, and the neck's
ad_half = throat/2 + foot_wall + ad_gap + ad_wall;                // the sleeve's outside, each side of the chute's centre
ad_c2z = ad_out - (ad_neck + ball_h - ball_wide) * sin(ad_tilt);  // the neck's top, on the axis
ad_c2v = (ad_c2z + ad_rw * cos(ad_tilt) - (D + ad_gap + ad_wall)) / tan(ad_flank) + ad_rw * sin(ad_tilt);
// how far down the panel a wall at z0 runs before the neck's panel-side line, radius r, leaves it
function ad_vp(r, z0) = ad_c2v + r * sin(ad_tilt) - (ad_c2z - r * cos(ad_tilt) - z0) / tan(ad_tilt);
ad_rim = [cx, y_end - ad_c2v - (ad_neck + ball_h) * cos(ad_tilt), ad_c2z + (ad_neck + ball_h) * sin(ad_tilt)];   // the rim's centre
assert(ad_out - ad_socket/2 >= 5, "segment adapter: a socket on the ball swings within 5 of the panel");
assert(ad_c2v - ad_rw * sin(ad_tilt) >= 0, "segment adapter: the neck's top stands above the stub's end");
module ad_axis() translate([cx, y_end - ad_c2v, ad_c2z]) rotate([90 - ad_tilt, 0, 0]) children();   // z down the line, 0 at the neck's top
module ad_ball(inner = false) {
    prof = concat([[-10, ball_h + 5], [BALL[0][1], ball_h + 5]], [for (p = BALL) [p[1], ball_h - p[0]]], [[ad_rw - 0.4, -1.5], [-10, -1.5]]);   // its top runs on up inside the neck
    translate([0, 0, ad_neck]) rotate_extrude() intersection() {
        if (inner) offset(delta = -ball_wall) polygon(prof); else polygon(prof);
        translate([0, -1.5]) square([40, ball_h + (inner ? 2.5 : 1.5)]);
    }
}
module ad_duct(inner = false) hull() {
    if (inner) {   // every edge one wall inside the outer's, so the wall is even; at the seat the bore is ad_seat narrower each
                   // side, a ledge under the stub's side walls, widening to the full bore within ad_seat
        h = ad_half - ad_wall; zi = ad_gap + ad_wall; v = ad_vp(ad_rw - ad_wall, zi);
        zf = D + ad_gap + ad_wall - ad_wall / cos(ad_flank);   // the outer wall's inside, at the seat: a ledge under the face wall too
        translate([cx - h + ad_seat, y_end - e, zi]) cube([2 * (h - ad_seat), 2 * e, zf - zi]);
        translate([cx - h, y_end - ad_seat - e, zi]) cube([2 * h, e, zf + ad_seat * tan(ad_flank) - zi]);
        translate([cx - h, y_end - v, zi]) cube([2 * h, v - ad_seat, e]);
        ad_axis() translate([0, 0, -e]) cylinder(r1 = ad_rw - ad_wall, r2 = ad_rw - ball_wall, h = ad_neck + 2 * e);
    } else {
        translate([cx - ad_half, y_end - e, ad_gap]) cube([2 * ad_half, e, D + ad_wall]);
        v = ad_vp(ad_rw, ad_gap);
        translate([cx - ad_half, y_end - v, ad_gap]) cube([2 * ad_half, v, e]);
        ad_axis() cylinder(r = ad_rw, h = ad_neck - 0.5);   // short of the waist: the ball's top crosses its end, so no two faces lie on each other
    }
}
module ad_sleeve() difference() {
    translate([cx - ad_half, y_end - e, ad_gap]) cube([2 * ad_half, stub + e, D + ad_wall]);
    translate([cx - ad_half + ad_wall, y_end - 2 * e, -1]) cube([2 * (ad_half - ad_wall), stub + 1, D + ad_gap + 1]);   // the stub, and open to the panel
    translate([cx - lip[0]/2 - 0.6, y_door - door_gap - door_t - lip[1] - 0.6, D]) cube([lip[0] + 1.2, stub, ad_gap + ad_wall + 1]);   // round the door's pull
    for (s = [-1, 1]) translate([cx + s * (ad_half - ad_wall - 1), y_end + ad_screw[1], D/2]) rotate([0, s * 90, 0]) cylinder(d = ad_screw[0], h = ad_wall + 2);
}
module adapter() color(TEAL) difference() {
    union() { ad_sleeve(); ad_duct(); ad_axis() ad_ball(); }
    ad_duct(true);
    ad_axis() ad_ball(true);
    hull() {   // the panel-side wall's top falls 45 degrees into the chute: nothing level for a purge to land on
        translate([cx - ad_half + ad_wall + ad_seat, y_end - e, ad_gap + 0.2]) cube([2 * (ad_half - ad_wall - ad_seat), 2 * e, ad_wall]);
        translate([cx - ad_half + ad_wall + ad_seat, y_end - ad_wall + 0.2, ad_gap + ad_wall - e]) cube([2 * (ad_half - ad_wall - ad_seat), e, 2 * e]);
    }
}
// Stand-in, for the picture only: the back panel with its two ports and chute hole.
module panel_standin() color(DARK) translate([0, 0, -3]) linear_extrude(3) difference() {   // outline is a guess: only its ports and chute hole are from the mesh
    translate([-200, -140]) square([400, 290]);
    for (s = [-1, 1]) translate([s * port_x, 0]) difference() { circle(d = 90); circle(d = 30); }  // grille: a hub to hold
    for (s = [-1, 1]) translate([s * port_x, 0]) circle(d = 3.2);                                 // its centre hole, size a guess
    translate([hole[0], hole[2] - 42]) square([hole[1] - hole[0], 42]);                                                      // as 1503481s chute box meets the panel
}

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
module gauge_window() let(s = -1, o = thin_lip[0] + gauge_m, b = ybi - outlet[2] - o)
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
            bracket(s, ov, false);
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
// the shell piece as designed (model frame): the shell cut round one window. The test plate turns this; the 3D view
// shows it mounted, so the piece that prints and the piece in the view are one cut.
module test_shell_cut(s = -1) let(o = thin_lip[0] + plate_m, b = ybi - outlet[2] - o)
    intersection() { shell(); translate([ox(s) - o, b, -1]) cube([outlet[0] + 2 * o, yt - b, D + 2]); }
module test_shell(s = -1) translate([0, 0, D]) rotate([180, 0, 0]) test_shell_cut(s);
module test_shell_fins(s = -1) let(zr = D - max(slot_z, oz + outlet[2]), zb = D - screw_z - pad[0]/2, zt = W + 1, xs = screw_x(s)) {
    // the rim strip over the top's opening: one fin along it in the slot, clear at each end of the round pads (0.35) or
    // of the top's corner triangles (0.6), never run into either
    h = boss == "round" ? (xs[1] - xs[0] - pad[0]) / 2 - 0.35 : outlet[0]/2 - outlet[2] - shell_front_leg() - 0.6;
    fin([s * port_x - h, -(yt - W/2)], 2 * h, 0, zr - fin_gap) test_shell(s);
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
if (part == "mounted") rotate([90, 0, 0]) { shell(); door(); adapter(); }
if (part == "assembly") rotate([90, 0, 0]) { shell(); door(); adapter(); if (panel) panel_standin(); }
if (part == "shell_mounted") rotate([90, 0, 0]) shell();
if (part == "door_mounted") rotate([90, 0, 0]) door();
if (part == "panel") rotate([90, 0, 0]) panel_standin();
if (part == "bracket_left") rotate([90, 0, 0]) translate([0, explode, 0]) bracket(-1);
if (part == "test_shell_mounted") rotate([90, 0, 0]) test_shell_cut(-1);   // the test plate's shell piece, as mounted
if (part == "bracket_right") rotate([90, 0, 0]) bracket(1);
if (part == "brackets_mounted") rotate([90, 0, 0]) { shell(); door(); bracket(-1); bracket(1); }
if (part == "vent_lid_left") rotate([90, 0, 0]) translate([0, explode, 0]) vent_lid(-1);
if (part == "vent_lid_right") rotate([90, 0, 0]) vent_lid(1);
vent_cut_x = port_x;   // the section picture: everything this side of x cut away
if (part == "vent_cut") rotate([90, 0, 0]) {   // each cut alone, so the lid keeps its own colour on the cut face
    color(TEAL) intersection() { bracket(1); translate([vent_cut_x, 0, -10]) cube(200); }
    color(SAND) intersection() { vent_lid(1); translate([vent_cut_x, 0, -10]) cube(200); }
}
if (part == "vent_open") rotate([90, 0, 0]) for (s = [-1, 1]) { bracket(s); vent_lid(s, vent_open); }
if (part == "bracket_print") bracket_print(-1);   // one bracket alone, mouth down: the same either side
if (part == "vent_lid_left_print") vent_lid_print(-1);   // the test plate's lid alone: its bracket is the left outlet's
if (part == "vent_lids") for (s = [-1, 1]) translate([0, s * 26 - (wing_z + zf) / 2, 0]) vent_lid_print(s);
if (part == "brackets") for (s = [-1, 1]) translate([s * 40, 0, 0]) bracket_print(s);
if (part == "fit") { shell(); door(); }
if (part == "shell") translate([0, 0, D]) rotate([180, 0, 0]) shell();                // flat face on the bed, a turn about x
if (part == "door") translate([-cx, D/2, y_door - door_gap]) rotate([-90, 0, 0]) door();  // waste side on the bed, lip up
if (part == "adapter_mounted") rotate([90, 0, 0]) adapter();
if (part == "adapter") rotate([90 + ad_tilt, 0, 0]) translate(-ad_rim) adapter();   // the ball's rim on the bed, its line upright: a turn about x
if (part == "adapter_cut") rotate([90, 0, 0]) {   // the foot cut through the chute's middle, each part alone so it keeps its colour
    color(SAND) intersection() { shell(); translate([cx, -400, -50]) cube(400); }
    color(INK) intersection() { door(); translate([cx, -400, -50]) cube(400); }
    intersection() { adapter(); translate([cx, -400, -50]) cube(400); }
    if (panel) panel_standin();
}
if (part == "section") section();
// the test print's view only: the left bracket and vent lid lifted straight up off the shell by `explode`
explode = 0;
// the joint cut through the right outlet's middle, flat: x out from the panel, y up
if (part == "joint_cut") for (m = [0, 1]) color(m ? TEAL : SAND) linear_extrude(m ? 1.1 : 1) projection(cut = true) rotate([0, 90, 0]) translate([-port_x, 0, 0]) if (m) bracket(1); else shell();
