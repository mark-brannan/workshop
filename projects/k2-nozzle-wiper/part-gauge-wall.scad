// Wall gauge for the K2 nozzle wiper: a comb for the chute wall, printed flat on its own.
// Slots 3.0 to 7.5 wide in steps of 0.5, 12 deep; the cut corner marks the 3.0 end.
// The narrowest slot that slides over the chute wall where the wiper sits is the wall's thickness (README).
// parts: wall-gauge
/* [Gauge] */
gauge_w = [3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5];   // slot widths
gauge_t = 3;       // comb thickness
slot_depth = 12;   // how far each slot runs into the comb

function gauge_x(i) = i == 0 ? 3 : gauge_x(i - 1) + gauge_w[i - 1] + 3;
module wall_gauge() difference() {
    cube([gauge_x(9) + gauge_w[9] + 3, 17, gauge_t]);
    for (i = [0 : 9]) translate([gauge_x(i), 17 - slot_depth, -1]) cube([gauge_w[i], slot_depth + 1, gauge_t + 2]);
    translate([0, 0, -1]) linear_extrude(gauge_t + 2) polygon([[-1, -1], [4, -1], [-1, 4]]);
}

rotate([0, 0, 90]) wall_gauge();
