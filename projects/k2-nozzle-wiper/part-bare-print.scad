// The bare mount and its S as they print, no props. The mount on its Y 0 end: every profile (deck, plates, the L's foot and
// tail, shelf and rail) lies flat in the layers. The S on its back (X -7.5), its socket's floor a 6.0 bridge. Turns only.
// parts: s-spring, bare-mount
use <part-bare.scad>

gap = 5;   // between the two on the plate

rotate([90, 0, 0]) mount();                                                // datum Y up, -Z out along print Y
translate([-21.56 - 9.5 - gap, 0, -7.5]) rotate([0, 90, 0]) s_spring();     // datum -X up: its back on the bed
