// K2 Plus Y: the spool and the CFS into one PTFE run to the printer. Hangs inline on its tubes; no mount.
// Paths after Printables 1166317 (one straight 2.5 bore, one gently curved leg merging into it);
// sockets M10 x 1 threaded for PC4-M10 screw-in fittings, as on Printables 1109060.
// Two variants, one plate:
//   y-printed-bore  each PTFE tube stops at the bottom of its fitting's socket; filament runs printed bore between.
//   y-ptfe-deep     the PTFE runs on through the fittings, deep into the body, to where the legs crowd;
//                   only the merge (~33 mm) is printed bore, so ASA-CF rubs less plastic.
// Print pose lying flat, as both published Ys print. Origin: the merge point on the straight bore, +X to the printer.
// parts: y-printed-bore, y-ptfe-deep

include <BOSL2/std.scad>
include <BOSL2/threading.scad>

/* [Paths] */
bore     = 2.5;    // filament bore, as 1166317
R        = 100;    // curved leg's arc radius, tangent to the straight bore at the merge
theta    = 25;     // the arc turns this far, then runs straight to its socket
lead     = 13.5;   // straight run from the arc's end to the curved socket's floor
spacing  = 15;     // socket centres apart at the inlet end, as 1109060 (pencil: room for two fittings' hexes)
after    = 20;     // merge to the outlet socket's floor
/* [Sockets: PC4-M10, pencil until the fittings and the gauge agree] */
m10_d    = 10;
m10_p    = 1;
m10_l    = 8;      // thread depth; 1109060 uses 5-6
slop     = 0.1;    // BOSL2 $slop for the internal thread; part-gauge.scad tries 0.05 / 0.1 / 0.2
ptfe_hole = 4.3;   // 4 mm OD PTFE, slip
seat     = 3;      // PTFE pocket below each socket (printed-bore variant): tube end bottoms on the 2.5 step
/* [Body] */
tube_w   = 9;      // body stroke width around a path
boss_w   = 16;     // around an M10 socket (3 mm wall)
zc       = 8;      // bore height above the bed: half the boss
tube_h   = 12.5;   // body height away from the sockets
crowd    = 5.1;    // deep PTFE pockets stop where the legs' centres are this close (4.3 + 0.8 wall)
gap      = 6;      // between the two variants on the plate

$fn = 48;
e = 0.01;

// Curved leg centreline, from the merge (0,0) upstream: arc, then the lead, then the socket axis.
function arc_pt(a) = [-R * sin(a), R - R * cos(a)];
dir_c   = [-cos(theta), sin(theta)];            // upstream direction of the lead
lead_end = arc_pt(theta) + lead * dir_c;         // curved socket floor
sock_l  = m10_l + seat;                          // socket floor to mouth, along the axis
curved_mouth = lead_end + sock_l * dir_c;
// The straight socket's floor sits level (in x) with the curved one's.
x_in    = lead_end[0];
x_out   = after;

// The deep pockets stop where the two legs' centres come within `crowd` (y = d^2 / 2R on the arc).
d_crowd = sqrt(2 * R * crowd);
a_crowd = asin(d_crowd / R);
merge_end = -sqrt(2 * R * bore);                 // upstream end of the slot where the 2.5 bores part

arc_steps = [for (i = [0:24]) arc_pt(theta * i / 24)];

module stroke(pts, w) { for (i = [0:len(pts) - 2]) hull() { translate(pts[i]) circle(d = w); translate(pts[i + 1]) circle(d = w); } }

module outline() {
  // closing (grow then shrink) fills the V between the legs with a rounded crotch
  offset(r = -4) offset(r = 4) {
    stroke([[x_in, 0], [x_out, 0]], tube_w);
    stroke(concat(arc_steps, [lead_end]), tube_w);
  }
}

module boss2d(at, ang) { translate(at) rotate(ang) translate([-sock_l, -boss_w / 2]) square([sock_l, boss_w]); }

module body() {
  linear_extrude(tube_h) outline();
  // sockets stand full height (16) round the M10; the paths between are lower
  linear_extrude(2 * zc) offset(r = 1) offset(r = -1) {
    boss2d([x_in, 0], 0);
    boss2d(lead_end, -theta);
    boss2d([x_out, 0], 180);
  }
}

// one socket: floor at the origin, mouth along -X
module socket(deep_ptfe = false) {
  // M10 internal thread, mouth chamfered for a lead-in
  translate([-m10_l / 2 - seat - e, 0, 0]) rotate([0, 90, 0])
    threaded_rod(d = m10_d, l = m10_l + 2 * e, pitch = m10_p, internal = true, bevel = false, $slop = slop, $fn = 64);
  translate([-sock_l - e, 0, 0]) rotate([0, 90, 0]) cylinder(d1 = m10_d + 1.5, d2 = m10_d - 0.5, h = 1);
  // PTFE seat: the tube passes the fitting and bottoms on the 2.5 bore's step
  translate([-seat - e, 0, 0]) rotate([0, 90, 0]) cylinder(d = ptfe_hole, h = seat + 2 * e);
}

module rod(a, b, d) { hull() { translate(a) sphere(d = d, $fn = 24); translate(b) sphere(d = d, $fn = 24); } }
function p3(p) = [p[0], p[1], zc];

module bores(deep) {
  // straight bore, inlet floor to outlet floor
  rod(p3([x_in, 0]), p3([x_out, 0]), bore);
  // curved leg
  for (i = [0:23]) rod(p3(arc_steps[i]), p3(arc_steps[i + 1]), bore);
  rod(p3(arc_steps[24]), p3(lead_end), bore);
  if (deep) {
    // PTFE pockets: straight inlet to where the legs crowd; curved from its socket back along the arc to the same place;
    // outlet from its socket to just past the merge
    rod(p3([x_in, 0]), p3([-d_crowd, 0]), ptfe_hole);
    rod(p3(lead_end), p3(arc_steps[24]), ptfe_hole);
    for (i = [0:23]) if (theta * i / 24 >= a_crowd - e)
      rod(p3(arc_steps[i]), p3(arc_steps[i + 1]), ptfe_hole);
    rod(p3([x_out, 0]), p3([1, 0]), ptfe_hole);
  }
}

module y(deep) {
  difference() {
    body();
    bores(deep);
    translate(p3([x_in, 0])) socket();
    translate(p3(lead_end)) rotate([0, 0, -theta]) socket();
    translate(p3([x_out, 0])) rotate([0, 0, 180]) socket();
  }
}

// plate: printed-bore in front, deep-PTFE behind
y(false);
translate([0, -(curved_mouth[1] + boss_w / 2 + gap + boss_w / 2), 0]) y(true);
