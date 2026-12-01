// Concept B, the brush held by wedge and clamp (owner's idea, 2026-12-01). A concept to look at, not a print:
// no test file, not wired into model.scad. In use pose: X along the wipe (0 at the jaw's back face), Y across, Z up,
// Z 0 at the brush head's underside. All numbers pencil.

// [Brush]
head = [40, 10.5, 7.0];      // parts.md
bristles = [32, 8, 14];
// [Mount]
wall = 2.0;                  // the bed-side wall, full height, for strength
floor_t = 4.0;               // deep enough for an M2 self-tapper
lip = 1.0;                   // over each 1.25 shoulder
ledge = 4.75;                // floor run out past the clamp wall, under its foot
// [Clamp]
foot_t = 2.0;
screw_x = [8, 32];
// [View]
explode = 0;                 // 1: the clamp lifted off

hw = head[1] / 2;
top = head[2] + lip;
ledge_y = hw + wall + ledge;
screw_y = hw + wall + ledge / 2;

module mount() color("#6b7f99") difference() {
    union() {
        translate([0, -hw - wall, -floor_t]) cube([head[0], wall, floor_t + top]);   // bed-side wall
        translate([0, -hw, -floor_t]) cube([head[0], ledge_y + hw, floor_t]);        // floor and ledge
        translate([0, -hw, head[2]]) cube([head[0], lip, lip]);                       // lip over the near shoulder
        translate([-5, -10, -12]) cube([5, 22, 15]);                                  // stub of the back jaw
    }
    for (x = screw_x) translate([x, screw_y, -floor_t + 1]) cylinder(d = 1.6, h = floor_t, $fn = 24);
}

module clamp() color("#3aa39a") difference() {
    union() {
        translate([0, hw, 0]) cube([head[0], wall, top]);                   // far wall
        translate([0, hw - lip, head[2]]) cube([head[0], lip, lip]);         // lip over the far shoulder
        translate([0, hw + wall, 0]) cube([head[0], ledge, foot_t]);         // foot on the ledge
    }
    for (x = screw_x) translate([x, screw_y, -1]) cylinder(d = 2.3, h = foot_t + 2, $fn = 24);
}

module screws() color("#c9d0d8") for (x = screw_x) translate([x, screw_y, 0]) {
    translate([0, 0, -floor_t + 1]) cylinder(d = 2, h = floor_t - 1 + foot_t, $fn = 24);
    translate([0, 0, foot_t]) cylinder(d = 3.8, h = 1.2, $fn = 24);
}

module brush() {
    color("#b8692c") translate([0, -hw, 0]) cube(head);
    color("#e0bb4f") translate([4, -bristles[1] / 2, head[2]]) cube(bristles);
}

mount();
brush();
translate(explode * [0, 8, 10]) { clamp(); screws(); }
