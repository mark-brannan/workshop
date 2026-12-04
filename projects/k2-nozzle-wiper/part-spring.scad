// The spring cartridge alone, on its end as it prints: its ear fin, three fins under the X 20 arm's slanted face, and a brim on
// the foot's outer edges only. The fins stand on the part, not the bed, so they go in one object with it (Orca refuses an object
// with an empty first layer); they touch only at their ribs. Snap the fins out and peel the brim before it goes on.
// parts: brim-spring, spring-cartridge
use <model.scad>
rotate([0, -90, 0]) { cartridge(); ear_fin(); arm_fins(); }
spring_brim();
