// k2-nozzle-wiper, bare mount (temporary study): the two plates either side of the chute wall and the deck, nothing round the front wall.
// Datum frame (README ## Frame): origin the datum, +X outward from the chute, +Y toward the back, Z 0 the main edge.
// parts: bare-mount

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

module pill(w) hull() for (z = pill_z) translate([0, 0, z]) rotate([0, 90, 0]) cylinder(d = w, h = 1, center = true, $fn = 40);

difference() {
    union() {
        translate([0, 0, plate_bottom]) cube([wall_t, len, deck_top - plate_bottom]);                     // outer plate, screw side
        translate([x_in - wall_t, 0, plate_bottom]) cube([wall_t, len, deck_top - plate_bottom]);       // inner plate, chute side
        translate([x_in - wall_t, 0, deck_top - wall_t]) cube([wall_t - x_in + wall_t, len, wall_t]);     // deck, top at the main edge
    }
    for (y = screws_y) translate([0, y, 0]) {
        translate([wall_t / 2, 0, 0]) scale([wall_t + 0.2, 1, 1]) pill(screw_slot_w);
        translate([x_in - (wall_t - tap_wall) / 2 + 0.01, 0, 0]) scale([wall_t - tap_wall + 0.02, 1, 1]) pill(screw_tap_w);
    }
}
