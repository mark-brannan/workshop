// k2-nozzle-wiper, bare mount (temporary study): the two plates either side of the chute wall and the deck, nothing round the front wall.
// Datum frame (README ## Frame): origin the datum, +X outward from the chute, +Y toward the back, Z 0 the main edge.
// parts: bare-mount, s-spring

spring = true;         // a Bambu-style S spring and tube ears under the tube, inside the chute (photos/bambu-spring-tube-*.png), its own piece on a 45° rail at the inner plate's foot
piece = "both";        // [both, mount, spring] which bodies
explode = 0;           // the spring piece slid this far along +Y, its way off the rail, for the exploded view
with_tube = false;     // the PTFE tube at the Spec, a stand-in for the views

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
deck_r = 2.0;                  // the deck's chute-side top edge rounded (owner, 2026-12-07)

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
s_thick = false;               // the alternative to the slope: the S's chute face out to the band's end, 9.8 out (about twice as stiff)
s_back_flat = true;            // the S's back out to the band's back, 0.2 off the plate, so the piece prints flat on its back, ears up, as spring A did (pencil)
band_slope = 30;               // past the S the band's top falls at this angle below level to its end: between flat and 45° (owner, 2026-12-07: "a shallower angle")
s_y = [tube_y[0] - ear_t, tube_y[1] + ear_t];
bar1 = tube_z - ear_d / 2;     // top of the tube bar
bar2 = bar1 - s_t - s_gap;     // top of the middle bar
base_top = bar2 - s_t - s_gap; // the S's foot: the hook band's top

// The 45° rail: the brush cartridge's, as model.scad draws it (rail2d, bt_rail, bt_pass, bt_hook_top), turned to face chute-ward
// off the inner plate's chute face at its foot; the proven shape, never resized (owner, 2026-12-07). u: out from that face, into
// the chute. The piece slides on along Y, no end stop (owner: "No stop. We don't need it"); its lip under the lean takes the wipe's
// pull off the face, the plate's face its push toward it, the shelf the nozzle's push down. Past the S the band's top falls at
// band_slope to its end, so nothing flat stands chute-ward for purge to land on (owner: "a clear cliff going downward").
rail_w = 3.0;          // model.scad rail_w
rail_h = 2.0;          // model.scad rail_h
rail_clear = 0.2;      // model.scad rail_clear: slip on every face
seat_h = 2.5;          // the shelf, model.scad seat_h
reach = 9.8;           // the shelf out from the face, model.scad bt_reach
ru = 5.9;              // the rail's middle at its foot, out from the face, model.scad bt_ru
s_face = s_thick ? reach : x_in - wall_t - (tube_x - s_depth / 2);   // the S's chute face out from the plate's face: 5.5, where the slope starts; 9.8 thick
s_x0 = x_in - wall_t - s_face;       // the S's chute face in X
s_x1 = s_back_flat ? x_in - wall_t - rail_clear + 0.01 : tube_x + s_depth / 2;   // the S's back in X: the band's back (0.01 proud: coplanar faces mesh badly), or under the tube only
band_h = 2 * rail_clear + rail_h + 2.0;   // the hook band: 2.0 over the groove's roof, as model.scad bt_hook_top
x_face = x_in - wall_t;              // the inner plate's chute face, X -6
seat_top = base_top - band_h;        // the band's top is the S's foot, so the shelf stands that far under it
shelf_bottom = seat_top - seat_h;    // the inner plate carried down to here
function ux(pts) = [for (p = pts) [x_face - p[0], p[1]]];   // (u, Z) to (X, Z)
module xz(y0, y1) translate([0, y1, 0]) rotate([90, 0, 0]) linear_extrude(y1 - y0) children();   // an (X, Z) profile run along Y, y0 to y1
module rail2d() let (n = rail_w / 2, z = seat_top) offset(r = 0.3) offset(delta = -0.3)
    polygon(ux([[ru - n, z - 1], [ru + n, z - 1], [ru + n, z], [ru + n - rail_h, z + rail_h], [ru - n - rail_h, z + rail_h], [ru - n, z]]));   // leans toward the face; its foot buried in the shelf
module shelf2d() polygon(ux([[-wall_t, shelf_bottom], [reach, shelf_bottom], [reach, seat_top], [-wall_t, seat_top]]));   // under the inner plate too: one foot, no faces shared
module pass2d() union() {   // the shelf and rail with their slip: the band slides over both
    offset(delta = rail_clear) polygon(ux([[-1, shelf_bottom - 1], [reach, shelf_bottom - 1], [reach, seat_top], [-1, seat_top]]));
    offset(r = rail_clear) rail2d();
    polygon(ux([[ru - rail_w / 2 - rail_clear, seat_top - 2], [ru + rail_w / 2 + rail_clear, seat_top - 2], [ru + rail_w / 2 + rail_clear, seat_top], [ru - rail_w / 2 - rail_clear, seat_top]]));
}
module band2d() let (z0 = seat_top + rail_clear, t = tan(band_slope), u_end = min(reach, s_face + (base_top - z0) / t))   // the face to the shelf's edge, its top falling past the S
    polygon(ux(u_end < reach ? [[rail_clear, z0], [u_end, z0], [s_face, base_top], [rail_clear, base_top]]
             : s_face < reach ? [[rail_clear, z0], [reach, z0], [reach, base_top - (reach - s_face) * t], [s_face, base_top], [rail_clear, base_top]]
                              : [[rail_clear, z0], [reach, z0], [reach, base_top], [rail_clear, base_top]]));

module s_spring() let (x0 = s_x0, w = s_x1 - s_x0, ly = s_y[1] - s_y[0]) {
    translate([x0, s_y[0], bar1 - s_t]) cube([w, ly, s_t]);                                          // tube bar
    translate([x0, s_y[1] - s_t, bar2 - s_t]) cube([w, s_t, bar1 - bar2 + s_t]);                      // turn, back end
    translate([x0, s_y[0], bar2 - s_t]) cube([w, ly, s_t]);                                          // middle bar
    translate([x0, s_y[0], base_top - 0.01]) cube([w, s_t, bar2 - base_top + 0.01]);                  // turn, front end
    xz(s_y[0], s_y[1]) difference() { band2d(); pass2d(); }                                        // the hook band over the rail, the S's foot; its lip under the lean
    for (y = [s_y[0], tube_y[1]]) translate([0, y, 0]) difference() {                                // ears, trimmed to the S's back
        intersection() { translate([x0 - 5, -1, bar1 - 1]) cube([w + 5, ear_t + 2, ear_d + 2]); hull() {
            translate([tube_x, 0, tube_z]) rotate([-90, 0, 0]) cylinder(d = ear_d, h = ear_t, $fn = 64);
            translate([x0, 0, bar1 - 0.01]) cube([w, ear_t, 0.01]);                              // the bar's full depth: no step under the ear on the back
        }}
        translate([tube_x, -1, tube_z]) rotate([-90, 0, 0]) cylinder(d = ear_hole, h = ear_t + 2, $fn = 32);
    }
}

screw_heads = false;   // true: only the two M3 countersunk heads, flush in their countersinks at the slots' top ends (stand-ins for the 3D view)
head_d = 6.0;          // ISO 7046 M3 countersunk, pencil
csk_d = head_d + 0.4;  // the countersink's mouth at the outer face, 90°, the whole slot's length, so the heads sit flush and the brush can touch the plate (owner, 2026-12-07)
csk_h = (csk_d - screw_slot_w) / 2;   // 1.3 of the plate's 2.0

module csk() hull() for (z = pill_z) translate([wall_t - csk_h, 0, z]) rotate([0, 90, 0]) cylinder(d1 = screw_slot_w, d2 = csk_d, h = csk_h + 0.01, $fn = 40);
module pill(w) hull() for (z = pill_z) translate([0, 0, z]) rotate([0, 90, 0]) cylinder(d = w, h = 1, center = true, $fn = 40);

inner_bottom = spring ? seat_top - 0.5 : plate_bottom;   // with the spring, down into the shelf
module mount() difference() {
    union() {
        translate([0, 0, plate_bottom]) cube([wall_t, len, deck_top - plate_bottom]);                     // outer plate, screw side
        translate([x_face, 0, inner_bottom]) cube([wall_t, len, deck_top - inner_bottom]);               // inner plate, chute side
        translate([x_face, 0, deck_top - wall_t]) cube([wall_t - x_face, len, wall_t]);                  // deck, top at the main edge
        if (spring) xz(0, len) { shelf2d(); rail2d(); }                                                  // the shelf and 45° rail at the inner plate's foot
    }
    xz(-1, len + 1) translate([x_face, deck_top]) difference() { translate([-0.01, -deck_r]) square(deck_r + 0.01); translate([deck_r, -deck_r]) circle(r = deck_r, $fn = 64); }   // the deck's round
    for (y = screws_y) translate([0, y, 0]) {
        translate([wall_t / 2, 0, 0]) scale([wall_t + 0.2, 1, 1]) pill(screw_slot_w);
        csk();
        translate([x_in - (wall_t - tap_wall) / 2 + 0.01, 0, 0]) scale([wall_t - tap_wall + 0.02, 1, 1]) pill(screw_tap_w);
    }
}
module tube() color("#f2f2f2") translate([tube_x, tube_y[0], tube_z]) rotate([-90, 0, 0]) cylinder(d = tube_d, h = tube_y[1] - tube_y[0], $fn = 64);

if (screw_heads) for (y = screws_y) translate([wall_t - (head_d - screw_slot_w) / 2, y, pill_z[1]]) rotate([0, 90, 0]) cylinder(d1 = screw_slot_w, d2 = head_d, h = (head_d - screw_slot_w) / 2, $fn = 40);
else {
    if (piece != "spring") color("#b9a8e0") mount();
    if (spring && piece != "mount") translate([0, explode, 0]) color("#e0a050") s_spring();
    if (with_tube) translate([0, spring ? explode : 0, 0]) tube();
}
