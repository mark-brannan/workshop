// Case for the pinwheel one-wire bus board: a low tray and a deep lid, split at the cables' centre line.
// parts: base, lid
// With the lid off, all 21 terminal screws, both board screws and every cable tie face up in the open.
// Seven cables (six probes, MASTER) lie in half-round notches in the tray's rim; each is tied down to its own staple
// (a bar over an arched tunnel) just inside the wall, so a pull stops at the tie and never reaches the terminal.
// The lid carries the other half of each notch. The notch pattern repeats every quarter turn, so the lid has all
// eight; the tray closes the unused eighth with a half-round tongue.
// The lid's two screws are on a diagonal, so it goes on two ways round, half a turn apart.
// Origin: board centre, bottom of the floor. Board seen from its terminal side, X right, Y up; MASTER leaves -X.
// Prints as modelled: tray floor down, lid top down. No supports.

/* [Show] */
part = "plate";       // [plate, base, lid, lid_placed, board, cables, gauge, gauge_base, gauge_lid, gauge_lid_placed]

/* [Board: from projects/one-wire-bus-board/layouts.py] */
board_w = 24;
board_t = 1.6;
holes = [[-8.25, 0.7], [1.8, -1.8]];   // two M3 holes, from the board centre
port_x = [-0.75, 7.45];                // the two blocks of a side, along it, seen from outside
entry_y = 11.5;       // board centre to the blocks' wire-entry face
block_w = 8.1;
block_d = 6.5;
block_h = 10;         // pencil: commodity blocks run 8.5 to 10; only the lid's height hangs on it
entry_h = 2.4;        // wire centre above the board; pencil

/* [Cable and tie] */
cable_d = 3.5;        // owner, caliper (approx)
port_d = 4.3;         // hole for the cable once the lid is on
tie_w = 3.6;          // tunnel along the cable: a 2.5 mm tie, loose
tie_h = 3;            // tunnel height at the crown of its arch
deck_w = 4;           // staple across the cable
deck_t = 1.5;         // plastic over the crown
pier = 1.4;           // pier each side of the tunnel
flare = 0.6;          // tunnel mouths and staple edges eased where the tie bends

/* [Case] */
fan = 8;              // board edge to the staples: room for the three conductors
wall = 2;
floor_t = 2;
standoff = 4;         // board above the floor; pins and solder poke through, about 3
top_gap = 2;          // over the blocks
corner_r = 4;
lid_edge = 1;         // 45 degree edge round the lid's top

/* [Screws: M3 machine screws, straight into the plastic. Board 2 x M3x6, lid 2 x M3x10 (8 also works)] */
pilot_d = 2.6;
clear_d = 3.5;
boss_r = 2.6;         // 1.3 of plastic round the pilot
skin = 0.8;           // floor left under a pilot hole
lid_screw = 22.6;     // lid screws, out from the centre both ways
seat_t = 4;           // lid plastic a screw holds down
well_d = 7;           // driver and head go down this from the lid's top
well_wall = 1.2;      // the tube round the well; the lid's own walls close its outer side
web = 1.6;            // ties a tray boss to the corner
tongue_gap = 0.25;    // round the tongue that closes the spare notch
tongue_in = 0.2;      // tongue set back from both wall faces
column_gap = 0.2;     // lid column stops short of the tray's boss, so the rims meet first

/* [Hidden] */
$fn = 64;
e = 0.01;
in_w = board_w + 2*fan + 2*(tie_w + 2*pier);
out_w = in_w + 2*wall;
deck_z = floor_t + tie_h + deck_t;         // cable lies here
split_z = deck_z + cable_d/2;              // rims meet at the cable's centre line
board_z = floor_t + standoff;
lid_in_z = board_z + board_t + block_h + top_gap;
case_h = lid_in_z + wall;
staple_y = -(in_w/2 - pier - tie_w/2);     // tunnel centre
diag = [[1, 1], [-1, -1]];

module sq(w, r) { offset(r) square(w - 2*r, center=true); }
// each side in turn, its wires leaving toward -Y
module side(k) { rotate(90*k) children(); }
function used(k, i) = !(k == 3 && i == 0);  // the left side has MASTER only
module ports(all=false) { for (k=[0:3], i=[0,1]) if (all || used(k, i)) side(k) translate([port_x[i], 0, 0]) children(); }

module notch(d) { translate([0, -in_w/2 + 0.3, split_z]) rotate([90,0,0]) cylinder(d=d, h=wall + 1.3); }

// tunnel outline, across the tie's run: straight sides under a half-round roof
module tunnel_2d(g=0) { offset(delta=g) { translate([0, tie_h - tie_w/2]) circle(d=tie_w); translate([-tie_w/2, -1]) square([tie_w, tie_h - tie_w/2 + 1]); } }

module staple() {
    l = tie_w + 2*pier;
    translate([0, staple_y, 0]) difference() {
        intersection() {
            translate([-deck_w/2, -l/2 - 0.5, floor_t - e]) cube([deck_w, l + 0.5, deck_z - floor_t + e]);
            // top edges eased along the cable, where the tie comes round
            rotate([90,0,0]) translate([0,0,-l]) linear_extrude(2*l) offset(flare) offset(-flare)
                translate([-deck_w/2, 0]) square([deck_w, deck_z]);
        }
        translate([0,0,floor_t]) rotate([90,0,90]) {
            translate([0,0,-deck_w/2 - 1]) linear_extrude(deck_w + 2) tunnel_2d();
            for (s=[0,1]) mirror([0,0,s]) translate([0,0,deck_w/2 - flare]) hull() {
                linear_extrude(e) tunnel_2d();
                translate([0,0,flare]) linear_extrude(e) tunnel_2d(flare);
            }
        }
    }
}

// a lid screw's post, kept inside the walls
module post(s, r) { intersection() { sq(in_w + wall, corner_r - wall/2); translate(lid_screw*s) circle(r); } }
module web(s) { intersection() {
    sq(in_w + wall, corner_r - wall/2);
    hull() { translate(lid_screw*s) circle(d=web); translate(out_w/2*s) circle(d=web); }
} }

module base() {
    difference() {
        union() {
            linear_extrude(floor_t) sq(out_w, corner_r);
            linear_extrude(split_z) difference() { sq(out_w, corner_r); sq(in_w, corner_r - wall); }
            for (s=diag) linear_extrude(split_z) { post(s, boss_r); web(s); }
            for (h=holes) translate(h) cylinder(r=boss_r, h=board_z);
            ports() staple();
            // the unused eighth notch in the lid is closed from here
            side(3) translate([port_x[0], -in_w/2 - tongue_in, split_z]) rotate([90,0,0]) linear_extrude(wall - 2*tongue_in)
                intersection() { circle(d=port_d - 2*tongue_gap); translate([-port_d, -1]) square([2*port_d, port_d]); }
        }
        ports() notch(port_d);
        for (s=diag) translate([each lid_screw*s, skin]) cylinder(d=pilot_d, h=split_z);
        for (h=holes) translate([each h, skin]) cylinder(d=pilot_d, h=board_z);
        // board letters sit under the blocks once built: G on the left, V on the right, from outside
        ports() for (t=[[-1,"G"],[1,"V"]]) translate([t[0]*2.54, -board_w/2 - fan/2 - 0.5, floor_t - 0.4])
            linear_extrude(1) text(t[1], size=3.2, font="Liberation Sans:style=Bold", halign="center", valign="center");
        side(3) translate([port_x[1], -out_w/2 + 0.5, 3.2]) rotate([90,0,0])
            linear_extrude(1) text("M", size=4, font="Liberation Sans:style=Bold", halign="center", valign="center");
    }
}

// where it is used
module lid_placed() {
    difference() {
        union() {
            difference() {
                hull() {
                    translate([0,0,split_z]) linear_extrude(case_h - split_z - lid_edge) sq(out_w, corner_r);
                    translate([0,0,case_h - e]) linear_extrude(e) sq(out_w - 2*lid_edge, corner_r - lid_edge);
                }
                translate([0,0,split_z - 1]) linear_extrude(lid_in_z - split_z + 1) sq(in_w, corner_r - wall);
            }
            for (s=diag) translate([0,0,split_z + column_gap]) linear_extrude(lid_in_z - split_z) post(s, well_d/2 + well_wall);
        }
        ports(all=true) notch(port_d);
        for (s=diag) translate([each lid_screw*s, 0]) {
            cylinder(d=clear_d, h=case_h);
            // cone seat: takes a countersunk head, prints without a flat ring
            translate([0,0,split_z + seat_t - (well_d - clear_d)/2]) cylinder(d1=clear_d, d2=well_d, h=(well_d - clear_d)/2);
            translate([0,0,split_z + seat_t - e]) cylinder(d=well_d, h=case_h);
        }
    }
}
module lid() { translate([0,0,case_h]) rotate([180,0,0]) lid_placed(); }

module board() {
    translate([0,0,board_z]) linear_extrude(board_t) difference() { square(board_w, center=true); for (h=holes) translate(h) circle(d=3.2); }
    ports() {
        translate([-block_w/2 + 0.02, -entry_y, board_z + board_t - e]) difference() {
            cube([block_w - 0.04, block_d, block_h]);
            for (i=[-1:1]) translate([block_w/2 + i*2.54, 3.3, block_h - 3]) cylinder(d=2.2, h=4, $fn=24);
        }
        for (i=[-1:1]) translate([i*2.54, -entry_y + 3.3, board_z - 3]) cylinder(d=1, h=3 + e, $fn=16);
    }
}
module cables() {
    zi = board_z + board_t + entry_h;
    ports() {
        translate([0, -in_w/2 + tie_w + 2*pier, split_z]) rotate([90,0,0]) cylinder(d=cable_d, h=22);
        for (i=[-1:1]) hull() {
            translate([i*0.9, -in_w/2 + tie_w + 2*pier, split_z]) sphere(d=1.1, $fn=16);
            translate([i*2.54, -entry_y - 0.6, zi]) sphere(d=1.1, $fn=16);
        }
    }
}

// fit gauge: the MASTER corner cut from both parts, with both board screws, one lid screw, a staple and the tongue
module cut(x1) { intersection() { children(); translate([-50, -50, -1]) cube([50 + x1, 50 + 5, 100]); } }
module gauge_base() { cut(5.2) base(); }
module gauge_lid_placed() { cut(-14) lid_placed(); }
module gauge_lid() { translate([0,0,case_h]) rotate([180,0,0]) gauge_lid_placed(); }

if (part == "base") base();
else if (part == "lid") lid();
else if (part == "lid_placed") lid_placed();
else if (part == "board") board();
else if (part == "cables") cables();
else if (part == "gauge_base") gauge_base();
else if (part == "gauge_lid") gauge_lid();
else if (part == "gauge_lid_placed") gauge_lid_placed();
else if (part == "gauge") { gauge_base(); translate([out_w/2 + 14, -24, 0]) gauge_lid(); }
else { base(); translate([out_w + 8, 0, 0]) lid(); }
