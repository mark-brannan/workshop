// The mount alone, as installed, feet on the bed: the pose it printed clean in on 2026-12-05.
// parts: nozzle-wiper
use <model.scad>
$fn = 96;   // as model.scad: `use` does not carry its top-level settings
translate([0, 0, 18.7]) wiper();   // model.scad box_z0
