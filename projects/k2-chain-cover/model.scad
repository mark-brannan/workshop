// A cable chain cover with a tube holder for the K2 Plus toolhead; it replaces the stock cover.
// Robertoooo's "Creality K2 Plus cable chain cover with tube holder", Printables 1211984 (CC BY 4.0), mesh unchanged,
// in the author's pose (the pose of his sliced 3MF). Plate origin is the bed centre, +Y the back.
// Six breakaway fins, objects of their own, stand on the bed under its two sloped undersides.
// parts: chain-cover, box-fin-1, tab-fin-1, box-fin-2, box-fin-3, tab-fin-2, box-fin-4

/* [Breakaway fins, mm: pencil, RUNBOOK Breakaway fins] */
layer_h = 0.2;      // the slicer's layer height: 0.2 for `shop slice asa`, 0.24 for asa-cf. The gap is one layer
fin_t = 1.0;        // two lines
fin_tip_t = 0.6;    // at the top, after a taper fin_tip_h tall
fin_tip_h = 1.5;
rib_l = 0.5;        // along the fin
rib_pitch = 5;
foot_h = 0.6;
foot_side = 1.9;    // the foot past the fin, each side; at 1.6 the tab fins stand over the 2.5 tip ratio
fin_edge = 0.6;     // a fin's end, in from the slope's free edge
side_gap = 0.45;    // a tab fin's end to the box wall

// The two undersides, read from the published mesh: [X where the slope starts, Z there, rise per mm, its direction in X]
box_slope = [8.72, 0, 0.438, 1];
tab_slope = [-10.4, 2.59, 0.4464, -1];
box_y = [-9.575, 18.725];
tab_y = [-1.275, 10.725];
box_free = [32.9, 30.8];   // the box end's X: along its middle, and at its two chamfered corners
tab_free = 32.8;           // the tab's rounded tip, this far to -X
tab_r = 4;                 // its corner radius
box_in = 2.5;              // the box slope's first 2.5 is under 1.1 up and prints bare

box_mid = (box_y[0] + box_y[1]) / 2;
box_len = [for (x = box_free) x - box_slope[0] - fin_edge];
// the tab's edge at a fin's Y lies on its corner's arc
tab_len = tab_free - tab_r + sqrt(pow(tab_r, 2) - pow(tab_r - fin_edge, 2)) + tab_slope[0] - fin_edge;
// Each fin: [slope, Y, where it starts and ends along the slope's direction]
fins = [
    [box_slope, box_y[0] + fin_edge, box_in, box_len[1]],
    [box_slope, box_mid - 4.2, box_in, box_len[0]],   // the middle two run just clear of the screw counterbores
    [box_slope, box_mid + 4.2, box_in, box_len[0]],
    [box_slope, box_y[1] - fin_edge, box_in, box_len[1]],
    [tab_slope, tab_y[0] + fin_edge, side_gap, tab_len],
    [tab_slope, tab_y[1] - fin_edge, side_gap, tab_len],
];

// The published mesh sits off-origin; this brings its bounding box to the bed centre.
module cover() translate([-10.4, -9.575, 0]) import("ref_cable_chain_cap_v05.stl");   // 65.8 x 37.45 x 18.59

// Everything under the slope s from a to b, `drop` below it, in side view.
module under(s, a, b, drop) polygon([[a, 0], [b, 0], [b, s[1] + s[2] * b - drop], [a, max(0.01, s[1] + s[2] * a - drop)]]);
module slab(t) rotate([90, 0, 0]) linear_extrude(t, center = true) children();

module fin(s, y, a, b) translate([s[0], y, 0]) rotate([0, 0, s[3] > 0 ? 0 : 180]) {
    hull() {
        slab(fin_tip_t) under(s, a, b, layer_h);
        slab(fin_t) under(s, a, b, layer_h + fin_tip_h);
    }
    translate([a, -fin_t / 2 - foot_side, 0]) cube([b - a, fin_t + 2 * foot_side, foot_h]);
    // ribs: from the fin's top to 0.02 short of the part, so fin and part stay two objects
    n = ceil((b - a - rib_l) / rib_pitch);
    for (i = [0:n]) let (u = a + (b - a - rib_l) * i / n) slab(fin_tip_t) intersection() {
        under(s, a, b, 0.02);
        translate([u, s[1] + s[2] * u - layer_h - 0.2]) square([rib_l, 1]);
    }
}

breakaway_fins = "on";  // [on, off, only] shop build exports the fins as objects of their own
if (breakaway_fins != "only") cover();
if (breakaway_fins != "off") for (f = fins) fin(f[0], f[1], f[2], f[3]);
