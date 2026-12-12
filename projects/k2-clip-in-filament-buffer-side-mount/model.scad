// K2 Plus clip-in filament buffer side mount: the owner's mount (Printables 1877354), redrawn from its mesh
// (ref_mount_body.stl, ref_mount_tab.stl) so the plate can thin and the clips can grow root fillets.
// Use pose: plate on XY, plate top at z = plate_t (plate_t_under with the holes behind the buffer), clips standing in +Z. Every clip, hook and hole is where the
// owner's mesh has it, measured from the plate top.
// Print pose: turned 45° about Y onto the plate's chamfered outer edge, so every layer crosses a clip at 45°
// instead of along its root, and every hook underside, wall face and the plate underside slopes at 45°.
// Two breakaway fins, objects of their own, stand under the plate; two more stand on the plate top under the upper hooks' tips.
// parts: buffer-side-mount, fin-high, fin-low, hook-fin-front, hook-fin-back
include <BOSL2/std.scad>

/* [Plate] */
plate_t = 2.5;        // was 5.0 in the owner's mesh; owner 2026-12-04: "only needs to be ~2.5 (but solid)"
plate_x0 = 19.93;     // plate's outer edges in X (the clips' outer faces)
plate_w = 41;
plate_l = 120;
plate_corner = 1;     // outline corner radius
tab_r = 25;           // the screw tab: quarter circles of this radius from x 0, y 20..100
tab_y = [45, 75];     // tab arc centres, and the screw holes' Y
hole_x = 10;
hole_d = 4.3;         // the owner's, measured off the mesh
/* [Holes behind the buffer (owner, 2026-12-08): pencil] */
mount_holes = "tab";  // [tab, under] under: no side tab; eight countersunk holes behind the buffer in a 30 grid, two
                      // columns of four: any two neighbours fit the printer's two screws, upright or level
under_x = [25.43, 55.43]; // 30 apart, centred on the buffer
under_y = [17.5, 47.5, 77.5, 107.5]; // 30 apart; 2.5 off centre so each countersink clears the end walls and clips
plate_t_under = 4.0;  // a 90° countersink for an M4 flat head (8.4 across, 2.5 deep) leaves 1.5 of land
sink_d = 9.0;         // countersink across at the plate top: the head sits flush or just under
bed_chamfer = 2.0;    // on the outer bottom edge at +X: the strip the print pose stands on, 2.8 wide

/* [Clips: the four hooked arms] */
clip_t = 3;           // X; inner faces at 22.93 and 57.93, 35 apart, as the owner's
clip_w = 10;          // Y
clip_y = [23, 87];
clip_h = 28.33;       // plate top to clip top
hook_under = 25;      // plate top to each hook's flat catch face
hook_reach = 4.5;     // catch face beyond the clip's inner face
hook_rise = 2.39;     // lead-in ramp: from the hook's tip back to the clip face
clip_top_chamfer = 0.8;
fillet_end = 3;       // root fillet on each clip's Y ends (nothing mates there)
fillet_in = 1;        // root fillet on each clip's inner face, where the buffer's corner sits: pencil

/* [Locating walls at the ends] */
wall_h = 24.9;
wall_t = 3;
wall_end_l = 7.5;     // the L walls at y 0: leg along X
wall_side_l = 13;     // the L walls at y 0: leg along Y
wall_bar_l = 10.5;    // the straight walls at y 120
wall_fillet = 1;

/* [Breakaway fin, print pose] */
fin_x = [53.1, 36.8];  // use-pose X under the plate: they meet it about 4 and 16 up, so the centre of mass of every layer
                      // printed so far stays over the bed strip and the fins already reached (README: Print)
fin_t = 1.0;
fin_tip_t = 0.6;
fin_tip_h = 1.5;
fin_gap = 1.0;        // fin top below the plate underside, vertical (0.71 square to it); owner 2026-12-03: ~1 not 0.5
fin_edge = 0.6;       // fin ends this far inside the plate's free ends
rib_w = 0.5;         // along Y
rib_t = 0.5;         // across the fin, inside its 0.6 top
rib_pitch = 5;
foot_h = 0.6;
function foot_side(h) = min(3.0, max(1.6, 0.12 * h));

$fn = 64;
pt = mount_holes == "under" ? plate_t_under : plate_t;   // the plate top stays the datum: clips and walls stand on it
e = 0.01;
pe = 0.02;
sink = 0.05;         // uprights start this far inside the plate, so no faces only touch
xin_l = plate_x0 + clip_t;                 // left clips' inner face
xin_r = plate_x0 + plate_w - clip_t;       // right clips' inner face
plate_x1 = plate_x0 + plate_w;

module outline() offset(r = -2) offset(r = 2) offset(r = plate_corner) offset(delta = -plate_corner) union() {
    translate([plate_x0 - pe, 0]) square([plate_w + 2 * pe, plate_l]);   // 0.02 proud of the uprights, so no faces only touch
    if (mount_holes == "tab") intersection() {
        hull() for (y = tab_y) translate([tab_r, y]) circle(tab_r);
        translate([0, tab_y[0] - tab_r]) square([plate_x0 + 1, tab_y[1] - tab_y[0] + 2 * tab_r]);
    }
}

module plate() difference() {
    linear_extrude(pt) outline();
    if (mount_holes == "tab") for (y = tab_y) translate([hole_x, y, -e]) cylinder(d = hole_d, h = pt + 2 * e);
    else for (x = under_x, y = under_y) translate([x, y, 0]) {
        translate([0, 0, -e]) cylinder(d = hole_d, h = pt + 2 * e);
        translate([0, 0, pt - (sink_d - hole_d) / 2]) cylinder(d1 = hole_d, d2 = sink_d, h = (sink_d - hole_d) / 2 + e);
        translate([0, 0, pt]) cylinder(d = sink_d, h = 1);
    }
    // the bed strip: a 45° chamfer along the outer bottom edge at +X
    translate([plate_x1 + pe, plate_l / 2, 0]) rotate([0, 45, 0]) cube([bed_chamfer * sqrt(2), plate_l + 2 * e, bed_chamfer * sqrt(2)], center = true);
}

// A concave root fillet of radius r along +X from 0 to len, in the corner of an upright face at y 0 (the
// upright on +Y) and the floor at z 0, filling toward -Y.
module fillet(len, r) difference() {
    translate([0, -r, -e]) cube([len, r + e, r + e]);
    translate([-e, -r, r]) rotate([0, 90, 0]) cylinder(r = r, h = len + 2 * e);
}

// Root fillets round an upright box x0..x1, y0..y1 standing at z0, on the sides named in "LRFB".
module root_fillets(x0, x1, y0, y1, z0, sides, r) {
    if (search("F", sides) != []) translate([x0, y0, z0]) fillet(x1 - x0, r);
    if (search("B", sides) != []) translate([x1, y1, z0]) rotate([0, 0, 180]) fillet(x1 - x0, r);
    if (search("R", sides) != []) translate([x1, y0, z0]) rotate([0, 0, 90]) fillet(y1 - y0, r);
    if (search("L", sides) != []) translate([x0, y1, z0]) rotate([0, 0, -90]) fillet(y1 - y0, r);
}

// A clip built for the left side, inner face at x 0 facing +X, Y from 0; z from the plate top.
module clip() {
    translate([-clip_t, 0, -sink]) cuboid([clip_t, clip_w, clip_h + sink], anchor = BOT + LEFT + FRONT, chamfer = clip_top_chamfer, edges = TOP);
    root_fillets(-clip_t, 0, 0, clip_w, 0, "FB", fillet_end);
    root_fillets(-clip_t, 0, 0, clip_w, 0, "R", fillet_in);
    // the hook: flat catch face hook_under up, lead-in ramp back to the face
    translate([0, clip_w, hook_under]) rotate([90, 0, 0]) linear_extrude(clip_w)
        polygon([[-e, 0], [hook_reach, 0], [-e, hook_rise]]);
}

// A locating wall from x0..x1, y0..y1, standing on the plate top, with root fillets on the named inner sides.
module wall(x0, x1, y0, y1, sides) {
    translate([x0, y0, pt - sink]) cuboid([x1 - x0, y1 - y0, wall_h + sink], anchor = BOT + LEFT + FRONT, chamfer = 0.5, edges = TOP);
    root_fillets(x0, x1, y0, y1, pt, sides, wall_fillet);
}

module mount() union() { plate(); uprights(); }

module uprights() {
    // the four clips: the right pair is the left pair turned 180° about Z through the plate's centre
    for (turn = [0, 180]) translate([plate_x0 + plate_w / 2, plate_l / 2, 0]) rotate([0, 0, turn])
        translate(-[plate_x0 + plate_w / 2, plate_l / 2, 0]) for (y = clip_y) translate([xin_l, y, pt]) clip();
    // the L walls at y 0 and the straight walls at y 120, each at its own coordinates
    wall(plate_x0, xin_l, 0, wall_side_l, "RB");
    wall(plate_x0, plate_x0 + wall_end_l, 0, wall_t, "RB");
    wall(xin_r, plate_x1, 0, wall_side_l, "LB");
    wall(plate_x1 - wall_end_l, plate_x1, 0, wall_t, "LB");
    wall(plate_x0, plate_x0 + wall_bar_l, plate_l - wall_t, plate_l, "RF");
    wall(plate_x1 - wall_bar_l, plate_x1, plate_l - wall_t, plate_l, "LF");
}

// Print pose: a turn of 45° about Y, standing on the chamfer strip at z 0.
lift = (plate_x1 + pe - bed_chamfer) / sqrt(2);
module print_pose() translate([0, 0, lift]) rotate([0, 45, 0]) children();

module fin(fx) {
    xc = fx / sqrt(2);                      // fin centre in print X
    top = lift - fx / sqrt(2) - fin_gap;    // plate underside there, less the gap
    len = plate_l - 2 * fin_edge;
    fs = foot_side(top);
    translate([0, fin_edge, 0]) {
        rotate([90, 0, 0]) translate([0, 0, -len]) linear_extrude(len) polygon([
            [xc - fs, 0], [xc + fs, 0],
            [xc + fin_t / 2, foot_h + fs - fin_t / 2], [xc + fin_t / 2, top - fin_tip_h],
            [xc + fin_tip_t / 2, top], [xc - fin_tip_t / 2, top],
            [xc - fin_t / 2, top - fin_tip_h], [xc - fin_t / 2, foot_h + fs - fin_t / 2],
        ]);
        // ribs: from the fin top up to the plate underside, stopping 0.02 short, so fin and part stay two objects
        n = floor(len / rib_pitch);
        for (i = [0:n]) translate([0, (len - rib_w) * i / n, 0]) difference() {
            translate([xc - rib_t / 2, 0, top - 0.3]) cube([rib_t, rib_w, fin_gap + 1.3]);
            print_pose() translate([-100, -100, -0.02 * sqrt(2)]) cube([300, 400, 100]);
        }
    }
}

// A breakaway fin under one upper hook's tip (the left clips': turned 45°, their tips hang lowest, in mid-air).
// It stands on the plate top, both ends touching only at 0.5 ribs across a fin_gap: posts at its foot, ribs at its top.
hook_fin_foot = 6;   // foot across X, print pose: its underside parallels the plate top, fin_gap above it
hook_rib_pitch = 2;  // along Y: the hook's first layers and the fin's foot span under 2 between ribs
hook_rib_l = 1.5;    // across X under the catch face, from 0.2 inside the tip: the rib stays a line wide in the layers
                     // where the hook's tip first grows one, so no layer between them is empty
module hook_fin(y0) {
    xt = (xin_l + hook_reach + pt + hook_under) / sqrt(2);    // the hook's tip in print X, Z
    zt = lift + (pt + hook_under - xin_l - hook_reach) / sqrt(2);
    function under(x) = lift + pt * sqrt(2) - x + fin_gap;   // the fin's underside: the plate top, fin_gap up
    top = zt - fin_gap;
    xl = xt - hook_fin_foot;
    xf = xt - fin_t;                                         // right face under the tip; left face fin_t in
    xr0 = xt - 0.2 - hook_rib_l;                             // the ribs' left side, under the catch face
    n = ceil((clip_w - 0.6 - rib_w) / hook_rib_pitch);
    ys = [for (i = [0:n]) 0.3 + (clip_w - 0.6 - rib_w) * i / n];
    intersection() {
        translate([0, y0, 0]) union() {
            // the fin's top widens leftward at 45° to carry the ribs: flat, fin_gap under the tip
            rotate([90, 0, 0]) translate([0, 0, -clip_w]) linear_extrude(clip_w) polygon([
                [xl, under(xl)], [xt, under(xt)], [xt, top], [xr0 - 0.05, top], [xf, top - (xf - xr0 + 0.05)],
                [xf, under(xl) + (xf - xl)],
            ]);
            for (y = ys) {
                // ribs up to the catch face; posts down to the plate top: both trimmed 0.02 short below
                translate([xr0, y, top - 0.3]) cube([hook_rib_l, rib_w, fin_gap + hook_rib_l + 1]);
                for (x = [xt - rib_t - 0.05, xl + 1]) translate([x, y, under(x + rib_t) - fin_gap - 0.5]) cube([rib_t, rib_w, fin_gap + 1.3]);
            }
        }
        print_pose() translate([-100, -100, pt + 0.02]) cube([300, 400, hook_under - 0.04]);
    }
}

part = "print";  // [print, use]
breakaway_fins = "on";  // [on, off, only] shop build exports the fin as its own object
if (part == "use") mount();
else {
    if (breakaway_fins != "only") print_pose() render() mount();
    if (breakaway_fins != "off") { for (fx = fin_x) fin(fx); for (y = clip_y) hook_fin(y); }
}
