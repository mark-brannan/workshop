// DRAFT, not for cutting: clear acrylic dry box round the old K2 Plus spool holder on its beam. Six flat panels, solvent welded.
// The spool's weight stays on the holder; the box only hangs round it, on its own four screws into the beam.
// x along the spindle, away from the beam's side face (x = 0); y = 0 is the beam face the holder is screwed to; z = 0 the spindle's axis.
// Sizes and their sources: README.md. Most are guesses until the tape numbers are in.
// parts: wall, door, bottom, top, left, right
mode = "2d";         // [2d, 3d]   2d is the cut sheet
part = "sheet";      // [sheet, wall_flat, wall, door, bottom, top, left, right, beam, holder, spools, screws, desiccant]

/* [The choice] */
spools = 1;
sheet = 3;           // acrylic thickness

/* [Spool] */
spool_d = 202;
spool_w = 68;
spool_bore = 52;     // it hangs on the spindle, so its centre is lower than the axis

/* [Holder and beam] */
axis_y = 110;        // spindle axis behind the face the holder is screwed to
spindle_d = 30;
reach = 118;         // spindle tip from the beam's side face
flange_d = 45;       // the spindle's tip
holder_t = 15;       // holder body lying on the beam's side face: the box stands off by this much
holder_h = 60;
beam = [40, 90];     // wide, deep

/* [Room inside] */
clear_r = 8;         // round the spool
clear_x = 8;         // each side of the spool
between = 4;         // between two spools
tip_clear = 4;       // spindle tip to the door
desiccant_h = 35;    // under the spool

/* [Holes] */
spindle_gap = 5;     // the hole passes the flange; a foam ring closes it round the spindle
screw_hole = 5;      // four wood screws through spacers into the beam
screw_in = 15;       // from the beam's front and back edges
screw_z = 70;        // above and below the axis, clear of the holder's body
exit_hole = 10.5;    // M10 push-fit with a nut
exit_dy = 70;        // toward the front, from the axis

/* [Door] */
gasket = 2;          // foam, squeezed

/* [Hidden] */
$fn = 96;
t = sheet;
stack = spools*spool_w + (spools - 1)*between;
wall_x = holder_t + t;                                                     // the wall's inside face
tip_x = max(reach, wall_x + clear_x + stack + tip_clear);                  // a longer spindle where the spools need one
in_x = max(2*clear_x + stack, tip_x - wall_x + tip_clear);
in_y = spool_d + 2*clear_r;
spool_z = -(spool_bore - spindle_d)/2;
z1 = spool_z + spool_d/2 + clear_r;
z0 = spool_z - spool_d/2 - clear_r - desiccant_h;
in_z = z1 - z0;
W = in_y + 2*t; H = in_z + 2*t;
y0 = -axis_y - W/2;                                                        // outside, back
screws = [for (y = [-screw_in, -(beam[1] - screw_in)], z = [-screw_z, screw_z]) [y, z]];
echo(outside = [in_x + 2*t + gasket, W, H], spindle_needed = tip_x, spindle_have = reach);

// flat panels, lower left corner at the origin
module wall_2d() difference() {
  square([W, H]);
  translate([W/2, t - z0]) circle(d = flange_d + spindle_gap);
  for (s = screws) translate([s[0] - y0, s[1] - z0 + t]) circle(d = screw_hole);
}
module door_2d() square([W, H]);
module bottom_2d() square([in_x, W]);
module top_2d() difference() { square([in_x, W]); translate([clear_x + stack/2, W/2 + exit_dy]) circle(d = exit_hole); }
module side_2d() square([in_x, in_z]);

module cut_sheet(g = 10) {
  wall_2d();
  translate([W + g, 0]) door_2d();
  translate([0, H + g]) { bottom_2d(); translate([in_x + g, 0]) top_2d(); for (i = [2, 3]) translate([i*(in_x + g), 0]) side_2d(); }
}

// each panel turned from the sheet to its place
module across(x) translate([x, y0, z0 - t]) rotate([90, 0, 90]) linear_extrude(t) children();
module level(z) translate([wall_x, y0, z]) linear_extrude(t) children();
module along(y) translate([wall_x, y, z0]) rotate([90, 0, 0]) linear_extrude(t) children();

module spool_at(x) translate([x, -axis_y, spool_z]) rotate([0, 90, 0]) difference() { cylinder(d = spool_d, h = spool_w); translate([0, 0, -1]) cylinder(d = spool_bore, h = spool_w + 2); }

if (part == "sheet") { if (mode == "2d") cut_sheet(); else linear_extrude(t) cut_sheet(); }
if (part == "wall_flat") linear_extrude(t) wall_2d();
if (part == "wall") across(holder_t) wall_2d();
if (part == "door") across(wall_x + in_x + gasket) door_2d();
if (part == "bottom") level(z0 - t) bottom_2d();
if (part == "top") level(z1) top_2d();
if (part == "left") along(y0 + t) side_2d();
if (part == "right") along(y0 + W) side_2d();
if (part == "beam") translate([-beam[0], -beam[1], z0 - 80]) cube([beam[0], beam[1], in_z + 160]);
if (part == "holder") {
  translate([0, -axis_y - spindle_d/2, -holder_h/2]) cube([holder_t, axis_y + spindle_d/2 + 5, holder_h]);
  translate([-beam[0] + 5, 0, -holder_h/2]) cube([beam[0], 5, holder_h]);
  translate([holder_t - 1, -axis_y, 0]) rotate([0, 90, 0]) cylinder(d = spindle_d, h = tip_x - holder_t + 1);
  translate([tip_x - 4, -axis_y, 0]) rotate([0, 90, 0]) cylinder(d = flange_d, h = 4);
}
if (part == "spools") for (i = [0:spools - 1]) spool_at(wall_x + clear_x + i*(spool_w + between));
if (part == "screws") for (s = screws) translate([-25, s[0], s[1]]) rotate([0, 90, 0]) { cylinder(d = 4, h = 25 + wall_x + 3); translate([0, 0, 25]) cylinder(d = 12, h = holder_t); translate([0, 0, 25 + wall_x]) cylinder(d = 8, h = 3); }
if (part == "desiccant") translate([wall_x + 5, -axis_y - 60, z0]) cube([in_x - 10, 120, desiccant_h - 5]);
