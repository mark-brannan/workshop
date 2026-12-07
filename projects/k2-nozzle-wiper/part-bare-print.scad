// The bare mount and its S as they print, no props. The mount on its Y 0 end: every profile (deck, plates, the L's foot and
// tail, shelf and rail) lies flat in the layers. The S on its back (X -7.5), its socket's floor a 6.0 bridge. Turns only.
// Each stands in a modelled brim, two layers, round the hull of its shadow on the bed and brim_gap off it: an Orca brim follows the outline
// into the S's folds and the mount's slot over the chute wall, so Orca's brim is off and this one spans their mouths instead.
// parts: bare-mount-brim, s-spring-brim, bare-mount, s-spring
use <part-bare.scad>

brims = "on";      // [on, off, only]
brim_w = 6;        // out from each footprint's hull (generous: ASA, and the mount 20 tall on a 6.5 mean foot)
brim_t = 0.4;      // two 0.2 layers
brim_gap = 0.1;    // off the part, as Orca's brim_object_gap: the first-layer lines just fuse
gap = 2 * brim_w + 4;   // between the two footprints: the brims stay 4 apart

module mount_pose() rotate([90, 0, 0]) mount();                                                  // datum Y up, -Z out along print Y
module s_pose() translate([-21.56 - 9.5 - gap, 0, -7.5]) rotate([0, 90, 0]) s_spring();          // datum -X up: its back on the bed

module brim() linear_extrude(brim_t) difference() {
    offset(r = brim_w) hull() projection() children();
    offset(delta = brim_gap) hull() projection() children();
}

if (brims != "only") { mount_pose(); s_pose(); }
if (brims != "off") { brim() mount_pose(); brim() s_pose(); }
