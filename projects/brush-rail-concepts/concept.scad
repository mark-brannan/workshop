// Two concepts for the brush cartridge on a 45° bottom rail, the spring's profile turned to face out. Scratch, not committed.
include <../k2-nozzle-wiper/model.scad>
part = "none";
brush_notches = false;
which = "A";      // A: the mount grows down, one rail the wall's length; B: two short rails at the wall's ends
body = "mount";   // mount, brush
$fn = 48;

ru = rail_y - face_y;            // the rail's middle, out from the wall face: as on the spring side
reach = rail_seat_y - face_y;    // the shelf, out from the wall face
x0 = slot_x; x1 = slot_x + head_slot[0]; cw = cradle_wall_t;
// the rail in (Y, Z) on the screw wall's outer face, leaning 45° toward it; u = out from the face
function uz(pts) = [for (p = pts) [back_y - p[0], p[1]]];
module rail_uz(z) let (n = rail_w / 2) offset(r = 0.3) offset(delta = -0.3)
    polygon(uz([[ru - n, z - 1], [ru + n, z - 1], [ru + n, z], [ru + n - rail_h, z + rail_h], [ru - n - rail_h, z + rail_h], [ru - n, z]]));
module groove_uz(z) union() { offset(r = rail_clear) rail_uz(z); polygon(uz([[ru - rail_w / 2 - rail_clear, z - 2], [ru + rail_w / 2 + rail_clear, z - 2], [ru + rail_w / 2 + rail_clear, z], [ru - rail_w / 2 - rail_clear, z]])); }
module shelf_uz(z0, z1) polygon(uz([[0.01 - jaw_t, z0], [reach, z0], [reach, z1], [0.01 - jaw_t, z1]]));

// A: the cradle's floor keeps its height; its base thickens to carry the groove, and the mount's foot drops to meet it.
zbA = floor_z - (rail_h + rail_clear + 1.6);   // the cartridge's new underside: 1.6 over the groove's roof
zsA = zbA - rail_clear;                          // the shelf's top
zfA = zsA - seat_h;                              // the mount's new foot
lip_y0 = back_y + jaw_t;
module mountA() {
    wiper();
    along_x(xf, xg) { shelf_uz(zfA, zsA); rail_uz(zsA); }
    along_x(xf, xg) polygon(uz([[0.01 - jaw_t, zfA], [0.01, zfA], [0.01, box_z0 + 0.01], [0.01 - jaw_t, box_z0 + 0.01]]));                                     // the screw wall carried down
    translate([0, lip_y0 + slot_w, zfA]) cube([ref_len, rail_seat_y + 0.01 - lip_y0 - slot_w, box_z0 - zfA + 0.01]);   // the front jaw and seat carried down
}
module cradle(zb, ears = false) let (y1 = back_y - chan, ye = back_y - dt_clear) difference() {
    union() {
        translate([x0 - cw, y1, zb]) cube([head_slot[0] + 2 * cw, ye - y1, cradle_top - zb]);
        if (!ears) translate([xf, back_y - reach + rail_clear, zb]) cube([xg - xf, reach - 2 * rail_clear, floor_z - zb]);   // A: a flange the wall's length, the rail's hook
    }
    translate([x0, y1 - 1, floor_z]) cube([head_slot[0], ye - y1 + 2, head_slot[1]]);
    translate([x0 + lip_in, y1 - 1, floor_z]) cube([head_slot[0] - 2 * lip_in, ye - y1 + 2, 20]);
}
module brushA() difference() { cradle(zbA); along_x(xf - 1, xg + 1) groove_uz(zsA); }

// B: the cradle as today; a shelf and rail only beyond the cradle's walls, and a hook block on each side over its rail.
segs = [[xf, x0 - cw - 0.2], [x1 + cw + 0.2, xg]];
module mountB() { wiper(); for (s = segs) along_x(s[0], s[1]) { shelf_uz(box_z0, seat_top); rail_uz(seat_top); } }
module brushB() {
    cradle(box_z0, true);
    difference() {
        for (s = [[xf, x0 - cw + 0.5], [x1 + cw - 0.5, xg]]) translate([s[0], back_y - reach + rail_clear, seat_top + rail_clear]) cube([s[1] - s[0], reach - 2 * rail_clear, cradle_top - seat_top - rail_clear]);
        along_x(xf - 1, xg + 1) groove_uz(seat_top);
    }
}

if (which == "A") { if (body == "mount") mountA(); else brushA(); }
else { if (body == "mount") mountB(); else brushB(); }
