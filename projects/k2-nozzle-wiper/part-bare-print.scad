// The bare mount and its S as they print, no props. The mount on its Y 0 end: every profile (deck, plates, the S's shelf and
// cleat, the brush side's shelf and rail) lies flat in the layers. s_pose is option A's S (spring_joint="dovetail"). Turns only.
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
        [-18.8, 0.3, 19.7, [1.3, 2.5, 4, 5.5, 7, 8.5, 10, 11.5, 13, 14.5, 16, 17.5, 18.7]],   // ribs 1.5 apart: the corner now stands 0.2 higher, its floor cut for the low rail's way
        [-15, 0.3, 19.7, [1.3, 3.0, 6.5, 10, 13.5, 17.0, 18.7]]];   // under the hook band's far end (installed X 11.8, s -14.3), its wings past the cradle's walls otherwise start in mid-air   // under the floor-back corner: the back's ends (Y 0 to 2.8, 17.2 to 20) start there past the floor's rounded corners   // [s, y0, y1, rib Y]; the underside is flat Y 3.3 to 16.7 under the floor, 2.65 to 17.35 under the far end (measured)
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
// The cleat's hook head overhangs its notch flat, print Z 31.86, its free edge at X 65.02, over the notch floor (Z 30.37, X
// 64.06 to 67.76; measured on the mesh, 2026-12-15, with the 3.0 cleat), either side of the bristles' cut. One fin a line thick stands on the floor under
// that edge and stops a layer short of the head (owner, 2026-12-12: "a simple fin, one line thick probably, to protect the
// hanging edge. It goes inside the part, from flat layer to hanging layer"; the earlier stub's posts to the bed, "stupid",
// are gone). It is fused to the floor, so it is the holder's own object in the print, cut off there with a knife: by the
// owner's word a departure from AGENTS.md's "a support stays apart".
hook_fin = [65.1, 65.55];                 // print X: a line (0.45), under the edge, wholly on the floor
hook_fin_z = [30.37, 31.86];              // the notch floor, the head's flat underside
hook_fin_ys = [[0.05, 5.95], [14.05, 19.95]]; // the head either side of the bristles' cut, all but a hair at its ends
module hook_fin() for (ys = hook_fin_ys)
    translate([hook_fin[0], ys[0], hook_fin_z[0] - 0.1]) cube([hook_fin[1] - hook_fin[0], ys[1] - ys[0], hook_fin_z[1] - fin_gap - hook_fin_z[0] + 0.1]);
module holder_fins() {
    for (f = fins) holder_fin(f[0], f[1], f[2], f[3]);
    linear_extrude(sheet[1]) difference() {
        offset(r = sheet[0]) translate([hold_dx - 18.8 - fin_t / 2, 0]) square([22.8 + fin_t, 20]);
        offset(delta = 0.1) projection(cut = true) translate([0, 0, -sheet[1] + 0.001]) holder_pose();
    }
}

if (breakaway_fins != "only") { mount_pose(); holder_pose(); hook_fin(); }
if (breakaway_fins != "off") { mount_brim(); holder_fins(); }
