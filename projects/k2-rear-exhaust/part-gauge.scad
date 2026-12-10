// The cutaway's friction joint, thin lip, as a gauge: the back round the left window with its lip, and two slices of the
// box's walls, one at size (line on line) and one 0.1 over each side and the bottom, marked by a tab, for sanding down.
// parts: gauge-window, gauge-box, gauge-box-plus0.1
include <model.scad>
D = 29;
outlets = "cutaway";
posts_on = false;
joint = "friction_lip";
boss = "round";   // as printed 2026-12-08: the corbel boss would stand loose in the window slice
ramp = false;     // as printed: the gauge tries the walls in the window, where the ramped box is the same
mouth_ch = 0;
part = "gauge";
