// One replacement link, and its clip, for the K2 Plus toolhead drag chain.
// drofmij's "K2 Toolhead Drag Chain Link V2", Printables 1704451 (CC BY-SA 4.0), both meshes unchanged,
// in the author's pose: link floor down, clip flat. Plate origin is the bed centre, +Y the back.
// parts: chain-link, chain-clip
/* [Layout] */
gap = 6;   // between the link and the clip

// The published meshes sit off-origin; these bring each one's bounding-box corner to the origin.
module link() translate([9.25, -51.25, 0]) import("ref_k2_chain_link_v2.stl");   // 27.5 x 17.5 x 15
module clip() translate([38, -50.75, 0]) import("ref_k2_chain_clip_v2.stl");     // 7.75 x 19 x 3.8

translate([-(27.5 + gap + 7.75) / 2, -17.5 / 2, 0]) link();
translate([-(27.5 + gap + 7.75) / 2 + 27.5 + gap, -19 / 2, 0]) clip();
