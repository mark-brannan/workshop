// K2 Plus nozzle camera mount, no-Cartographer V2, remixed for a 5.4 mm fixed-focus USB endoscope.
// Base: Printables 1268383 "K2 Plus nozzle camera mount" (CC BY-NC-SA), mesh unchanged in the author's frame
// (ref_nocarto_v2.stl, zero-volume debris shells dropped). Added: a closed tube on the author's cradle axis,
// running back from the board plate's front face, with a slip bore so the head slides to set focus.
// Mesh frame: Z up, the nozzle toward -Y, the board plate at Y 21.5..24.4. Model first: no print pose yet.
// parts: nozzle-cam-mount-nocarto

/* [Camera head] */
head_d = 5.4;        // mm, endoscope head diameter (owner, calipered 2026-12-04, pen); collar behind it matches
bore_clear = 0.4;    // mm added to the bore, loose slip (pencil; part-gauge.scad settles it)
/* [Tube] */
wall = 1.6;          // mm
tube_len = 40;       // mm along the axis
front_y = 21.4;      // mm, the tube's front end: the board plate's front face at the axis (read from the mesh)
edge = 0.5;          // mm chamfer on the tube's outer end edges
lead_in = 0.6;       // mm chamfer into the bore at the back, where the head goes in
/* [Clamp at the back: two slits and a groove for one cable tie] */
slit_len = 8;        // mm
slit_w = 1.0;        // mm
tie_w = 3.0;         // mm, groove width at the bottom (a 2.5 tie)
tie_depth = 0.5;     // mm
tie_from_back = 4;   // mm, groove centre from the back end
/* [Author's aim, read from the mesh 2026-12-04] */
axis_x = -0.04;      // mm
axis_y0 = 13;        // mm, a point on the axis ...
axis_z0 = 8.41;      // mm, ... from circles fitted to the cradle, Y 12.5..16
axis_tilt = atan(0.0775);   // deg, the axis rises 0.0775 per mm going back: it looks ~4.4 deg down at the nozzle
$fn = 96;

bore_d = head_d + bore_clear;
od = bore_d + 2 * wall;
front_z = axis_z0 + (front_y - axis_y0) * tan(axis_tilt);

// Children placed with +Z along the camera axis, pointing back, origin at the tube's front centre.
module on_axis() {
    translate([axis_x, front_y, front_z]) rotate([axis_tilt, 0, 0]) rotate([-90, 0, 0]) children();
}

module tube_body() {
    on_axis() difference() {
        rotate_extrude() polygon([[0, 0], [od/2 - edge, 0], [od/2, edge], [od/2, tube_len - edge],
                                  [od/2 - edge, tube_len], [0, tube_len]]);
        // groove for the tie, 45 deg flanks so the tie's edges meet no corner
        translate([0, 0, tube_len - tie_from_back])
            rotate_extrude() polygon([[od/2 - tie_depth, -tie_w/2], [od/2 + 0.01, -tie_w/2 - tie_depth - 0.01],
                                      [od/2 + 0.01, tie_w/2 + tie_depth + 0.01], [od/2 - tie_depth, tie_w/2]]);
        // two slits at the sides, so the tie squeezes the back of the bore onto the head or collar
        translate([-od/2 - 1, -slit_w/2, tube_len - slit_len]) cube([od + 2, slit_w, slit_len + 1]);
    }
}

module bore() {
    on_axis() {
        translate([0, 0, -1]) cylinder(d = bore_d, h = tube_len + 2);
        translate([0, 0, tube_len - lead_in]) cylinder(d1 = bore_d, d2 = bore_d + 2 * lead_in + 0.02, h = lead_in + 0.01);
    }
}

module mount() {
    difference() {
        union() {
            import("ref_nocarto_v2.stl");
            tube_body();
        }
        bore();
    }
}

mount();
