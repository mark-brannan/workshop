// DIN-rail (TS35) mount for an Freenove ESP32/ESP32-S3 breakout board (non-universal, 87 x 75) on four M3 standoffs.
// Flat back; the preferred DIN clips (Printables 420009, ../din-rail-psu-mount/ref_din_clip_heat_insert.stl)
// are printed apart and screwed on from the board side with countersunk M3. The rail runs along X, the board's
// long side; each clip's two screws lie across the rail (Y), the board's short side.
// Print as shown: plate flat on the bed, standoffs up, no supports.

/* [Plate] */
plate_l = 93.2;      // X, along the rail: hole_dx + 12
plate_w = 80.9;      // Y, across the rail: hole_dy + 12
plate_t = 5;
corner_r = 3;

/* [Board holes] centres: short side 72.3 outside / 65.4 inside (holes 3.45); long side from the 103 inside diagonal */
hole_dx = 81.2;
hole_dy = 68.85;

/* [Standoffs] */
standoff_h = 6;      // above the plate; clears pins and solder on the board's back
standoff_d = 7.5;
insert_d = 4.0;      // M3 heat-set insert; use ~2.6 to tap M3 straight into the plastic
insert_depth = 5.5;  // from the standoff top, stays inside the plate

include <din_mount.scad>

module base() din_mount(insert_d, insert_depth);

base();
