// The bare mount and its S as they print, no props. The mount on its Y 0 end: every profile (deck, plates, the L's foot and
// tail, shelf and rail) lies flat in the layers. The S on its back (X -7.5), its socket's floor a 6.0 bridge. Turns only.
// Each stands in a modelled brim, two layers, fused to the part (best-practices.md, Brims), Orca's brim off. The S's runs round
// the hull of its first layer, spanning its folds' mouths; the mount's hugs its whole first layer but for the slot over the
// chute wall (mount_brim below). The brims are drawn as breakaway_fins so the build keeps them objects of their own.
// parts: bare-mount-brim, brush-holder-fins, bare-mount, brush-holder
use <part-bare.scad>

breakaway_fins = "on";   // [on, off, only] the brims
brim_w = 6;        // out from each footprint's hull (generous: ASA, and the mount 20 tall on a 6.5 mean foot)
brim_l = 0.2;      // a layer; the brim is two
efc = 0.15;        // Orca's elefant_foot_compensation: layer 1 of every object shrinks by it, so the brim's hole grows by it
fuse = 0.1;        // the brim's lines overlap the part's by this, after compensation, so they print as one
gap = 2 * brim_w + 4;   // between the two footprints: the brims stay 4 apart

module mount_pose() rotate([90, 0, 0]) mount();                                                  // datum Y up, -Z out along print Y
module s_pose() translate([-21.56 - 9.5 - gap, 0, -7.5]) rotate([0, 90, 0]) s_spring();          // datum -X up: its back on the bed

module layer_cut(i) projection(cut = true) translate([0, 0, -(i + 0.5) * brim_l]) children();   // the part's outline in layer i
module layer_hole(i) offset(delta = -fuse - (i == 0 ? 2 * efc : 0)) children();                 // layer 1 overlaps by efc twice more

module brim() for (i = [0, 1]) translate([0, 0, i * brim_l]) linear_extrude(brim_l) difference() {
    offset(r = brim_w) hull() layer_cut(0) children();
    layer_hole(i) hull() layer_cut(i) children();
}
// Into the slot over the chute wall the mount's brim runs only slot_brim past the slot's mouth (print Y 18.8, the shelf's
// foot), so the slip faces stay clean.
slot_brim = 1.0;
slot_mouth = 18.8;
module mount_brim() for (i = [0, 1]) translate([0, 0, i * brim_l]) linear_extrude(brim_l) difference() {
    offset(r = brim_w) layer_cut(0) mount_pose();
    layer_hole(i) layer_cut(i) mount_pose();
    translate([-4, -1]) square([4, 1 + slot_mouth - slot_brim]);   // the slot, X -4 to 0, but for its mouth
}

// The brush holder diagonally, as the 2026-12-06 confidence plate's tilted cartridge (model.scad tilted(), tilt_fin, tilt_sheet;
// it stood on its fins and finished). Turned 45° about Y, Z toward X (owner, 2026-12-12: the other lean; the 2026-12-08 lean,
// X toward Z, left the cleat's hook a floating cantilever, "worse than printing an unsupported flat roof"): every square face
// lies at 45°, the cleat hook rises from the holder's back, and the notch under it prints a short flat roof, bare. It stands on
// the edge where its floor meets its far end (installed X 32, Z -19.3), flat Y 3.45 to 16.55, sunk 0.3 for a 0.6 flat.
// Turns only, never a mirror.
// The S is not on this plate: it has not changed since the 2026-12-08 print, which is installed.
hold_dx = 75;                  // the holder's bed edge along print X: the parts stand more than the taller one's 35 apart
sink = 0.3;                    // model.scad tilt_sink
fin_t = 1.6;                   // model.scad tilt_fin_t: four lines (the 1.0 footless fin of 2026-12-05 left the bed)
fin_top = [0.6, 1.5];          // narrows to 0.6 over its last 1.5
fin_gap = 0.2;                 // a layer, the fin's top to the underside
rib = [0.6, 0.5];              // across the fin, along Y; one layer, filling the gap
sheet = [5, 0.4];              // the fins' brim: this far round them, two layers (owner, 2026-12-06: fins stand on a full brim)
// Out from the bed edge (- under the cradle's floor, the side it leans to; + under its far end). Centre of mass 5.6 out, 17.3 up
// (measured, the mesh), on a part 35 tall: the fins at -5 and -10 reach just short of it and past it, the one at 4 under the far
// end makes the stance 14, the tip rule's 35 / 2.5. Agent's numbers, pencil.
fins = [[-5, 3.45, 16.55, [3.75, 6.5, 10, 13.5, 16.25]], [-10, 3.45, 16.55, [3.75, 6.5, 10, 13.5, 16.25]],
        [4, 3.0, 17.0, [3.3, 6.5, 10, 13.5, 16.7]],
        [-18.8, 0.3, 19.7, [1.3, 2.5, 6.5, 10, 13.5, 17.5, 18.7]]];   // under the floor-back corner: the back's ends (Y 0 to 2.8, 17.2 to 20) start there past the floor's rounded corners   // [s, y0, y1, rib Y]; the underside is flat Y 3.3 to 16.7 under the floor, 2.65 to 17.35 under the far end (measured)
module holder_pose() translate([hold_dx, 0, 0]) intersection() {
    translate([-(32 - 19.3) / sqrt(2), 0, (32 + 19.3) / sqrt(2) - sink]) rotate([0, 45, 0]) brush_holder();
    translate([-100, -100, 0]) cube(200);
}
module holder_fin(s, y0, y1, ribs) let (xc = hold_dx + s, top = abs(s) - fin_top[0] / 2 - sink - fin_gap) {
    hull() {
        translate([xc - fin_t / 2, y0, 0]) cube([fin_t, y1 - y0, top - fin_top[1]]);
        translate([xc - fin_top[0] / 2, y0, 0]) cube([fin_top[0], y1 - y0, top]);
    }
    difference() {
        for (y = ribs) translate([xc - rib[0] / 2, y - rib[1] / 2, top - 0.01]) cube([rib[0], rib[1], 0.9]);
        translate([0, 0, -0.03]) holder_pose();
        translate([0, 0, 0.3]) holder_pose();
    }
}
// Under the cleat hook's head (owner, 2026-12-12: "some kind of small support on the hooked cleat"): its underside, print Z 32.57,
// runs 2.3 out from the hook's stem over the notch. A stub 0.8 across (two lines) stands under its free end on the notch's floor
// and the stem's foot, one layer short of it, touching at ribs; the 1.5 left between stub and stem prints bare. Measured on the mesh.
hook_z = [30.2, 32.57];        // the notch's floor (30.37, sunk a hair), the head's underside
hook_x = [-9.0, -8.2];         // from hold_dx: the head's free end is at -9.0
hook_y = [[0.3, 5.6], [14.4, 19.7]];   // the hook's two runs along Y, 0 to 5.9 and 14.1 to 20
module hook_stub() for (r = hook_y) {
    difference() {
        translate([hold_dx + hook_x[0], r[0], hook_z[0]]) cube([hook_x[1] - hook_x[0], r[1] - r[0], hook_z[1] - fin_gap - hook_z[0]]);
        holder_pose();
    }
    for (y = [r[0] + 0.3 : 1.6 : r[1] - 0.3]) difference() {
        translate([hold_dx + (hook_x[0] + hook_x[1]) / 2 - rib[0] / 2, y - rib[1] / 2, hook_z[1] - fin_gap - 0.01]) cube([rib[0], rib[1], fin_gap + 0.01]);
        holder_pose();
    }
}
module holder_fins() {
    for (f = fins) holder_fin(f[0], f[1], f[2], f[3]);
    hook_stub();
    linear_extrude(sheet[1]) difference() {
        offset(r = sheet[0]) translate([hold_dx - 18.8 - fin_t / 2, 0]) square([22.8 + fin_t, 20]);
        offset(delta = 0.1) projection(cut = true) translate([0, 0, -sheet[1] + 0.001]) holder_pose();
    }
}

if (breakaway_fins != "only") { mount_pose(); holder_pose(); }
if (breakaway_fins != "off") { mount_brim(); holder_fins(); }
