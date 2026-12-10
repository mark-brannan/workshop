// A study beside model.scad, not a print: two captive hinges for the gravity vent lid, drawn on a plain stand-in of
// the outlet. Every number is pencil. `shop build` reads model.scad and part-*.scad only, so this file makes no 3MF;
// assembly.py draws it as out/k2-rear-exhaust_vent-hinge-concept_3d.html.
// Frame: x across the outlet, 0 at one side wall's inside; y from the inside of the front wall (the wall away from the
// printer's panel) toward the panel-side wall; z up, toward the outlet's mouth.
//   cone:  "lid between centres". A cone point under each end of the lid, tips pointing out at the side walls, each in a
//          boss on its wall: a V floor under the cone, a roof over it, a closed end toward the front wall, a level run
//          toward the panel and a way in open upward at the run's far end.
//   knife: the knife of today's lid, taller, the foot of each end cut back at 45 degrees over a 45 degree ramp at its
//          wall (notes/saddle-shoulder-options.md, C2), in a V saddle with a cap over the knife's end.
// Both stop on a nub under the tail's tip that lands on a ledge on the front wall, and both go in tilted from the
// panel side. In both the lid is narrow, between the bosses or caps, from its tail to a little past the pivot: a
// tilted lid sliding home would otherwise cut through whatever stands near its pivot.

hinge = "cone";    // [cone, knife]
part = "both";     // [both, bracket, lid, lid_print, bracket_print]
pose = 0;          // degrees open about the pivot: the long side rises, the tail drops
slide = 0;         // mm the lid is moved toward the panel-side wall, along the way in
lift = 0;          // mm the lid is raised

/* [The outlet's stand-in: four plain walls, no floor] */
in_x = 59.3;       // inside, across
in_y = 44.3;       // inside, front wall to panel-side wall
wall = 1.85;
tall = 38;         // 13 below the lid's underside to carry the stop, 25 above it to the mouth, as model.scad's outlet
lid_z = 13;        // the lid's underside, shut

/* [Lid] */
lid_t = 1;
gap = 0.4;         // the long side to each side wall and to the panel-side wall; the narrow part to each boss or cap
tail_gap = 2;      // the tail's end to the front wall
bar = [40, 6, 5];  // the counterweight under the tail: across, along, down
bar_in = 1;        // the bar's near face, back from the pivot
pivot_y = 11.5;    // the pivot, from the front wall

/* [Stops, both hinges] */
stop_open = 45;    // the nub under the tail's tip lands on the ledge here
ledge_open = 65;   // with the nub cut off, the tail's tip lands on the ledge here
nub = [12, 1.5];   // across, along the tail
ledge = [16, 6, 2]; // on the front wall: across, out, thick
lip = [4, 0.2];    // over the tail's end, on the front wall: out, clear of the lid's top
run = 4;           // the way in, panel-side of the pivot's home

/* [Cone hinge] */
pivot_drop = 3.5;  // the cones' axis, below the lid's underside
cone = [0.4, 2.4, 2]; // tip radius, base radius, length: 45 degrees
boss_out = 2.4;    // each boss, out from its side wall
boss_wall = 1.2;   // the least of the boss left round the groove's wide end
seat_air = 0.05;   // under the cone, on the V floor (drawn apart; it bears there)
roof_air = 0.3;    // over the cone: the lid lifts this far and no further
detent = 0.4;      // a ridge on the floor the cone must climb to leave its home: more than roof_air, so a snap
detent_y = 1.5;    // the ridge's crest, panel-side of the cone's home
detent_r = 0.8;
relief = 2;        // the lid is narrow from its tail to this far panel-side of the pivot

/* [Knife hinge] */
knife = [3, 12];   // tall (the pivot below the lid's underside), half angle
knife_end = 0.6;   // the knife's end, out from each side wall
taper = 1.2;       // the lowest part of each end is cut back at 45 degrees, this tall: its edge ends this much further in
ramp_air = 0.3;    // between that cut and the ramp, the lid centred: the ramps guide, they do not carry
bear = 1.4;        // of the knife's edge lies on the V's floor, past the ramp
v_front = [20, 0.6]; // the V's panel-side flank: degrees off vertical, and its height, which the tilted knife climbs on the way in
v_margin = 3;      // the back flank lies this many degrees past the open knife's own flank
back_lip = 2;      // the back flank's height over the V's floor; under a lid plate it could be no more than about 1.45
saddle_t = 2;      // the saddle under the V
cap = [3.2, 0.5, 6, 0.4]; // over each knife end: out from the wall, clear of the knife, and how far it runs toward the
                   // front wall and toward the panel from the pivot
relief_knife = 5.2; // the lid is narrow this far panel-side of the pivot: its top swings back under the cap's line

$fn = 64;
e = 0.01;
tail = pivot_y - tail_gap;                        // the tail's tip, back from the pivot
function drop(h) = h == "knife" ? knife[0] : pivot_drop;
function axis_z(h) = lid_z - drop(h);
function ledge_z(h) = axis_z(h) - tail * sin(ledge_open) + drop(h) * cos(ledge_open);        // the ledge's top
function nub_len(h) = drop(h) - (ledge_z(h) - axis_z(h) + tail * sin(stop_open)) / cos(stop_open);
function narrow(h) = (h == "knife" ? k_edge + bear : boss_out) + gap;                        // the narrow part's edge, out from each wall
function wx(k, d) = k ? in_x - d : d;             // d out from side wall k
// children drawn along local z run inward from d out of side wall k; a turn, the same shape each side
module inward(k, d) translate([wx(k, d), 0, 0]) rotate([0, k ? -90 : 90, 0]) children();

// ---- cone hinge
pz = axis_z("cone");
tip_x = boss_out + gap - cone[2];                 // the cone's tip, out from its side wall
grow = (seat_air + roof_air) / 2;                 // the groove is the cone, this much larger in radius,
rise = (roof_air - seat_air) / 2;                 // and this much higher
function groove_r(d) = cone[0] + d - tip_x + grow;
// the groove's section, the cone grown, at dy along the run and dz up
module h_groove(k, dy = 0, dz = 0) let(d0 = 0.5, d1 = boss_out + 0.3)
    translate([0, pivot_y + dy, pz + rise + dz]) inward(k, d0) cylinder(r1 = groove_r(d0), r2 = groove_r(d1), h = d1 - d0);
module h_boss(k) let(r = groove_r(boss_out), y0 = pivot_y - r - boss_wall, y1 = pivot_y + run + r + boss_wall,
                     z0 = pz + rise - r - boss_wall, z1 = lid_z - seat_air,
                     floor0 = pz + rise - groove_r(0),                       // the V floor's line, at the wall
                     sink = (detent_r - (detent + seat_air) / sqrt(2)) * sqrt(2)) {
    difference() {
        translate([wx(k, k ? boss_out : -e), y0, z0]) cube([boss_out + e, y1 - y0, z1 - z0]);
        hull() { h_groove(k); h_groove(k, run); }                            // home, closed and round, and the level run
        hull() { h_groove(k, run); h_groove(k, run, 20); }                   // the way in, open upward
    }
    intersection() {                                                         // the detent: a ridge across the floor
        translate([wx(k, k ? boss_out : -e), y0, z0]) cube([boss_out + e, y1 - y0, z1 - z0]);
        translate([wx(k, 0), pivot_y + detent_y, floor0 - sink]) rotate([0, k ? -135 : 135, 0])
            translate([0, 0, -2]) cylinder(r = detent_r, h = 8);
    }
}
module h_cone_ends() for (k = [0, 1]) {
    n = narrow("cone");
    hull() {                                                                 // the stalk
        translate([0, pivot_y, pz]) inward(k, n) cylinder(r = cone[1], h = 2);
        translate([wx(k, k ? n + 2 : n), pivot_y - cone[1] - 1, lid_z]) cube([2, 2 * cone[1] + 2, e]);
    }
    translate([0, pivot_y, pz]) inward(k, tip_x) cylinder(r1 = cone[0], r2 = cone[1], h = cone[2] + e);       // its cone
}

// ---- knife hinge
kz = axis_z("knife");
k_w = knife[0] * tan(knife[1]);                   // the knife's half width at the lid
k_edge = knife_end + taper;                       // the knife's edge ends here, out from each wall
v_back = stop_open + knife[1] + v_margin;         // the V's back flank, degrees off vertical: shallow, so the open knife clears it
module h_saddle(k) let(out = k_edge + bear, cy = -back_lip * tan(v_back), y1 = run + 1.2, zc = kz + knife[0] + cap[1], s = k ? -1 : 1) {
    translate([wx(k, k ? out : -e), pivot_y, kz]) rotate([90, 0, 90]) linear_extrude(out + e)             // the V and the land the knife comes in along
        polygon([[cy, -saddle_t], [cy, back_lip], [0, 0], [v_front[1] * tan(v_front[0]), v_front[1]], [y1, v_front[1]], [y1, -saddle_t]]);
    translate([0, pivot_y, kz]) inward(k, -e) cylinder(r1 = k_edge - ramp_air + e, r2 = e, h = k_edge - ramp_air);   // the ramp: a 45 degree cone about the knife's edge
    translate([wx(k, 0), pivot_y + cap[3], 0]) rotate([90, 0, 0]) linear_extrude(cap[2] + cap[3])                  // the cap: flat under, a 45 degree corbel over
        polygon([[-s * e, zc], [s * cap[0], zc], [-s * e, zc + cap[0] + e]]);
}
module h_knife() translate([0, pivot_y, kz]) intersection() {                // one knife across the lid, the foot of each end cut back at 45 degrees
    translate([knife_end, 0, 0]) rotate([90, 0, 90]) linear_extrude(in_x - 2 * knife_end) polygon([[-k_w, knife[0]], [k_w, knife[0]], [0, 0]]);
    translate([0, 2, 0]) rotate([90, 0, 0]) linear_extrude(4) polygon([[k_edge, 0], [knife_end, taper], [knife_end, knife[0] + 1],
        [in_x - knife_end, knife[0] + 1], [in_x - knife_end, taper], [in_x - k_edge, 0]]);
}

// ---- both
module h_walls() difference() {
    translate([-wall, -wall, 0]) cube([in_x + 2 * wall, in_y + 2 * wall, tall]);
    translate([0, 0, -1]) cube([in_x, in_y, tall + 2]);
}
// the pivot's seats alone, for the checks
module h_seats(h = hinge) for (k = [0, 1]) { if (h == "knife") h_saddle(k); else h_boss(k); }
module h_bracket(h = hinge) {
    h_walls();
    h_seats(h);
    translate([in_x/2 - ledge[0]/2, -e, ledge_z(h) - ledge[2]]) cube([ledge[0], ledge[1] + e, ledge[2]]);
    let(z = lid_z + lid_t + lip[1]) rotate([90, 0, 90]) linear_extrude(in_x) polygon([[-e, z], [lip[0], z], [-e, z + lip[0] + e]]);
}
// the lid: a degrees open about its pivot, s toward the panel, l up
module h_lid(a = 0, s = 0, l = 0, h = hinge) translate([0, pivot_y + s, axis_z(h) + l]) rotate([a, 0, 0]) translate([0, -pivot_y, -axis_z(h)]) {
    n = narrow(h); r = h == "knife" ? relief_knife : relief;
    translate([gap, pivot_y + r, lid_z]) cube([in_x - 2 * gap, in_y - gap - pivot_y - r, lid_t]);
    translate([n, tail_gap, lid_z]) cube([in_x - 2 * n, tail + r + e, lid_t]);
    translate([in_x/2 - bar[0]/2, pivot_y - bar_in - bar[1], lid_z - bar[2]]) cube([bar[0], bar[1], bar[2] + e]);
    translate([in_x/2 - nub[0]/2, tail_gap, lid_z - nub_len(h)]) cube([nub[0], nub[1], nub_len(h) + e]);
    if (h == "knife") h_knife(); else h_cone_ends();
}
// as they print: the lid's top face on the bed, the bracket piece's mouth on the bed; each a turn, never a mirror
module h_lid_print(h = hinge) translate([0, in_y, lid_z + lid_t]) rotate([180, 0, 0]) h_lid(0, 0, 0, h);
module h_bracket_print(h = hinge) translate([0, in_y, tall]) rotate([180, 0, 0]) h_bracket(h);

if (part == "both") { h_bracket(); h_lid(pose, slide, lift); }
if (part == "bracket") h_bracket();
if (part == "lid") h_lid(pose, slide, lift);
if (part == "lid_print") h_lid_print();
if (part == "bracket_print") h_bracket_print();
