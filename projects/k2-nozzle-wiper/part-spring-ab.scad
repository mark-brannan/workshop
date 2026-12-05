// The lean spring at the README Spec's crown and at the band's chute-side edge, on one plate, both on their backs, S on the bed.
// parts: spring-lean-3.5, spring-lean-5.5
use <model.scad>
$fn = 96;   // as model.scad: `use` does not carry its top-level settings
spring_out_print("lean", 3.5);
translate([0, 25, 0]) spring_out_print("lean", 5.5);
