// DIN-rail bench stand: one end bracket of a pair, holding four TS35 rails.
// parts: bench-stand-bracket
// Two rails cross the sloped front face, one above the other; the third lies flat on the foot, in front of them;
// the fourth lies flat inside the frame at the back, under the face, for AC gear: a small PSU, terminals, relays.
//
// After Szmalu's "DIN Rail Stand KIT" (Thingiverse 3609072, CC BY-NC; its top, above the crossbar, is cut from its mesh and used as is: szmalu_top.scad).
// Every rail is held as the original holds its top rail, by that holder lifted from the original's outline: two hooks
// round the lips, the channel open between, no screw. The bars are the original's: a solid 3 mm post, face, crossbar
// and diagonal, and a ladder foot, two 3 mm strips with a slot between. Face rails are set into the face as the
// original's; a diagonal from just below the lower rail's centre to the back rail's holder makes a triangle with the face and foot.
//
// The profile is drawn in 2D with x toward the front of the desk and y up, then extruded bracket_t:
// print flat, as modelled; view="assembly" stands two brackets up with rails and module envelopes;
// view="gauge" is one rail holder, thin, to check the rail's fit before the bracket prints.
//
// One bracket of the pair can be the inlet bracket instead: the same bracket with a closed box on it for a C14 mains
// inlet with fuse and switch, in the back post above the back rail, facing back. The box opens at the bracket's outer
// side, under a screwed lid. part-inlet.scad prints that bracket and its lid; view="inlet-assembly" shows the stand with it.

include <szmalu_top.scad>   // the original's top, used as is

/* [View] */
view = "part";            // "part" (print), "assembly", "gauge", "inlet" (print) or "inlet-assembly"

/* [Frame] */
a = 60;                   // sloped face, degrees above the desk; modules lean back 90 - a
bar_w = 10;               // width of the foot, a ladder as the original's: two 3 strips, a 4 slot
strip = 3;                // each of a ladder bar's two strips; the slot between is bar_w - 2 strip
rung_pitch = 70;          // a rung across the ladder slot at least this often
bracket_t = 20;           // thickness of the plate (print height), across the rail
strut = 3;                // back post, face, crossbar and diagonal: solid, 3 wide in the profile, as the original's

/* [Rails] */
s1 = 106.5;                  // tier 1 rail centre, along the face from its foot
pitch = 70;              // tier 2 sits this far above tier 1, along the face
flat_x = 108.5;             // flat rail centre, from the back of the stand
back_x = 21.5;              // back (AC) rail centre: its block flush with the post's back, never behind it

/* [Rail holder] the original's, lifted from its top rail: two hooks round the lips, the channel open between */
rail_clr = 0.3;           // our slot cut each side of the 1 mm rail sheet, inside the original's own
block_wall = 4;           // holder beyond each rail lip
cover = 3;                // holder over the rail's lips, outward
holder_under = 6;         // holder below the rail's base

/* [Module envelope, for the assembly view and the clearance test] */
mod_h = 60;               // module height, across the rail (guess: the small boards planned, not 90 standard DIN gear)
mod_d = 45;               // module depth out from the rail base (guess: buck/boost boards, meters)
back_mod_d = 55;          // the back rail's modules: a small DIN PSU (~55 deep, from memory), terminals, relays (guess)
rail_len = 300;           // rail length in the assembly view

/* [Power inlet] MEASURE HERE: every size of the inlet and the gland is pencil, no part is chosen; the box follows from these */
inlet_l = 47;             // cutout, along the rail
inlet_w = 27.5;           // cutout, up the post
inlet_screws = 40;        // its two screws, centre to centre, one above and one below the cutout
inlet_flange_l = 52;      // flange, along the rail
inlet_flange_w = 50;      // flange, up the post, over its two ears
inlet_body_d = 30;        // body behind the panel
inlet_tab_d = 10;         // tabs behind the body
gland_d = 18.6;           // PG11 cord gland's hole
gland_nut = 24;           // its nut and head, across the flats
gland_head_h = 22;        // its head, on the rail side of the box floor

/* [Inlet box] */
box_floor = 3;            // against the modules' side
box_y0 = 24;              // underside: 3.5 over the back rail's holder, which must stay free to flex
box_y2 = 69;              // top, forward of box_x1: 3 under the tier 1 holder
box_x1 = 34;              // the top steps down from here
box_x2 = 82;              // front wall; above it the sloped face is the front wall
inlet_z = 4;              // cutout starts this far up from the print bed, and ends this far under the lid
gland_x = 65;             // between the back rail's and the flat rail's modules, so the cord meets neither
gland_y = 44;
lid_t = 3;
lid_lip = 3;              // the lid's lip hangs this far into the box
lid_clr = 0.3;            // lip and tongue, each side
box_pilot = 2.6;          // M3 self-tapping screws: four in the lid, two in the inlet's ears
lid_hole = 3.4;
boss_d = 8;

/* [Gauge] */
gauge_t = 10;             // gauge print height

/* [Hidden] */
$fn = 48;
e = 0.01;
u = [-cos(a), sin(a)];            // up the face
n = [sin(a), cos(a)];             // out of the face (toward the user)
top_in = 9;                                         // the face's outer line meets the flat top this far forward of the post's back, as the original
rail_top = 25;                                      // top rail centre, this far down the face from that corner, as the original
face_len = s1 + pitch + rail_top;
foot0 = [top_in - (strut / 2) * sin(a) + face_len * cos(a), bar_w / 2];   // face centreline at its foot
top = foot0 + face_len * u;                           // the corner: face meets the post
foot_len = flat_x + mod_h / 2 + 10;
foot_x0 = min(bar_w / 2, back_x - 17.5 - block_wall + bar_w / 2);   // foot runs back under the back rail's block
top_y = top[1] + (strut / 2) * cos(a);              // flat top: post, top block and face flush, as the original
post_top = [strut / 2, top_y - strut / 2];
post_foot = [strut / 2, bar_w / 2];
foot_end = [foot_len, bar_w / 2];

function edge(s) = foot0 + s * u + (strut / 2 - 7.5 - cover) * n;  // rail base, set into the face so the block's outer side is flush with it, as the original

// rail seats: base point and outward direction
seats = [[edge(s1), n], [edge(s1 + pitch), n], [[flat_x, bar_w], [0, 1]], [[back_x, bar_w], [0, 1]]];
own = [seats[0], seats[2], seats[3]];             // seats with our own block; the top rail is held by the original's top
function local(c, o, x, y) = c + x * [o[1], -o[0]] + y * o;
below = 8;                                          // braces meet a block this far below the rail's centre line
cross_y = local(edge(s1 + pitch), n, 17.5 + block_wall, -bar_w)[1] - strut / 2;   // crossbar's top meets the top block's bottom, as the original
function face_x(y) = foot0[0] - (y - foot0[1]) / tan(a);
j1 = local(edge(s1), n, below, -bar_w / 2);          // diagonal meets the tier 1 block, inside
k0 = [back_x + 17.5 + block_wall - bar_w / 2, bar_w + 7.5 + cover - bar_w / 2];   // back rail block, upper front corner

module bar(p, q, w = bar_w) hull() { translate(p) circle(d = w); translate(q) circle(d = w); }

// local frame at a seat: +y out of the rail (toward the module), +x across the rail's width
module at(c, o) translate(c) rotate(atan2(o[1], o[0]) - 90) children();

module rail2d() polygon([[-17.5, 7.5], [-17.5, 6.5], [-12.5, 6.5], [-12.5, 0], [12.5, 0], [12.5, 6.5], [17.5, 6.5],
                         [17.5, 7.5], [11.5, 7.5], [11.5, 1], [-11.5, 1], [-11.5, 7.5]]);
// the original's holder round its top rail, in that rail's local frame (seats[1] is where the original's top holds it)
module block2d() intersection() {
    translate([-17.5 - block_wall, -holder_under]) square([35 + 2 * block_wall, holder_under + 7.5 + cover]);
    rotate(90 - atan2(n[1], n[0])) translate(-(edge(s1 + pitch) - [0, top_y])) szmalu_top();
}

module ladder_slot(p, q) {
    d = q - p; L = norm(d); k = ceil((L - 2 * bar_w) / rung_pitch);
    difference() {
        bar(p + bar_w * d / L, q - bar_w * d / L, bar_w - 2 * strip);
        for (i = [1 : k - 1]) translate(p + (bar_w + i * (L - 2 * bar_w) / k) * d / L)
            rotate(atan2(d[1], d[0])) square([strip, bar_w], center = true);
    }
}

module profile() {
    difference() {
        union() {
            bar([foot_x0, bar_w / 2], foot_end);   // foot, on the desk, flush with the back of the post
            bar(post_foot, post_top, strut);     // back post
            bar(foot0, top, strut);              // sloped face
            bar(j1, k0, strut);                  // diagonal, tier 1 holder to back rail holder
            for (s = own) at(s[0], s[1]) block2d();
        }
        difference() {
            union() {
                ladder_slot([back_x + 17.5 + block_wall + strip - bar_w + 2, bar_w / 2],   // one plain slot, back holder to flat holder
                            [flat_x - 17.5 - block_wall - strip + bar_w - 2, bar_w / 2]);
            }
            for (s = own) at(s[0], s[1]) offset(delta = strip) block2d();
            for (p = [foot0, post_foot, k0]) translate(p) circle(d = bar_w + 2 * strip);
        }
        for (s = own) at(s[0], s[1]) offset(delta = rail_clr) rail2d();
    }
}

module bracket() linear_extrude(bracket_t) union() {
    intersection() { profile(); translate([-1000, 0]) square([2000, top_y - szmalu_top_cut + 0.5]); }   // ours, below the original's top
    translate([0, top_y]) szmalu_top();
}

// one rail holder, thin: checks the rail's fit before the bracket prints
module gauge() linear_extrude(gauge_t) difference() {
    union() { block2d(); translate([-17.5 - block_wall, -holder_under]) square([35 + 2 * block_wall, strut]); }   // a strut joins the hooks, as the face does
    offset(delta = rail_clr) rail2d();
}

// ---- inlet bracket: the bracket with the box on it; outside the box nothing changes ----
box_h = inlet_l + 2 * inlet_z;                      // the bracket is this thick at the box, 20 elsewhere
box_y1 = box_y0 + inlet_flange_w;                   // the box's top, at the post
inlet_y = (box_y0 + box_y1) / 2;                    // the inlet's centre up the post
pad = (inlet_flange_w - inlet_w) / 2 - 1.75;        // solid behind each ear, clear of the body
assert(pad > inlet_screws / 2 - inlet_w / 2 + box_pilot / 2 - 1.75 && inlet_screws / 2 - box_pilot / 2 > inlet_w / 2, "the inlet's screws miss the solid behind its ears");
assert(inlet_flange_l > inlet_l + 2 && inlet_flange_l < box_h, "the flange must cover the cutout and stop short of the lid");
assert(inlet_body_d + inlet_tab_d + 5 < gland_x - gland_nut / 2 / cos(30), "the tabs reach the cord gland: move gland_x and box_x2 forward");
lid_screws = [[5, box_y0 + 4.5], [5, box_y1 - 4.5], [box_x2 - 5, box_y0 + 5], [68.5, box_y2 - 5]];

// the box from the side: the back post is its back wall, the sloped face closes its upper front corner
module box2d() intersection() {
    polygon([[0, box_y0], [box_x2, box_y0], [box_x2, box_y2], [box_x1 + box_y1 - box_y2, box_y2], [box_x1, box_y1], [0, box_y1]]);
    polygon([foot0 + strut / 2 * n, foot0 + strut / 2 * n + face_len * u, [-100, top_y], [-100, 0]]);
}
module corners2d() intersection() {   // solid corners: the lid's screws go in their tops, the inlet's across the back two
    box2d();
    union() {
        translate([0, box_y0]) square([10, pad]);
        translate([0, box_y1 - pad]) square([10, pad]);
        for (i = [2, 3]) hull() { translate(lid_screws[i]) circle(d = boss_d); translate(lid_screws[i] + [5, i == 2 ? -5 : 5]) circle(d = boss_d); }
    }
}
module cavity2d() offset(r = 1) offset(delta = -1) difference() {
    offset(r = 2) offset(delta = -strut - 2) box2d();
    corners2d();
}

module inlet_bracket() difference() {
    union() {
        difference() {
            bracket();   // its diagonal stops at the box and goes on below it, or it would stand behind the inlet's tabs
            translate([0, 0, box_floor]) linear_extrude(box_h) cavity2d();
        }
        linear_extrude(box_floor) box2d();
        linear_extrude(box_h) difference() { box2d(); cavity2d(); }
    }
    // the cutout is open at the top, so no edge of it hangs; the lid's tongue closes it
    translate([-1, inlet_y - inlet_w / 2, inlet_z]) cube([strut + 2, inlet_w, box_h]);
    for (s = [-1, 1]) translate([-1, inlet_y + s * inlet_screws / 2, inlet_z + inlet_l / 2]) rotate([0, 90, 0]) cylinder(d = box_pilot, h = 10);
    translate([gland_x, gland_y, -1]) cylinder(d = gland_d, h = box_floor + 2);
    for (c = lid_screws) translate([c[0], c[1], box_h - 12]) cylinder(d = box_pilot, h = 13);
}

module inlet_lid_placed() difference() {   // on the box, as used
    union() {
        translate([0, 0, box_h]) linear_extrude(lid_t) box2d();
        translate([0, 0, box_h - lid_lip]) linear_extrude(lid_lip + e) difference() {
            offset(delta = -lid_clr) cavity2d();
            offset(delta = -lid_clr - 2) cavity2d();
        }
        translate([0, inlet_y - inlet_w / 2 + lid_clr, inlet_z + inlet_l]) cube([strut, inlet_w - 2 * lid_clr, box_h - inlet_z - inlet_l + e]);
    }
    for (c = lid_screws) translate([c[0], c[1], box_h - 1]) cylinder(d = lid_hole, h = lid_t + 2);
}
module inlet_lid() translate([0, 0, box_h + lid_t]) rotate([180, 0, 0]) inlet_lid_placed();   // printed outer face down

module inlet_plate() {   // the lid lies in the corner the sloped face leaves free
    inlet_bracket();
    translate([80, 172, 0]) inlet_lid();
}

// stand-ins, in the bracket's print pose
module inlet_standin() translate([0, inlet_y, inlet_z + inlet_l / 2]) {
    difference() {
        union() {
            translate([-3, -inlet_w / 2 - 2, -inlet_flange_l / 2]) cube([3, inlet_w + 4, inlet_flange_l]);
            hull() for (s = [-1, 1]) translate([-3, s * (inlet_flange_w / 2 - 5), 0]) rotate([0, 90, 0]) cylinder(d = 10, h = 3);
            translate([0, -inlet_w / 2 + 0.2, -inlet_l / 2 + 0.2]) cube([inlet_body_d, inlet_w - 0.4, inlet_l - 0.4]);
        }
        translate([-4, -12, -22]) cube([18, 24, 17]);                       // the socket
        for (s = [-1, 1]) translate([-4, s * inlet_screws / 2, 0]) rotate([0, 90, 0]) cylinder(d = 3.5, h = 8);
    }
    for (p = [[-7, -15], [0, -11], [7, -15]]) translate([-1, p[0] - 1, p[1] - 2]) cube([16, 2, 4]);   // pins
    translate([-4, -11, -3]) cube([2, 22, 8]);                              // fuse drawer
    for (y = [-8, 0, 8], z = [-14, 14]) translate([inlet_body_d - 1, y - 0.4, z - 3]) cube([inlet_tab_d + 1, 0.8, 6]);   // tabs
}
module inlet_switch() translate([0, inlet_y, inlet_z + inlet_l / 2]) translate([-6, -9, 8]) cube([6, 18, 13]);
module gland_standin() translate([gland_x, gland_y, 0]) rotate(30) difference() {   // a flat toward each module; a corner would reach 0.4 into their space
    union() {
        translate([0, 0, -6]) cylinder(d = gland_nut / cos(30), h = 6, $fn = 6);
        translate([0, 0, -gland_head_h]) cylinder(d1 = 14, d2 = gland_nut - 2, h = gland_head_h - 6);
        cylinder(d = gland_d - 0.4, h = box_floor + 8);
        translate([0, 0, box_floor]) cylinder(d = gland_nut / cos(30), h = 5, $fn = 6);
    }
    translate([0, 0, -50]) cylinder(d = 8, h = 100);
}

module cord_standin() translate([gland_x, gland_y, -60]) cylinder(d = 8, h = 60 + box_floor + 15);   // mains flex, pencil

// ---- assembly view only ----
module ts35(len) rotate([90, 0, 0]) linear_extrude(len, center = true) rail2d();   // base on z = 0, along Y
module envelope(len, d = mod_d) translate([-mod_h / 2, -len / 2, 7.5]) cube([mod_h, len, d - 7.5]);

// place children at 2D point c, tilted so local +Z is the outward direction o; rail along Y
module at_seat(c, o) translate([c[0], 0, c[1]]) rotate([0, 90 - atan2(o[1], o[0]), 0]) children();

span = rail_len - 2 * 15;
module left_end() translate([0, -span / 2 + bracket_t, 0]) rotate([90, 0, 0]) children();   // left as seen from the front; the box faces out
module right_end() translate([0, span / 2, 0]) rotate([90, 0, 0]) children();
module rails() for (i = [0 : 3]) at_seat(seats[i][0], seats[i][1]) ts35(rail_len);
module modules(which = [0 : 3]) for (i = which) at_seat(seats[i][0], seats[i][1]) envelope(span - 2 * bracket_t, i == 3 ? back_mod_d : mod_d);

module assembly(inlet = false) {
    color("SteelBlue") left_end() if (inlet) inlet_bracket(); else bracket();
    color("SteelBlue") right_end() bracket();
    if (inlet) left_end() {
        color("LightSkyBlue") inlet_lid_placed();
        color("DimGray") { inlet_standin(); gland_standin(); cord_standin(); }
        color("Red") inlet_switch();
    }
    color("Silver") rails();
    color("Red", 0.35) modules([3]);
    color("Orange", 0.35) modules([0 : 2]);
}

show = "";                // one body of the assembly, for assembly.py
if (show == "inlet-bracket") left_end() inlet_bracket();
else if (show == "lid") left_end() inlet_lid_placed();
else if (show == "lid-off") left_end() translate([0, 0, 45]) inlet_lid_placed();
else if (show == "inlet") left_end() inlet_standin();
else if (show == "switch") left_end() inlet_switch();
else if (show == "gland") left_end() gland_standin();
else if (show == "cord") left_end() cord_standin();
else if (show == "bracket") right_end() bracket();
else if (show == "rails") rails();
else if (show == "ac-modules") modules([3]);
else if (show == "modules") modules([0 : 2]);
else if (view == "assembly") assembly();
else if (view == "inlet-assembly") assembly(inlet = true);
else if (view == "gauge") gauge();
else if (view == "inlet") inlet_plate();
else bracket();
