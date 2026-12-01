// Fit gauge: three short slices of the brush channel, cut from the model's own trough() at three slot widths, in the part's
// print pose (the slot's width runs up the layers, as in the part). Push the brush head into each; the one it holds in by
// friction, without forcing, is the width for the part.
// parts: gauge-brush-10.6, gauge-brush-10.8, gauge-brush-11.0
include <model.scad>
part = "gauge";
widths = [10.6, 10.8, 11.0];   // the head: 10.5, "varies by ~.3mm at least" (owner, 2026-12-01); 11.0 is the part today
gauge_len = 6;                 // along the brush
gauge_y0 = back_y - chan + 2;  // inside the channel, clear of its open end and of the back jaw
gauge_top = floor_z + head_slot[1] + 2;   // the lip over the head's shoulder and 1 above it
pitch = 16;                    // print X between slices

module slice(w) intersection() {
    trough(w);
    translate([-1, gauge_y0, box_z0 - 1]) cube([ref_len + 2, gauge_len, gauge_top - box_z0 + 1]);
}
// n grooves across the uppermost face in print (installed X 0, the far wall's outer face): 1, 2, 3 for narrow to wide
module marks(n) for (i = [1 : n]) translate([-1, gauge_y0 + i * gauge_len / (n + 1) - 0.4, box_z0 + 0.5]) cube([1.6, 0.8, floor_z + far_wall - box_z0 - 1]);

for (i = [0 : len(widths) - 1]) translate([i * pitch, 0, 0])
    translate([9, 1.3, ref_len]) rotate([0, 90, 0]) difference() { slice(widths[i]); marks(i + 1); }
