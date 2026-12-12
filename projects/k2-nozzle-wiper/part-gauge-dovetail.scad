// The 45° rail's fit gauge: a slice of the mount's rail as the mount prints, a slice of the brush cartridge's hook tilted 45°
// on its fins, and the rail slice again tilted 45°. Slide the hook onto each rail from an end. Numbers: model.scad rg_*, tilt_*.
// parts: hook-props, hook-slice, rail-props, rail-slice-upright, rail-slice-tilted
use <model.scad>
$fn = 96;   // as model.scad: `use` does not carry its top-level settings
breakaway_fins = "on";  // [on, off, only] shop build exports the fins as their own objects
dovetail_gauge(breakaway_fins);
