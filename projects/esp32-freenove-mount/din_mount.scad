// The ESP32 breakout DIN mounts: a plate on two screwed-on clips, four standoffs with a blind hole each.
// Included by the model.scad of each mount (freenove, freenove-universal, mrd066a), which sets the plate, board
// holes and standoffs; the clips are the same on all three and are set here.

/* [Clips] */
clip_xs = [-20, 20];         // two clips along the rail, as on the PSU mount
clip_ys = [22.05, -28.95];   // each clip's two screws across the rail: fixed hook up (+Y), spring latch down (51 apart)
hole_d = 3.5;                // M3 clearance
csk_d = 6.5;
csk_h = 1.6;                 // head sits below the plate face, under the board

/* [Hidden] */
$fn = 48;

module din_mount(bore_d, bore_depth) {
    difference() {
        union() {
            linear_extrude(plate_t)
                offset(r = corner_r) square([plate_l - 2*corner_r, plate_w - 2*corner_r], center = true);
            for (sx = [-1, 1], sy = [-1, 1])
                translate([sx*hole_dx/2, sy*hole_dy/2, 0]) cylinder(d = standoff_d, h = plate_t + standoff_h);
        }
        for (sx = [-1, 1], sy = [-1, 1])
            translate([sx*hole_dx/2, sy*hole_dy/2, plate_t + standoff_h - bore_depth])
                cylinder(d = bore_d, h = bore_depth + 1);
        for (x = clip_xs, y = clip_ys) translate([x, y, 0]) {
            translate([0, 0, -1]) cylinder(d = hole_d, h = plate_t + 2);
            translate([0, 0, plate_t - csk_h]) cylinder(d1 = csk_d - 2*csk_h, d2 = csk_d + 2, h = csk_h + 1);
        }
    }
}
