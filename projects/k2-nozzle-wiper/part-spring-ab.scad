// The flat spring turned round, two ways, on one plate, both on their backs with the S on the bed (spring_style in model.scad).
// parts: spring-lean, spring-up
use <model.scad>
$fn = 96;   // as model.scad: `use` does not carry its top-level settings
spring_out_print("lean");
translate([0, 25, 0]) spring_out_print("up");
