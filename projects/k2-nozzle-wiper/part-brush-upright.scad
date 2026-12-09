// The brush cartridge as installed, its foot on the bed, the hook lip over a breakaway block on a brim. Numbers: model.scad block_*.
// parts: brush-cartridge-upright, brush-upright-block
use <model.scad>
$fn = 96;   // as model.scad: `use` does not carry its top-level settings
breakaway_fins = "on";  // [on, off, only] shop build exports the block as its own object
brush_upright_print(breakaway_fins);
