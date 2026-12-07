// The lean spring at the README Spec's crown (datum X -7.5) and at the band's chute-ward edge (X -9.5), on one plate, both on their backs, S on the bed.
// parts: spring-lean-x-7.5, spring-lean-x-9.5
use <model.scad>
$fn = 96;   // as model.scad: `use` does not carry its top-level settings
spring_out_print("lean", lean_y(-7.5));
translate([0, 25, 0]) spring_out_print("lean", lean_y(-9.5));
