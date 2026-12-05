// K2 Plus nozzle camera mount that works before and after a Cartographer is fitted: the author's Cartographer
// Combo V2 (Printables 1268383, CC BY-NC-SA; ref_carto_combo_v2.stl, his frame) less its camera post, with a seat
// for a separate camera module: a flange and a 40 mm tube for a 5.4 mm endoscope, held by two M3 screws into
// heat-set inserts. The tube lies on the sight line from the Combo's camera socket to the nozzle estimate.
// show = "print": both on one plate, the base as the author's mesh stands, the module flange-down, tube upright.
// show = "assembled": the module on its seat.
// parts: nozzle-cam-module, nozzle-cam-base

show = "print";      // [print, assembled]

/* [Camera head] */
head_d = 5.4;        // mm, endoscope head diameter (owner, calipered 2026-12-04, pen)
bore_clear = 0.4;    // mm, loose slip (pencil; part-gauge.scad settles it)
/* [Tube] */
wall = 1.6;          // mm
tube_len = 40;       // mm along the axis, from the flange's mating face
lens_min = 30;       // mm from the nozzle estimate to the lens at its nearest: the bore's end in the base
face_s = 34;         // mm from the nozzle estimate to the mating face (the inserts need the room)
edge = 0.5;          // mm chamfer on the tube's far end
lead_in = 0.6;       // mm chamfer into the bore at the far end, where the head goes in
/* [Clamp at the far end: two slits and a groove for one cable tie] */
slit_len = 8;
slit_w = 1.0;
tie_w = 3.0;
tie_depth = 0.5;
tie_from_end = 4;
/* [Flange and screws] */
flange_t = 3;        // mm
screw_r = 7.5;       // mm from the tube axis
screw_angs = [80, 330];   // deg round the axis: both inserts in the base's corner, clear of the clamp screws' ways in
boss_r = 4.5;        // mm, flange lobe round each screw
screw_clear_d = 3.5; // mm, M3 clearance (pencil, generous: printed holes come out small here)
insert_d = 4.0;      // mm, M3 heat-set insert hole, as halmet-enclosure-mount (pencil)
insert_depth = 5;    // mm, a short M3 x 4 insert (pencil)
seat_depth = 7;      // mm, the base's seat behind the mating face
seat_grow = 2;       // mm, the seat this much wider than the flange all round, so it meets the Combo's front block broadly
seat_cap = 20.5;     // mm, the seat rises above this only where the post stood or outside it (toolhead unknown) ...
seat_top = 22.2;     // mm, ... and no higher: above it the seat and the Combo's front block part in a crevice under two lines
view_half = 8;       // deg, the cone cut through the base ahead of the lens ...
view_len = 12;       // mm, ... this far toward the nozzle
module_clear = 0.3;  // mm, the base kept this far off the module
/* [Read from the meshes, 2026-12-04 (pencil)] */
nozzle = [9.04, -20.11, 4.84];     // the no-Cartographer estimate (0, -8.5, 6.74), moved by the shared toolhead interface
socket_c = [-12.8, -4.66, 15.85];  // centre of the Combo's 6.6 x 11.5 camera socket, z 12.1..19.6
// the Combo's half-round camera post, its outline at z 35
post = [[-18.14, -0.7], [-16.4, 1.48], [-14.97, 2.63], [-13.54, 3.27], [-12.26, 3.33], [-18.12, -10.24],
        [-19.15, -9.71], [-19.64, -9.05], [-19.97, -8.18], [-20.12, -6.54], [-19.65, -3.97]];
post_cut = 0.6;      // mm: the post goes by a plane this far inside its flat face, the corner behind it too
socket = [[-18.24, -8.22], [-12.36, -11.41], [-7.39, -1.14], [-13.24, 2.12]];  // its outline, z 12.1..19.6
socket_z = [12.1, 19.6];
base_floor = 5.898;  // mm, the base's underside once the post (down to 3.9) is gone
v_face = [[-6.14, -10.81], [9.02, 0.62]];  // the left V face the toolhead's nose sits against
clamp_v = [-7, 3, 15.5];                   // the pocket above the left vertical clamp screw, kept open ...
clamp_v_low = 11.4;                        // ... and its counterbore below, z 5.9..11.4, 5.2 across
clamp_h = [-11.1, -12.5, 21.8];            // the left horizontal clamp screw's counterbore mouth, driven from +Y ...
clamp_h_in = 2.0;                          // ... through a channel 6 round, flat 2.0 from its axis on the outboard side, by the bore (5.0 across; the author's right-hand one is 4.73)
clamp_s = [-3.6, 1.1, 16];                 // the left slanted clamp screw's upper opening ...
clamp_s_dir = [-0.427, 0.584, 0.69];       // ... and the way its screwdriver comes in
/* [Plate] */
module_at = [-45, -45];   // where the module stands on the plate
$fn = 96;

bore_d = head_d + bore_clear;
od = bore_d + 2 * wall;
d = socket_c - nozzle;
u = d / norm(d);                                  // the sight line, pointing away from the nozzle
tilt = acos(u[2]);
az = atan2(u[1], u[0]);
face = nozzle + face_s * u;                       // centre of the mating face
screws = [for (a = screw_angs) screw_r * [cos(a), sin(a)]];

// Module frame: mating face on z = 0, tube up +Z.
module at_face() { translate(face) rotate([0, tilt, az]) children(); }

module flange_2d() {
    hull() {
        for (p = screws) translate(p) circle(r = boss_r);
        circle(r = od / 2 + 1.5);
    }
}

module cam_module() {
    difference() {
        union() {
            linear_extrude(flange_t) flange_2d();
            rotate_extrude() polygon([[0, 0], [od/2, 0], [od/2, tube_len - edge], [od/2 - edge, tube_len], [0, tube_len]]);
        }
        translate([0, 0, -1]) cylinder(d = bore_d, h = tube_len + 2);
        translate([0, 0, tube_len - lead_in]) cylinder(d1 = bore_d, d2 = bore_d + 2 * lead_in + 0.02, h = lead_in + 0.01);
        for (p = screws) translate([p[0], p[1], -1]) cylinder(d = screw_clear_d, h = flange_t + 2);
        translate([0, 0, tube_len - tie_from_end])
            rotate_extrude() polygon([[od/2 - tie_depth, -tie_w/2], [od/2 + 0.01, -tie_w/2 - tie_depth - 0.01],
                                      [od/2 + 0.01, tie_w/2 + tie_depth + 0.01], [od/2 - tie_depth, tie_w/2]]);
        translate([-od/2 - 1, -slit_w/2, tube_len - slit_len]) cube([od + 2, slit_w, slit_len + 1]);
    }
}

// the module's room, a little grown: kept clear in the base
module module_room() {
    at_face() {
        translate([0, 0, -0.01]) linear_extrude(flange_t + module_clear) offset(r = module_clear) flange_2d();
        cylinder(d = od + 2 * module_clear, h = tube_len + 1);
    }
}

// a half-space bounded by the line a->b in plan, on its left looking from a to b, all heights
module left_of(a, b, big = 200) {
    t = (b - a) / norm(b - a);
    nl = [-t[1], t[0]];
    linear_extrude(height = big, center = true) polygon([a - big * t, b + big * t, b + big * t + big * nl, a - big * t + big * nl]);
}

// everything on the post's side of a plane post_cut inside its flat face (post[4] -> post[5])
module post_side(shift = post_cut) {
    a = post[4]; b = post[5]; t = (b - a) / norm(b - a); nb = [-t[1], t[0]];   // nb points into the base
    left_of(b + shift * nb, a + shift * nb);
}

// where the seat may stand: below seat_cap anywhere; up to seat_top outboard of the socket's inboard edge
module seat_room() {
    translate([-200, -200, base_floor]) cube([400, 400, seat_cap - base_floor]);
    intersection() {
        left_of(socket[1], socket[2]);
        translate([-200, -200, 0]) cube([400, 400, seat_top]);
    }
}

module seat() {
    difference() {
        intersection() {
            at_face() translate([0, 0, -seat_depth]) linear_extrude(seat_depth) offset(r = seat_grow) flange_2d();
            seat_room();
            translate([-200, -200, base_floor + 0.05]) cube([400, 400, 200]);   // off the plate a hair: no sliver
            left_of(v_face[0] + [-0.3, 0.4], v_face[1] + [-0.3, 0.4]);   // out of the toolhead's pocket, 0.5 clear
        }
        translate(clamp_v) cylinder(r = 2.0, h = 60);
        translate([clamp_v[0], clamp_v[1], 0]) cylinder(r = 2.7, h = clamp_v_low);
        intersection() {
            translate(clamp_h) rotate([-90, 0, 0]) cylinder(r = 3.0, h = 60);
            translate([clamp_h[0] - clamp_h_in, -100, 0]) cube([100, 200, 100]);
        }
        translate(clamp_s) rotate([0, acos(clamp_s_dir[2]), atan2(clamp_s_dir[1], clamp_s_dir[0])]) cylinder(r = 3.2, h = 40);
    }
}

module base() {
    difference() {
        union() {
            difference() {
                import("ref_carto_combo_v2.stl");
                post_side();
            }
            seat();
            // the socket filled: the seat stands on a solid corner
            difference() {
                translate([0, 0, socket_z[0]]) linear_extrude(socket_z[1] - socket_z[0]) offset(r = 0.6) polygon(socket);
                post_side();
            }
        }
        module_room();
        translate([-13, 1, 18]) cube([2, 3, 2.5]);   // a crumb of the back block, cut loose by the room and the post cut
        at_face() {
            // the bore runs on into the seat to the lens's nearest point, then the view opens
            translate([0, 0, -(face_s - lens_min) - 0.01]) cylinder(d = bore_d, h = face_s - lens_min + 1);
            translate([0, 0, -lead_in]) cylinder(d1 = bore_d, d2 = bore_d + 2 * lead_in + 0.02, h = lead_in + 0.01);
            translate([0, 0, -(face_s - lens_min) - view_len])
                cylinder(r1 = bore_d/2 + view_len * tan(view_half), r2 = bore_d/2, h = view_len + 0.01);
            for (p = screws) translate([p[0], p[1], -insert_depth]) cylinder(d = insert_d, h = insert_depth + 1);
        }
    }
}

// The seat gauge (part-gauge-seat.scad): the module's flange with the first 8 mm of its tube, and a slice of
// the base's seat with both insert holes, side by side, each on its flat face.
module seat_gauge() {
    translate([-16, 0, 0]) intersection() { cam_module(); translate([-50, -50, 0]) cube([100, 100, flange_t + 8]); }
    translate([16, 0, 0]) difference() {
        linear_extrude(seat_depth) flange_2d();
        translate([0, 0, -1]) cylinder(d = bore_d, h = seat_depth + 2);
        for (p = screws) translate([p[0], p[1], seat_depth - insert_depth]) cylinder(d = insert_d, h = insert_depth + 1);
    }
}

if (show == "assembled") {
    base();
    at_face() cam_module();
} else {
    base();
    translate([module_at[0], module_at[1], base_floor]) cam_module();
}
