// A sprung PTFE-tube nozzle wiper for the K2 Plus, as a fit test.
// Paul Dryden's "K2 (STANDARD) Filament Wiper Mod", Printables 1739044 (CC BY-NC 4.0), mesh unchanged,
// turned onto its side: the spring's outline flat on the bed, the tube's axis up, the mount's tall end stop down.
// The mesh is two shells that overlap by 0.2 and print as one piece. Plate origin is the bed centre, +Y the back.
// parts: wiper-spring, wiper-mount
/* [Layout] */
stand = [0, -90, 0];   // a turn, never a mirror: the published X (the tube's axis) goes up

// The published mesh is in its assembled pose and off-origin; this stands it up and brings the bounding-box corner to the origin.
module wiper() translate([15.658, -6.6, 0]) rotate(stand) import("ref_k2_filament_wiper.stl");   // 28.158 x 21.4 x 20

translate([-28.158 / 2, -21.4 / 2, 0]) wiper();
