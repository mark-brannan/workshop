// Sleeve that fills the ~16 mm half-round camera cradle of Printables 1268383 (K2 Plus nozzle camera mount,
// no-Cartographer V2) and holds a 5.4 mm USB endoscope head in a slip bore. The bore runs along the cradle's axis,
// so the author's aim is kept. Foam tape holds the sleeve in the cradle, as it held the author's camera.
// Stands upright on its end for printing: no overhang, no support.
// parts: sleeve
/* [Camera head] */
head_d = 5.4;        // mm, endoscope head diameter (owner, calipered 2026-12-04, pen); collar behind it matches
bore_clear = 0.4;    // mm added to the bore for a loose slip fit (pencil; the gauge settles it)
/* [Sleeve] */
od = 15.8;           // mm, fills the cradle's ~16 mm middle (pencil, read from the mesh)
len = 22;            // mm along the cradle axis (pencil: cradle length not recovered from the mesh)
edge = 0.8;          // mm chamfer on both end edges
$fn = 96;

module sleeve() {
    difference() {
        rotate_extrude() polygon([[0, 0], [od/2 - edge, 0], [od/2, edge], [od/2, len - edge],
                                  [od/2 - edge, len], [0, len]]);
        translate([0, 0, -1]) cylinder(d = head_d + bore_clear, h = len + 2);
        // lead-in so the head finds the bore
        translate([0, 0, len - 1]) cylinder(d1 = head_d + bore_clear, d2 = head_d + bore_clear + 1.6, h = 1.001);
    }
}
sleeve();
