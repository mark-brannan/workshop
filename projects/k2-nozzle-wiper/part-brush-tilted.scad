// The brush cartridge tilted 45°, the slide's axis rising, on four fins that share one brim. Numbers: model.scad tilt_*, bc_*.
// parts: brush-tilted-props, brush-cartridge-tilted
use <model.scad>
$fn = 96;   // as model.scad: `use` does not carry its top-level settings
breakaway_fins = "on";  // [on, off, only] shop build exports the fins as their own object
brush_tilted_print(breakaway_fins);
