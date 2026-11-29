// A sleeve that holds the tube straight above the K2 Plus extruder's connector; it sits under the stock toolhead cover.
// Robertoooo's "add-on to prevent extruder bowden connection damage v2", Printables 1208583 (CC BY 4.0), mesh unchanged,
// in the author's pose: his ready-to-print file, not the "upside" one. Plate origin is the bed centre, +Y the back.
// parts: bowden-strain-relief

// The published mesh sits off-origin and 0.75 below zero; this brings its bounding box to the bed centre, on the bed.
translate([-180.5, -180.5, 0.75]) import("ref_bowden_strain_remover_v2.stl");   // 24 x 24 x 7.5
