// K2 Plus Y: the spool and the CFS into one PTFE run to the printer. Hangs inline on its tubes; no mount.
// Paths after Printables 1166317 (one straight 2.5 bore, one gently curved leg merging into it);
// sockets M10 x 1 threaded for PC4-M10 screw-in fittings, as on Printables 1109060.
// The PTFE runs on through the fittings, deep into the body, to where the legs crowd;
// only the merge (~33 mm) is printed bore, so ASA-CF rubs less plastic.
// Print pose lying flat. Both published Ys say print vertically (their pages, read 2026-12-08). Origin: the merge point on the straight bore, +X to the printer.
// parts: y-coupler

include <BOSL2/std.scad>
include <BOSL2/threading.scad>

/* [Paths] */
bore     = 2.5;    // filament bore, as 1166317
R        = 100;    // curved leg's arc radius, tangent to the straight bore at the merge
hand     = -1;     // +1: curved leg toward +Y on the plate; -1: the mirrored Y (curve toward -Y), flat face on the bed either way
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
seat     = 3;      // PTFE pocket below each socket's thread
/* [Body] */
tube_w   = 7.5;    // tube diameter away from the sockets: 1.6 mm round the 4.3 PTFE pocket
boss_w   = 14;     // around an M10 socket (2 mm wall)
zc       = 7;      // bore height above the bed: half the boss
foot     = 3;      // half-width of the foot under each tube: 6 mm on the bed, with a full outer brim
                   // (a 3 mm foot and brim ears only, 2026-12-01, let the Ys be knocked over at layer ~45)
web_h    = 2;      // the web between the legs
/* [Zip-tie slits: each tie threads through a slit in the foot and round an adhesive tie mount] */
tie_w    = 5.2;    // along the tube: ties up to 4.8 wide
tie_z0   = 2.05;   // slit floor: the tie pulls against it, so it gets the plastic
tie_z1   = 3.65;   // slit roof: 1.6 tall for ties up to 1.3 thick; 1.2 under the PTFE pocket
tie_a_x  = 5;      // slit A: outlet waist, past the merge
tie_b_x  = -40;    // slit B: under both legs, upstream
tie_wall = [3.25, 3.5];  // a tube's wall, off its axis, at the floor and at the roof (from a section)
crowd    = 5.1;    // the PTFE pockets stop where the legs' centres are this close (4.3 + 0.8 wall)

$fn = 48;
e = 0.01;

// Curved leg centreline, from the merge (0,0) upstream: arc, then the lead, then the socket axis.
function arc_pt(a) = [-R * sin(a), hand * (R - R * cos(a))];
dir_c   = [-cos(theta), hand * sin(theta)];            // upstream direction of the lead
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

// A station is [x, y, r]: a ball of radius r on the bore axis, with a foot on the bed under it, so every
// section is round on top and leans in to an 8 mm foot at 45° or steeper.
module station(s) {
  translate([s[0], s[1], zc]) sphere(r = s[2], $fn = 48);
  translate([s[0], s[1], 0]) cylinder(r = foot, h = 0.5, $fn = 32);
}
module sweep(ss) { for (i = [0:len(ss) - 2]) hull() { station(ss[i]); station(ss[i + 1]); } }
function at(p, r) = [p[0], p[1], r];
function lerp(a, b, t) = a + (b - a) * t;

rb = boss_w / 2;        // boss radius round a socket
swell = 10;             // tube to boss, along the path

// The tube swells into each socket's boss and rounds off at the mouth; the mouth face is cut flat after.
function leg_end(floor_pt, d, rt) = [
  at(floor_pt - swell * d, rt), at(floor_pt - 0.5 * swell * d, (rt + rb) / 2 + 0.6), at(floor_pt, rb),
  at(floor_pt + (sock_l - 3) * d, rb), at(floor_pt + (sock_l + 0.6) * d, rb - 1.2)];

module body() {
  rt = tube_w / 2;   // tube radius away from the sockets
  // straight leg: inlet mouth to outlet mouth
  sweep(concat(
    [for (s = [len(leg_end([x_in, 0], [-1, 0], rt)) - 1:-1:0]) leg_end([x_in, 0], [-1, 0], rt)[s]],
    leg_end([x_out, 0], [1, 0], rt)));
  // curved leg: from the merge along the arc, then swelling into its socket
  sweep(concat([for (i = [0:24]) at(arc_steps[i], rt)], leg_end(lead_end, dir_c, rt)));
  // a thin web fills the crotch between the legs, as 1166317's does
  linear_extrude(web_h) offset(r = -4) offset(r = 4) {
    stroke([[x_in, 0], [x_out, 0]], 2 * foot - 0.4);
    stroke(concat(arc_steps, [lead_end]), 2 * foot - 0.4);
  }
}

// cut each mouth face flat, square to its socket
module mouth_cut(floor_pt, ang) {
  translate(p3(floor_pt)) rotate([0, 0, ang]) translate([-sock_l - 10, -rb - 0.5, -zc - 1]) cube([10, boss_w + 1, 2 * zc + 2]);
}

// one socket: floor at the origin, mouth along -X
module socket() {
  // M10 internal thread, mouth chamfered for a lead-in
  translate([-m10_l / 2 - seat - e, 0, 0]) rotate([0, 90, 0])
    threaded_rod(d = m10_d, l = m10_l + 2 * e, pitch = m10_p, internal = true, bevel = false, $slop = slop, $fn = 64);
  translate([-sock_l - e, 0, 0]) rotate([0, 90, 0]) cylinder(d1 = m10_d + 1.5, d2 = m10_d - 0.5, h = 1);
  // PTFE seat: the tube passes the fitting and bottoms on the 2.5 bore's step
  translate([-seat - e, 0, 0]) rotate([0, 90, 0]) cylinder(d = ptfe_hole, h = seat + 2 * e);
}

module rod(a, b, d) { hull() { translate(a) sphere(d = d, $fn = 24); translate(b) sphere(d = d, $fn = 24); } }
function p3(p) = [p[0], p[1], zc];

module bores() {
  // straight bore, inlet floor to outlet floor
  rod(p3([x_in, 0]), p3([x_out, 0]), bore);
  // curved leg
  for (i = [0:23]) rod(p3(arc_steps[i]), p3(arc_steps[i + 1]), bore);
  rod(p3(arc_steps[24]), p3(lead_end), bore);
  {
    // PTFE pockets: straight inlet to where the legs crowd; curved from its socket back along the arc to the same place;
    // outlet from its socket to just past the merge
    rod(p3([x_in, 0]), p3([-d_crowd, 0]), ptfe_hole);
    rod(p3(lead_end), p3(arc_steps[24]), ptfe_hole);
    for (i = [0:23]) if (theta * i / 24 >= a_crowd - e)
      rod(p3(arc_steps[i]), p3(arc_steps[i + 1]), ptfe_hole);
    rod(p3([x_out, 0]), p3([1, 0]), ptfe_hole);
  }
}

// One tie slit through the foot, across the tubes whose axes sit at ya < yb (at its middle), turned by ang about Z.
// The tie turns round the slit's outer edges, top and bottom, so those are rounded.
module tie_slit(x, ya, yb, ang) {
  r = 0.9;
  translate([x, 0, 0]) rotate([0, 0, ang]) rotate([90, 0, 90])
    linear_extrude(tie_w, center = true) {
      translate([ya - 10, tie_z0]) square([yb - ya + 20, tie_z1 - tie_z0]);
      for (k = [-1, 1]) let (c = k < 0 ? ya : yb) {
        // roof edge
        let (w = c + k * tie_wall[1]) difference() {
          translate([k < 0 ? w - 5 : w - r, tie_z1 - e]) square([5 + r, r]);
          translate([w - k * r, tie_z1 + r]) circle(r = r, $fn = 24);
        }
        // floor edge
        let (w = c + k * tie_wall[0]) difference() {
          translate([k < 0 ? w - 5 : w - r, tie_z0 - r + e]) square([5 + r, r]);
          translate([w - k * r, tie_z0 - r]) circle(r = r, $fn = 24);
        }
      }
    }
}
function arc_y(x) = hand * (R - sqrt(R * R - x * x));   // the curved leg's centreline over the straight bore at x
b_ang = -hand * asin(-tie_b_x / R) / 2;                 // slit B splits the angle between the legs

module y() {
  difference() {
    body();
    mouth_cut([x_in, 0], 0);
    mouth_cut(lead_end, -hand * theta);
    mouth_cut([x_out, 0], 180);
    bores();
    tie_slit(tie_a_x, 0, 0, 0);
    tie_slit(tie_b_x, min(arc_y(tie_b_x), 0), max(arc_y(tie_b_x), 0), b_ang);
    translate(p3([x_in, 0])) socket();
    translate(p3(lead_end)) rotate([0, 0, -hand * theta]) socket();
    translate(p3([x_out, 0])) rotate([0, 0, 180]) socket();
  }
}

y();
