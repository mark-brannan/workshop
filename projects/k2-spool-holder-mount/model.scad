// K2 Plus vertical buffer spool holder mount: the owner's mesh, from k2-plus-vertical-buffer-spool-holder-mount.3mf.
// Its two overlapping shells (ref_mount_body.stl, ref_mount_tab.stl) are unioned into one body; otherwise unchanged.
// Printed flat on its back plate,
// with a breakaway fin comb under each of the four clip hooks.
// Print pose: back plate on the bed, Z up, clips standing; the owner's 3MF placement, a turn, baked into the mesh.
// parts: spool-holder-mount
/* [Read from the mesh] */
plate_top = 5;       // the back plate's top face, under the hooks
hook_under = 30;     // each hook's flat underside
hook_reach = 4.5;    // hook lip beyond its clip wall's inner face
hook_len = 10;       // hook along the clip (Y)
// clip wall inner face (X), the side the hook points (+1 / -1), hook start (Y)
hooks = [[22.93, 1, 23], [22.93, 1, 87], [57.93, -1, 23], [57.93, -1, 87]];
/* [Breakaway fins] */
wall_gap = 0.5;      // fins stand clear of the clip wall, so they never fuse to it
fin_t = 0.9;         // two lines
fins = 5;            // across the hook's 10 mm: 1.2 mm bridged between fin tops
neck_t = 0.5;        // one line, where a fin touches the hook: the weak point
neck_h = 0.6;        // three layers
foot_t = 0.6;        // where a fin stands on the plate: weaker than the fin, stronger than the neck
foot_h = 0.4;
spine_t = 0.9;       // joins the fins at the hook's tip end, stops short of the hook
spine_drop = 1.0;    // spine top below the hook's underside
tip_back = 0.2;      // fins end this far inside the hook's tip
$fn = 32;

module mount() union() { import("ref_mount_body.stl", convexity = 10); import("ref_mount_tab.stl", convexity = 10); }

// One fin in its own frame: X along the fin, Y its thickness (centred), Z up from the plate.
module fin(len) {
    h = hook_under - plate_top;
    rotate([90, 0, 90]) linear_extrude(len) polygon([
        [-foot_t / 2, -0.05], [foot_t / 2, -0.05],   // into the plate
        [fin_t / 2, foot_h + (fin_t - foot_t) / 2], [fin_t / 2, h - neck_h - (fin_t - neck_t) / 2],   // 45° flanks
        [neck_t / 2, h - neck_h], [neck_t / 2, h + 0.05],   // into the hook, never coplanar
        [-neck_t / 2, h + 0.05], [-neck_t / 2, h - neck_h],
        [-fin_t / 2, h - neck_h - (fin_t - neck_t) / 2], [-fin_t / 2, foot_h + (fin_t - foot_t) / 2],
    ]);
}

// The comb under one hook, built for a hook pointing +X from a wall face at X 0, Y 0 its start.
module comb() {
    len = hook_reach - wall_gap - tip_back;
    pitch = (hook_len - fin_t) / (fins - 1);
    translate([wall_gap, 0, plate_top]) {
        for (i = [0:fins - 1]) translate([0, fin_t / 2 + i * pitch, 0]) fin(len);
        translate([len - spine_t, fin_t / 2, 0]) translate([0, 0, -0.05]) cube([spine_t, hook_len - fin_t, hook_under - plate_top - spine_drop + 0.05]);
    }
}

// Placed by a turn about Z for the hooks that point -X: never a mirror.
module supports() for (h = hooks)
    translate([h[0], h[2] + (h[1] < 0 ? hook_len : 0), 0]) rotate([0, 0, h[1] < 0 ? 180 : 0]) comb();

union() { mount(); supports(); }
