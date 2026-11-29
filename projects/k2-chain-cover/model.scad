// A cable chain cover with a tube holder for the K2 Plus toolhead; it replaces the stock cover.
// Robertoooo's "Creality K2 Plus cable chain cover with tube holder", Printables 1211984 (CC BY 4.0), mesh unchanged,
// in the author's pose (the pose of his sliced 3MF). Plate origin is the bed centre, +Y the back.
// parts: chain-cover

// The published mesh sits off-origin; this brings its bounding box to the bed centre.
translate([-10.4, -9.575, 0]) import("ref_cable_chain_cap_v05.stl");   // 65.8 x 37.45 x 18.59
