// The bare mount and its S as they print, no props. The mount on its Y 0 end: every profile (deck, plates, the L's foot and
// tail, shelf and rail) lies flat in the layers. The S on its back (X -7.5), its socket's floor a 6.0 bridge. Turns only.
// Each stands in a modelled brim, two layers, fused to the part (best-practices.md, Brims), Orca's brim off. The S's runs round
// the hull of its first layer, spanning its folds' mouths; the mount's hugs its whole first layer but for the slot over the
// chute wall (mount_brim below). The brims are drawn as breakaway_fins so the build keeps them objects of their own.
// parts: bare-mount-brim, s-spring-brim, bare-mount, s-spring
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

if (breakaway_fins != "only") { mount_pose(); s_pose(); }
if (breakaway_fins != "off") { mount_brim(); brim() s_pose(); }
